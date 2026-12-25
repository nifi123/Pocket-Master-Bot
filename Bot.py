
import os
from flask import Flask, request
import telebot
from telebot import types
import yfinance as yf
import pandas as pd

TOKEN = os.getenv("BOT_TOKEN")
WEBHOOK_URL = "https://pocket-master-bot-1.onrender.com"

if not TOKEN:
    raise ValueError("BOT_TOKEN is missing")

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

PAIRS = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "AUD/USD": "AUDUSD=X",
    "USD/JPY": "USDJPY=X",
    "USD/CHF": "USDCHF=X",
    "EUR/GBP": "EURGBP=X"
}

selected_pairs = {}


def analyse_market(pair):
    symbol = PAIRS[pair]

    try:
        data = yf.download(
            symbol,
            period="5d",
            interval="5m",
            progress=False
        )

        if data.empty or len(data) < 30:
            return "Nuk ka të dhëna të mjaftueshme. Provo më vonë."

        close = data["Close"]

        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]

        close = close.dropna()

        ema9 = close.ewm(span=9).mean()
        ema21 = close.ewm(span=21).mean()

        delta = close.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.ewm(
            alpha=1/14, adjust=False
        ).mean()

        avg_loss = loss.ewm(
            alpha=1/14, adjust=False
        ).mean()

        rs = avg_gain / avg_loss.replace(0, float("nan"))
        rsi = 100 - (100 / (1 + rs))

        price = float(close.iloc[-1])
        rsi_value = float(rsi.iloc[-1])

        if pd.isna(rsi_value):
            return "RSI nuk mund të llogaritet. Provo më vonë."

        if ema9.iloc[-1] > ema21.iloc[-1] and rsi_value < 70:
            signal = "🟢 BUY"
        elif ema9.iloc[-1] < ema21.iloc[-1] and rsi_value > 30:
            signal = "🔴 SELL"
        else:
            signal = "🟡 WAIT"

        return (
            f"📊 {pair} ANALYSIS\n\n"
            f"💰 Price: {price:.5f}\n"
            f"📈 EMA 9: {ema9.iloc[-1]:.5f}\n"
            f"📉 EMA 21: {ema21.iloc[-1]:.5f}\n"
            f"📊 RSI: {rsi_value:.2f}\n\n"
            f"🎯 SIGNAL: {signal}\n"
            f"⏱ Analizë: 5 minuta\n\n"
            "⚠️ Të dhëna Forex normale, jo OTC. "
            "Sinjal orientues, jo garanci fitimi."
        )

    except Exception as e:
        print("Analysis error:", e)
        return "Gabim gjatë analizës. Provo përsëri."


@bot.message_handler(commands=["start"])
def start(message):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row("EUR/USD", "GBP/USD")
    keyboard.row("AUD/USD", "USD/JPY")
    keyboard.row("USD/CHF", "EUR/GBP")
    keyboard.row("🔎 NEW SIGNAL")

    selected_pairs[message.chat.id] = "EUR/USD"

    bot.send_message(
        message.chat.id,
        "🤖 POCKET MASTER BOT\n\n"
        "Zgjidh çiftin valutor dhe shtyp NEW SIGNAL.",
        reply_markup=keyboard
    )


@bot.message_handler(commands=["signal"])
def signal_command(message):
    pair = selected_pairs.get(message.chat.id, "EUR/USD")
    bot.reply_to(message, analyse_market(pair))


@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    choice = message.text

    if choice in PAIRS:
        selected_pairs[chat_id] = choice
        bot.reply_to(message, f"✅ Zgjodhe {choice}. Shtyp NEW SIGNAL.")
    elif choice == "🔎 NEW SIGNAL":
        pair = selected_pairs.get(chat_id, "EUR/USD")
        bot.send_message(chat_id, "🔍 Duke analizuar...")
        bot.send_message(chat_id, analyse_market(pair))
    else:
        bot.reply_to(message, "Zgjidh një çift valutor.")


@app.route("/")
def home():
    return "Pocket Master Bot is running!"


@app.route("/webhook", methods=["POST"])
def webhook():
    json_data = request.get_json(silent=True)

    if json_data:
        update = telebot.types.Update.de_json(json_data)
        bot.process_new_updates([update])

    return "OK", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    bot.set_webhook(url=WEBHOOK_URL + "/webhook")
    app.run(host="0.0.0.0", port=port)
