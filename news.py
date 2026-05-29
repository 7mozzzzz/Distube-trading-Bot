"""Lightweight market news via public RSS feeds (no API key required)."""
import asyncio
import feedparser

FEEDS = {
    "crypto": [
        "https://www.coindesk.com/arc/outboundfeeds/rss/",
        "https://cointelegraph.com/rss",
    ],
    "forex": [
        "https://www.investing.com/rss/news_1.rss",
        "https://www.fxstreet.com/rss/news",
    ],
}


def _parse(url: str, limit: int):
    feed = feedparser.parse(url)
    items = []
    for entry in feed.entries[:limit]:
        items.append({
            "title": entry.get("title", "").strip(),
            "link": entry.get("link", ""),
        })
    return items


async def get_headlines(market: str, limit: int = 3):
    """Return a few recent headlines for the given market ('crypto' or 'forex')."""
    urls = FEEDS.get(market, [])
    headlines = []
    for url in urls:
        try:
            items = await asyncio.to_thread(_parse, url, limit)
            headlines.extend(items)
        except Exception:
            continue
        if len(headlines) >= limit:
            break
    return headlines[:limit]
