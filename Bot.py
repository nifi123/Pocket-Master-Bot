
import os
import telebot
from telebot import types

TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)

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

print("Pocket Master Bot is running...")
bot.infinity_polling()
