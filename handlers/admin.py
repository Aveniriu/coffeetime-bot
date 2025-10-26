from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from datetime import datetime, timedelta
from database import get_db
from models import Booking

# ID админа (замени на свой Telegram ID)
ADMIN_IDS = [848000592]  # ← ВСТАВЬ СВОЙ ID!

def is_admin(user_id):
    """Проверяет является ли пользователь админом"""
    return user_id in ADMIN_IDS

async def admin_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /admin - вход в админ-панель"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("🚫 Доступ запрещен!")
        return
    
    keyboard = [
        ["📊 Статистика", "📅 Брони на сегодня"],
        ["🗓️ Брони на завтра", "❌ Управление бронями"],
        ["🔙 В главное меню"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        "👑 **Админ-панель CoffeeTime**\n\n"
        "Выберите действие:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает статистику"""
    if not is_admin(update.effective_user.id):
        return
    
    db = get_db()
    try:
        # Статистика за последние 7 дней
        week_ago = datetime.now() - timedelta(days=7)
        
        total_bookings = db.query(Booking).filter(
            Booking.created_at >= week_ago
        ).count()
        
        active_bookings = db.query(Booking).filter(
            Booking.status == 'active',
            Booking.booking_date >= datetime.now()
        ).count()
        
        cancelled_bookings = db.query(Booking).filter(
            Booking.status == 'cancelled',
            Booking.created_at >= week_ago
        ).count()
        
        # Самый популярный день
        from sqlalchemy import func
        popular_day = db.query(
            func.strftime('%w', Booking.booking_date), 
            func.count(Booking.id)
        ).filter(
            Booking.created_at >= week_ago
        ).group_by(func.strftime('%w', Booking.booking_date)).order_by(func.count(Booking.id).desc()).first()
        
        days = ['Воскресенье', 'Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота']
        popular_day_name = days[int(popular_day[0])] if popular_day else "Нет данных"
        
        stats_text = (
            "📊 **Статистика за 7 дней:**\n\n"
            f"• Всего броней: {total_bookings}\n"
            f"• Активных броней: {active_bookings}\n"
            f"• Отмененных броней: {cancelled_bookings}\n"
            f"• Популярный день: {popular_day_name}\n"
            f"• Конверсия: {round((total_bookings - cancelled_bookings) / total_bookings * 100 if total_bookings > 0 else 0, 1)}%\n"
        )
        
        await update.message.reply_text(stats_text, parse_mode='Markdown')
        
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {e}")
    finally:
        db.close()

async def admin_today_bookings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает брони на сегодня"""
    if not is_admin(update.effective_user.id):
        return
    
    db = get_db()
    try:
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        
        today_bookings = db.query(Booking).filter(
            Booking.booking_date.between(today_start, today_end),
            Booking.status == 'active'
        ).order_by(Booking.booking_date).all()
        
        if not today_bookings:
            await update.message.reply_text("📭 На сегодня броней нет")
            return
        
        bookings_text = "📅 **Брони на сегодня:**\n\n"
        
        for i, booking in enumerate(today_bookings, 1):
            time_str = booking.booking_date.strftime('%H:%M')
            bookings_text += (
                f"{i}. ⏰ {time_str} | 🪑 {booking.table_number} | "
                f"👥 {booking.guests} | 👤 {booking.user_name}\n"
            )
        
        await update.message.reply_text(bookings_text, parse_mode='Markdown')
        
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {e}")
    finally:
        db.close()

async def admin_tomorrow_bookings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает брони на завтра"""
    if not is_admin(update.effective_user.id):
        return
    
    db = get_db()
    try:
        tomorrow_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        tomorrow_end = tomorrow_start + timedelta(days=1)
        
        tomorrow_bookings = db.query(Booking).filter(
            Booking.booking_date.between(tomorrow_start, tomorrow_end),
            Booking.status == 'active'
        ).order_by(Booking.booking_date).all()
        
        if not tomorrow_bookings:
            await update.message.reply_text("📭 На завтра броней нет")
            return
        
        bookings_text = "📅 **Брони на завтра:**\n\n"
        
        for i, booking in enumerate(tomorrow_bookings, 1):
            time_str = booking.booking_date.strftime('%H:%M')
            bookings_text += (
                f"{i}. ⏰ {time_str} | 🪑 {booking.table_number} | "
                f"👥 {booking.guests} | 👤 {booking.user_name}\n"
            )
        
        await update.message.reply_text(bookings_text, parse_mode='Markdown')
        
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {e}")
    finally:
        db.close()

async def admin_manage_bookings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Управление бронями - показывает все активные брони"""
    if not is_admin(update.effective_user.id):
        return
    
    db = get_db()
    try:
        active_bookings = db.query(Booking).filter(
            Booking.status == 'active',
            Booking.booking_date >= datetime.now()
        ).order_by(Booking.booking_date).all()
        
        if not active_bookings:
            await update.message.reply_text("📭 Нет активных броней")
            return
        
        # Сохраняем брони для управления
        context.user_data['admin_manage_bookings'] = {
            i: booking.id for i, booking in enumerate(active_bookings, 1)
        }
        
        bookings_text = "🗂️ **Все активные брони:**\n\n"
        
        for i, booking in enumerate(active_bookings, 1):
            date_str = booking.booking_date.strftime('%d.%m %H:%M')
            bookings_text += (
                f"{i}. 📅 {date_str} | 🪑 {booking.table_number} | "
                f"👥 {booking.guests} | 👤 {booking.user_name}\n"
            )
        
        # Создаем клавиатуру для управления
        keyboard = []
        for i in range(1, len(active_bookings) + 1):
            keyboard.append([f"❌ Отменить бронь админ {i}"])
        
        keyboard.append(["🔙 В админ-меню"])
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        
        await update.message.reply_text(
            bookings_text + "\nВыберите бронь для отмены:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        
        context.user_data['admin_waiting'] = 'manage_choice'
        
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {e}")
    finally:
        db.close()

async def admin_back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Возврат в главное меню пользователя"""
    keyboard = [
        ["📅 Забронировать столик"],
        ["❌ Отменить бронь", "📊 Мои бронирования"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        "Возвращаемся в главное меню 👋",
        reply_markup=reply_markup
    )
async def admin_handle_management(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик управления бронями админом"""
    if not is_admin(update.effective_user.id):
        return
    
    text = update.message.text
    
    # Возврат в админ-меню
    if text == "🔙 В админ-меню":
        keyboard = [
            ["📊 Статистика", "📅 Брони на сегодня"],
            ["🗓️ Брони на завтра", "❌ Управление бронями"],
            ["🔙 В главное меню"]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        await update.message.reply_text("Возвращаемся в админ-панель", reply_markup=reply_markup)
        context.user_data.clear()
        return
    
    # Отмена брони админом
    if text.startswith("❌ Отменить бронь админ "):
        try:
            booking_num = int(text.replace("❌ Отменить бронь админ ", ""))
            booking_ids = context.user_data.get('admin_manage_bookings', {})
            
            if booking_num in booking_ids:
                booking_id = booking_ids[booking_num]
                
                # Находим и отменяем бронь
                db = get_db()
                booking = db.query(Booking).filter(Booking.id == booking_id).first()
                
                if booking:
                    old_status = booking.status
                    booking.status = 'cancelled_by_admin'
                    db.commit()
                    
                    # Пытаемся уведомить пользователя
                    try:
                        from services.reminder_service import ReminderService
                        reminder_service = ReminderService(context.bot.token)
                        
                        message = (
                            "🚫 **Ваша бронь отменена администратором**\n\n"
                            f"📅 Бронь на {booking.booking_date.strftime('%d.%m.%Y %H:%M')}\n"
                            f"🪑 Столик {booking.table_number}\n\n"
                            f"По вопросам обращайтесь к администрации."
                        )
                        
                        await reminder_service.bot.send_message(
                            chat_id=booking.user_id,
                            text=message,
                            parse_mode='Markdown'
                        )
                    except Exception as e:
                        print(f"Не удалось уведомить пользователя: {e}")
                    
                    # Возвращаем в админ-меню
                    keyboard = [
                        ["📊 Статистика", "📅 Брони на сегодня"],
                        ["🗓️ Брони на завтра", "❌ Управление бронями"],
                        ["🔙 В главное меню"]
                    ]
                    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
                    
                    await update.message.reply_text(
                        f"✅ Бронь пользователя {booking.user_name} отменена!\n"
                        f"📅 {booking.booking_date.strftime('%d.%m.%Y %H:%M')}\n"
                        f"🪑 Столик {booking.table_number}",
                        reply_markup=reply_markup
                    )
                else:
                    await update.message.reply_text("❌ Бронь не найдена")
                
                db.close()
            else:
                await update.message.reply_text("❌ Бронь не найдена")
                
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка при отмене: {e}")
    
    context.user_data.clear()
