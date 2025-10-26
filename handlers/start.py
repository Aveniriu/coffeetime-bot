from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
 
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
 
    keyboard = [
        ["📅 Забронировать столик"],
        ["❌ Отменить бронь", "📊 Мои бронирования"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
 
    # Сохраняем клавиатуру в user_data для повторного использования
    context.user_data['main_keyboard'] = reply_markup
 
    await update.message.reply_text(
        f"☕ Добро пожаловать в CoffeeTime, {user.first_name}!\n\n"
        "Я помогу забронировать столик и напомню о визите!\n"
        "Выберите действие ниже 👇",
        reply_markup=reply_markup
    )
