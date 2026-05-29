"""Discord trading-signals bot.

What it does:
  * On a daily schedule (and via the !signals command) it scans your crypto and
    forex watchlists, computes well-known technical indicators, and posts the
    strongest BUY/SELL ideas to a Discord channel, together with a few news
    headlines.

WHAT IT IS NOT:
  * It is NOT a guaranteed strategy. There is no such thing. These are
    educational signals based on public indicators, not financial advice.
    Trading is risky and you can lose your money. Always do your own research
    and manage risk responsibly.

Run:  python bot.py
"""
import asyncio
import datetime as dt

import aiohttp
import discord
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import config
import data
import indicators
import news

DISCLAIMER = (
    ":warning: **\u062a\u0646\u0628\u064a\u0647:** \u0647\u0630\u0647 \u0625\u0634\u0627\u0631\u0627\u062a \u062a\u0639\u0644\u064a\u0645\u064a\u0629 \u0645\u0628\u0646\u064a\u0629 \u0639\u0644\u0649 \u0645\u0624\u0634\u0631\u0627\u062a \u0641\u0646\u064a\u0629 \u0645\u0639\u0631\u0648\u0641\u0629 "
    "\u0648\u0644\u064a\u0633\u062a \u0646\u0635\u064a\u062d\u0629 \u0645\u0627\u0644\u064a\u0629 \u0648\u0644\u0627 \u0631\u0628\u062d \u0645\u0636\u0645\u0648\u0646. \u0627\u0644\u062a\u062f\u0627\u0648\u0644 \u0641\u064a\u0647 \u0645\u062e\u0627\u0637\u0631\u0629 \u0648\u0642\u062f \u062a\u062e\u0633\u0631 \u0623\u0645\u0648\u0627\u0644\u0643."
)

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)
scheduler = AsyncIOScheduler(timezone=config.TIMEZONE)


async def collect_signals():
    """Scan all watchlists and return a list of signal dicts, strongest first."""
    results = []
    async with aiohttp.ClientSession() as session:
        for symbol in config.CRYPTO_SYMBOLS:
            try:
                df = await data.fetch_crypto_ohlc(session, symbol)
                sig = indicators.generate_signal(symbol, df, "crypto")
                if sig:
                    results.append(sig)
            except Exception as exc:
                print(f"[crypto] {symbol}: {exc}")
            await asyncio.sleep(0.3)

        if config.TWELVE_DATA_API_KEY and not config.TWELVE_DATA_API_KEY.startswith("your_"):
            for pair in config.FOREX_PAIRS:
                try:
                    df = await data.fetch_forex_ohlc(session, pair, config.TWELVE_DATA_API_KEY)
                    sig = indicators.generate_signal(pair, df, "forex")
                    if sig:
                        results.append(sig)
                except Exception as exc:
                    print(f"[forex] {pair}: {exc}")
                await asyncio.sleep(8)  # respect free-tier rate limits

    actionable = [s for s in results if s["direction"] != "NEUTRAL"]
    actionable.sort(key=lambda s: s["strength"], reverse=True)

    if len(actionable) < config.MIN_SIGNALS_PER_DAY:
        neutrals = [s for s in results if s["direction"] == "NEUTRAL"]
        actionable.extend(neutrals[: config.MIN_SIGNALS_PER_DAY - len(actionable)])

    return actionable[: config.MAX_SIGNALS_PER_DAY]


def format_signal(idx: int, sig: dict) -> str:
    emoji = {"BUY": "\U0001F7E2", "SELL": "\U0001F534", "NEUTRAL": "\u26AA"}[sig["direction"]]
    stars = "\u2605" * sig["strength"] + "\u2606" * (4 - sig["strength"])
    lines = [
        f"**{idx}. {emoji} {sig['symbol']}** ({sig['market'].upper()}) \u2014 **{sig['direction']}**  {stars}",
        f"\u2022 Price: `{sig['price']}`  |  RSI: `{sig['rsi']}`",
    ]
    if sig["direction"] != "NEUTRAL":
        lines.append(f"\u2022 Stop: `{sig['stop']}`  |  Target: `{sig['target']}`")
    lines.append("\u2022 " + "; ".join(sig["reasons"]))
    return "\n".join(lines)


async def build_report() -> list[str]:
    signals = await collect_signals()
    today = dt.datetime.now().strftime("%Y-%m-%d")
    header = f"\U0001F4C8 **Daily Signals \u2014 {today}**  ({len(signals)} signals)\n{DISCLAIMER}\n"

    chunks, current = [], header
    for i, sig in enumerate(signals, 1):
        block = "\n" + format_signal(i, sig) + "\n"
        if len(current) + len(block) > 1800:
            chunks.append(current)
            current = ""
        current += block
    if current.strip():
        chunks.append(current)

    # Append news
    news_block = "\n\U0001F4F0 **Market news**\n"
    for market in ("crypto", "forex"):
        heads = await news.get_headlines(market, 2)
        for h in heads:
            news_block += f"\u2022 [{market}] {h['title']}\n"
    chunks.append(news_block)
    return chunks


async def send_daily_report(channel=None):
    if channel is None:
        channel = client.get_channel(config.SIGNAL_CHANNEL_ID)
    if channel is None:
        print("Signal channel not found. Check SIGNAL_CHANNEL_ID.")
        return
    for chunk in await build_report():
        if chunk.strip():
            await channel.send(chunk)


@client.event
async def on_ready():
    print(f"Logged in as {client.user} (id: {client.user.id})")
    hour, minute = (config.DAILY_SEND_TIME.split(":") + ["0"])[:2]
    scheduler.add_job(send_daily_report, "cron", hour=int(hour), minute=int(minute),
                      id="daily_signals", replace_existing=True)
    if not scheduler.running:
        scheduler.start()
    print(f"Daily signals scheduled at {config.DAILY_SEND_TIME} {config.TIMEZONE}")


@client.event
async def on_message(message: discord.Message):
    if message.author == client.user:
        return
    content = message.content.strip().lower()
    if content in ("!signals", "!signal"):
        await message.channel.send("\u23F3 Scanning markets, please wait...")
        await send_daily_report(message.channel)
    elif content == "!ping":
        await message.channel.send("pong \U0001F3D3")
    elif content == "!help":
        await message.channel.send(
            "**Commands:**\n"
            "`!signals` \u2014 scan now and post signals\n"
            "`!ping` \u2014 health check\n\n" + DISCLAIMER
        )


def main():
    problems = config.validate()
    if problems:
        print("Configuration problems:")
        for p in problems:
            print("  -", p)
        print("\nFill in your .env file (copy from .env.example) and try again.")
        return
    client.run(config.DISCORD_TOKEN)


if __name__ == "__main__":
    main()
