from telegram import Update, ReplyKeyboardRemove, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from datetime import datetime, timedelta
from database import get_db
from models import Booking
from utils.date_parser import parse_date_time
from utils.table_finder import find_available_tables

async def booking_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Кнопка 'Забронировать столик'"""
    await update.message.reply_text(
        "👥 **На сколько гостей бронируем?**\n\n"
        "Выберите количество гостей:",
        reply_markup=ReplyKeyboardMarkup([
            ["1 гость", "2 гостя"],
            ["3 гостя", "4 гостя"],
            ["5+ гостей", "🔙 Назад"]
        ], resize_keyboard=True)
    )
    context.user_data['waiting_for'] = 'guests_count'

async def handle_guests_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора количества гостей"""
    text = update.message.text
    
    if text == "🔙 Назад":
        keyboard = [
            ["📅 Забронировать столик"],
            ["❌ Отменить бронь", "📊 Мои бронирования"]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        await update.message.reply_text("Возвращаемся в главное меню", reply_markup=reply_markup)
        context.user_data.clear()
        return
    
    # Определяем количество гостей
    guests_mapping = {
        "1 гость": 1,
        "2 гостя": 2, 
        "3 гостя": 3,
        "4 гостя": 4,
        "5+ гостей": 5
    }
    
    if text in guests_mapping:
        guests_count = guests_mapping[text]
        context.user_data['guests_count'] = guests_count
        
        await update.message.reply_text(
            "📅 **Введите дату и время:**\n\n"
            "• *Сегодня 19:00* - на сегодня\n"
            "• *Завтра 14:30* - на завтра\n" 
            "• *Послезавтра 12:00* - на послезавтра\n"
            "• *15.12 18:00* - на конкретную дату\n\n"
            "**Примеры:**\n"
            "`завтра 19:00`\n"
            "`15.12 14:30`\n"
            "`послезавтра 12:00`",
            parse_mode='Markdown',
            reply_markup=ReplyKeyboardRemove()
        )
        context.user_data['waiting_for'] = 'booking_date'
    else:
        await update.message.reply_text("Пожалуйста, выберите количество гостей из кнопок")

async def booking_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Кнопка '❌ Отменить бронь' - показывает брони для отмены"""
    user = update.effective_user
    
    db = get_db()
    try:
        # Ищем активные брони пользователя
        active_bookings = db.query(Booking).filter(
            Booking.user_id == user.id,
            Booking.status == 'active',
            Booking.booking_date >= datetime.now()
        ).order_by(Booking.booking_date).all()
        
        if not active_bookings:
            await update.message.reply_text(
                "❌ У вас нет активных бронирований для отмены",
                reply_markup=context.user_data.get('main_keyboard')
            )
            return
        
        # Сохраняем ТОЛЬКО ID броней в контекст
        context.user_data['cancelable_booking_ids'] = {
            i: booking.id for i, booking in enumerate(active_bookings, 1)
        }
        
        # Формируем список с кнопками для отмены
        bookings_text = "🗑️ **Выберите бронь для отмены:**\n\n"
        
        for i, booking in enumerate(active_bookings, 1):
            booking_date = booking.booking_date.strftime('%d.%m.%Y %H:%M')
            bookings_text += f"{i}. {booking_date} - столик {booking.table_number}\n"
        
        # Создаем клавиатуру с номерами броней
        keyboard = []
        for i in range(1, len(active_bookings) + 1):
            keyboard.append([f"❌ Отменить бронь {i}"])
        
        keyboard.append(["🔙 Назад"])
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        
        await update.message.reply_text(
            bookings_text,
            reply_markup=reply_markup
        )
        
        context.user_data['waiting_for'] = 'cancel_choice'
        
    except Exception as e:
        await update.message.reply_text(
            "❌ Ошибка при загрузке бронирований",
            reply_markup=context.user_data.get('main_keyboard')
        )
    finally:
        db.close()
        
async def booking_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Кнопка '📊 Мои бронирования' - показывает активные брони"""
    user = update.effective_user
    
    db = get_db()
    try:
        # Ищем активные брони пользователя
        active_bookings = db.query(Booking).filter(
            Booking.user_id == user.id,
            Booking.status == 'active',
            Booking.booking_date >= datetime.now()  # только будущие брони
        ).order_by(Booking.booking_date).all()
        
        if not active_bookings:
            await update.message.reply_text(
                "📭 У вас нет активных бронирований\n\n"
                "Хотите забронировать столик? 🍽️",
                reply_markup=context.user_data.get('main_keyboard')
            )
            return
        
        # Формируем список броней
        bookings_text = "📋 **Ваши активные брони:**\n\n"
        
        for i, booking in enumerate(active_bookings, 1):
            booking_date = booking.booking_date.strftime('%d.%m.%Y в %H:%M')
            bookings_text += (
                f"{i}. 🗓️ **{booking_date}**\n"
                f"   👥 Гостей: {booking.guests}\n"
                f"   🪑 Столик: {booking.table_number}\n"
                f"   📞 Телефон: {booking.phone or 'не указан'}\n\n"
            )
        
        # Добавляем кнопки для управления
        keyboard = [
            ["📅 Забронировать столик"],
            ["❌ Отменить бронь", "📊 Мои бронирования"]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        
        await update.message.reply_text(
            bookings_text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        
    except Exception as e:
        await update.message.reply_text(
            "❌ Ошибка при загрузке бронирований",
            reply_markup=context.user_data.get('main_keyboard')
        )
    finally:
        db.close()

async def booking_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстового ввода (дата/время)"""
    user_text = update.message.text
    user = update.effective_user
    
    if context.user_data.get('waiting_for') == 'booking_date':
        # Парсим дату
        parsed_date, message = parse_date_time(user_text)
        
        if not parsed_date:
            await update.message.reply_text(
                f"{message}\n\nПопробуйте еще раз:",
                reply_markup=ReplyKeyboardRemove()
            )
            return
        
        # Получаем количество гостей
        guests_count = context.user_data.get('guests_count', 2)
        
        # Проверяем доступные столики с учетом гостей
        available_tables = find_available_tables(parsed_date, guests=guests_count)
        
        if not available_tables:
            await update.message.reply_text(
                f"❌ К сожалению, на это время нет столиков на {guests_count} гостей!\n"
                "Попробуйте другое время или уменьшите количество гостей:",
                reply_markup=ReplyKeyboardRemove()
            )
            return
        
        # Сохраняем данные
        context.user_data['booking_details'] = {
            'date_text': user_text,
            'parsed_date': parsed_date,
            'user_id': user.id,
            'user_name': user.first_name,
            'guests_count': guests_count,
            'available_tables': [table.number for table in available_tables]
        }
        
        # Просим телефон
        await update.message.reply_text(
            "📞 **Укажите ваш телефон для связи:**\n\n"
            "Можно в формате:\n"
            "• +7 999 123-45-67\n"
            "• 89991234567\n"
            "• Пропустить (не указывать)",
            reply_markup=ReplyKeyboardMarkup([
                ["📞 Пропустить"]
            ], resize_keyboard=True)
        )
        context.user_data['waiting_for'] = 'phone_input'

async def handle_phone_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ввода телефона"""
    text = update.message.text
    booking_details = context.user_data.get('booking_details', {})
    
    # Обработка "Пропустить"
    if text == "📞 Пропустить":
        phone = "не указан"
    else:
        # Простая валидация телефона
        phone = text.strip()
        # Можно добавить нормальную валидацию
    
    booking_details['phone'] = phone
    context.user_data['booking_details'] = booking_details
    
    # Показываем подтверждение
    keyboard = [["✅ Подтвердить бронь", "❌ Отменить процесс"]]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    parsed_date = booking_details['parsed_date']
    guests_count = booking_details['guests_count']
    table_number = booking_details['available_tables'][0] if booking_details['available_tables'] else 1
    
    await update.message.reply_text(
        f"📋 **Проверьте детали брони:**\n\n"
        f"👤 Имя: {booking_details['user_name']}\n"
        f"📞 Телефон: {phone}\n"
        f"📅 Дата: {parsed_date.strftime('%d.%m.%Y %H:%M')}\n"
        f"👥 Гостей: {guests_count}\n"
        f"🪑 Столик: {table_number}\n\n"
        f"Всё верно?",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    context.user_data['waiting_for'] = 'confirmation'
        
async def booking_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Кнопка '✅ Подтвердить бронь'"""
    if update.message.text == "✅ Подтвердить бронь":
        booking_details = context.user_data.get('booking_details', {})
        
        # Парсим дату заново для точности
        user_text = booking_details.get('date_text', 'завтра 19:00')
        parsed_date, message = parse_date_time(user_text)
        
        if not parsed_date:
            parsed_date = datetime.now() + timedelta(days=1)
            date_display = "ЗАВТРА 19:00"
        else:
            date_display = parsed_date.strftime('%d.%m.%Y в %H:%M')
        
        # Берем данные
        guests_count = booking_details.get('guests_count', 2)
        phone = booking_details.get('phone', 'не указан')
        available_tables = booking_details.get('available_tables', [1])
        table_number = available_tables[0] if available_tables else 1
        
        db = get_db()
        try:
            new_booking = Booking(
                user_id=booking_details['user_id'],
                user_name=booking_details['user_name'],
                phone=phone,
                booking_date=parsed_date,
                guests=guests_count,
                table_number=table_number
            )
            
            db.add(new_booking)
            db.commit()
            
            keyboard = [
                ["📅 Забронировать столик"],
                ["❌ Отменить бронь", "📊 Мои бронирования"]
            ]
            reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
            
            await update.message.reply_text(
                f"🎉 **Бронь успешно создана!**\n\n"
                f"📅 На {date_display}\n"
                f"👥 Гостей: {guests_count}\n"
                f"🪑 Столик: {table_number}\n"
                f"📞 Телефон: {phone}\n\n"
                f"Ждем вас! ☕",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
            
        except Exception as e:
            await update.message.reply_text("❌ Ошибка при сохранении")
        finally:
            db.close()
            
        context.user_data.clear()
        
async def booking_cancel_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Кнопка '❌ Отменить процесс' (при подтверждении)"""
    keyboard = [
        ["📅 Забронировать столик"],
        ["❌ Отменить бронь", "📊 Мои бронирования"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        "❌ Бронирование отменено.",
        reply_markup=reply_markup
    )
    context.user_data.clear()
    
async def handle_cancel_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора брони для отмены"""
    text = update.message.text
    
    if text == "🔙 Назад":
        keyboard = [
            ["📅 Забронировать столик"],
            ["❌ Отменить бронь", "📊 Мои бронирования"]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        await update.message.reply_text("Возвращаемся в главное меню 🏠", reply_markup=reply_markup)
        context.user_data.clear()
        return
    
    if text.startswith("❌ Отменить бронь "):
        try:
            booking_num = int(text.replace("❌ Отменить бронь ", ""))
            booking_ids = context.user_data.get('cancelable_booking_ids', {})
            
            if booking_num in booking_ids:
                booking_id = booking_ids[booking_num]
                
                # Находим и обновляем бронь в базе
                db = get_db()
                booking = db.query(Booking).filter(Booking.id == booking_id).first()
                
                if booking:
                    booking.status = 'cancelled'
                    db.commit()
                    
                    keyboard = [
                        ["📅 Забронировать столик"],
                        ["❌ Отменить бронь", "📊 Мои бронирования"]
                    ]
                    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
                    
                    date_str = booking.booking_date.strftime('%d.%m.%Y %H:%M')
                    await update.message.reply_text(
                        f"✅ Бронь на {date_str} отменена!",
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

async def handle_all_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Умный обработчик ВСЕГО текста"""
    user_text = update.message.text
    current_state = context.user_data.get('waiting_for')
    
    print(f"DEBUG: Текст '{user_text}', состояние '{current_state}'")  # ДЕБАГ
    
    if current_state == 'phone_input':
        await handle_phone_input(update, context)
    elif current_state == 'booking_date':
        await booking_text(update, context)
    elif current_state == 'guests_count':
        await handle_guests_selection(update, context)
    else:
        # Если непонятно что делать - показываем старт
        await start_command(update, context)
