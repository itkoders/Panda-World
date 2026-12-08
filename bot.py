import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo, Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://your-mini-app.example")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("🐼 Panda World'ni ochish", web_app=WebAppInfo(url=WEBAPP_URL))]]
    await update.message.reply_text(
        "Assalomu alaykum! 🐼\nPanda World — o'zingizga xos virtual muzey va taklifnomalar olami.\n\nBoshlash uchun ilovani oching:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN .env faylida sozlanmagan")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.run_polling()

if __name__ == "__main__":
    main()
