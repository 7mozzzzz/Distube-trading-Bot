# 🤖 Discord Trading Signals Bot (Forex + Crypto)

بوت ديسكورد يرسل إشارات تداول تعليمية يومياً (10–20 إشارة) لأسواق الفوركس والعملات الرقمية، مع عناوين أخبار السوق.

## ⚠️ تنبيه مهم جداً

- **لا توجد استراتيجية مضمونة.** هذه الإشارات مبنية على مؤشرات فنية معروفة (EMA, RSI, MACD, Bollinger) لأغراض **تعليمية فقط**.
- ليست نصيحة مالية. التداول فيه مخاطرة عالية وقد تخسر رأس مالك.
- استخدم إدارة مخاطر ولا تخاطر بما لا تستطيع خسارته.

## 📦 المحتوى

| الملف | الوظيفة |
|------|----------|
| `bot.py` | البوت الرئيسي + الجدولة اليومية + الأوامر |
| `data.py` | جلب بيانات السوق (Binance للكريبتو، Twelve Data للفوركس) |
| `indicators.py` | حساب المؤشرات وتوليد الإشارة |
| `news.py` | عناوين الأخبار عبر RSS |
| `config.py` | قراءة الإعدادات من `.env` |
| `.env.example` | نموذج الإعدادات |

## 🚀 التشغيل خطوة بخطوة

### 1) أنشئ بوت ديسكورد
1. ادخل إلى https://discord.com/developers/applications واضغط **New Application**.
2. من تبويب **Bot** اضغط **Add Bot**، ثم فعّل **MESSAGE CONTENT INTENT**.
3. انسخ الـ **Token** (ستضعه في `.env`).
4. من **OAuth2 → URL Generator** اختر `bot` + صلاحية `Send Messages`، ثم افتح الرابط لإضافة البوت لسيرفرك.

### 2) جهّز المشروع
```bash
pip install -r requirements.txt
cp .env.example .env
# ثم افتح .env واملأ القيم
```

### 3) املأ `.env`
- `DISCORD_TOKEN` — توكن البوت.
- `SIGNAL_CHANNEL_ID` — معرّف القناة (فعّل Developer Mode ثم كليك يمين على القناة → Copy Channel ID).
- `TWELVE_DATA_API_KEY` — مفتاح مجاني من https://twelvedata.com (مطلوب للفوركس فقط).

### 4) شغّل البوت
```bash
python bot.py
```

### الأوامر داخل ديسكورد
- `!signals` — فحص السوق الآن وإرسال الإشارات.
- `!ping` — اختبار عمل البوت.
- `!help` — عرض الأوامر.

## ⚙️ التخصيص
- غيّر عدد الإشارات عبر `MIN_SIGNALS_PER_DAY` و `MAX_SIGNALS_PER_DAY`.
- غيّر وقت الإرسال اليومي عبر `DAILY_SEND_TIME` و `TIMEZONE`.
- عدّل قوائم الرموز عبر `CRYPTO_SYMBOLS` و `FOREX_PAIRS`.

## 🔌 الاستضافة الدائمة
لتشغيل البوت 24/7 استخدم خدمة مثل Railway ، Render ، Fly.io ، أو VPS (مثل systemd أو Docker).

> تذكّر: لا تشارك ملف `.env` أو التوكن مع أحد.
