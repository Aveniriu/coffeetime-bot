import logging
from telegram import Bot
from datetime import datetime, timedelta
from database import get_db
from models import Booking
from config import config

logger = logging.getLogger(__name__)

class ReminderService:
    def __init__(self, bot_token):
        self.bot = Bot(token=bot_token)
    
    async def check_and_send_reminders(self):
        """Проверяет и отправляет все напоминания"""
        await self._send_24h_reminders()
        await self._send_2h_reminders()
    
    async def _send_24h_reminders(self):
        """Отправляет напоминания за 24 часа"""
        db = get_db()
        try:
            # Брони через 24 часа (±30 минут)
            target_time = datetime.now() + timedelta(hours=24)
            time_start = target_time - timedelta(minutes=30)
            time_end = target_time + timedelta(minutes=30)
            
            upcoming_bookings = db.query(Booking).filter(
                Booking.booking_date.between(time_start, time_end),
                Booking.status == 'active'
            ).all()
            
            for booking in upcoming_bookings:
                try:
                    message = (
                        "🔔 **Напоминание за 24 часа!**\n\n"
                        f"📅 Ваша бронь на завтра в {booking.booking_date.strftime('%H:%M')}\n"
                        f"🪑 Столик: {booking.table_number}\n"
                        f"👥 Гостей: {booking.guests}\n\n"
                        f"Ждем вас в {config.CAFE_NAME}! ☕"
                    )
                    
                    await self.bot.send_message(
                        chat_id=booking.user_id,
                        text=message,
                        parse_mode='Markdown'
                    )
                    logger.info(f"✅ Отправлено 24h напоминание пользователю {booking.user_id}")
                    
                except Exception as e:
                    logger.error(f"❌ Ошибка отправки 24h: {e}")
                    
        except Exception as e:
            logger.error(f"❌ Ошибка в 24h reminders: {e}")
        finally:
            db.close()
    
    async def _send_2h_reminders(self):
        """Отправляет напоминания за 2 часа"""
        db = get_db()
        try:
            # Брони через 2 часа (±30 минут)
            target_time = datetime.now() + timedelta(hours=2)
            time_start = target_time - timedelta(minutes=30)
            time_end = target_time + timedelta(minutes=30)
            
            upcoming_bookings = db.query(Booking).filter(
                Booking.booking_date.between(time_start, time_end),
                Booking.status == 'active'
            ).all()
            
            for booking in upcoming_bookings:
                try:
                    message = (
                        "⏰ **Скоро к нам!**\n\n"
                        f"📅 Через 2 часа ваша бронь на {booking.booking_date.strftime('%H:%M')}\n"
                        f"🪑 Столик: {booking.table_number}\n"
                        f"👥 Гостей: {booking.guests}\n\n"
                        f"Не опаздывайте! 😊"
                    )
                    
                    await self.bot.send_message(
                        chat_id=booking.user_id,
                        text=message,
                        parse_mode='Markdown'
                    )
                    logger.info(f"✅ Отправлено 2h напоминание пользователю {booking.user_id}")
                    
                except Exception as e:
                    logger.error(f"❌ Ошибка отправки 2h: {e}")
                    
        except Exception as e:
            logger.error(f"❌ Ошибка в 2h reminders: {e}")
        finally:
            db.close()
