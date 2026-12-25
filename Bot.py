import os
from flask import Flask, request
import telebot
from telebot import types

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route("/")
def home():
    return "Pocket Master Bot is running!"

@app.route("/webhook", methods=["POST"])
def webhook():
    json_data = request.get_json()
    update = telebot.types.Update.de_json(json_data)
    bot.process_new_updates([update])
    return "OK", 200

@bot.message_handler(commands=["start"])
def start(message):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row("🟢 BUY", "🔴 SELL")
    keyboard.row("📊 AUD/USD OTC", "📊 EUR/USD OTC")

    bot.send_message(
        message.chat.id,
        "🤖 Welcome to Pocket Master Bot!\nChoose an option:",
        reply_markup=keyboard
    )

@bot.message_handler(func=lambda message: True)
def signals(message):
    if message.text == "🟢 BUY":
        bot.reply_to(message, "🟢 BUY signal selected")
    elif message.text == "🔴 SELL":
        bot.reply_to(message, "🔴 SELL signal selected")
    else:
        bot.reply_to(message, "Choose BUY or SELL.")
bot.remove_webhook()
bot.set_webhook(url="https://pocket-master-bot-1.onrender.com/webhook")
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
