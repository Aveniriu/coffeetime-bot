import logging
import asyncio
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from config import config
from database import init_db
from handlers.start import start_command
import handlers.booking as booking_handlers
import handlers.admin as admin_handlers
from services.reminder_service import ReminderService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_reminders():
    """Функция для планировщика - проверяет напоминания"""
    try:
        reminder_service = ReminderService(config.BOT_TOKEN)
        asyncio.run(reminder_service.check_and_send_reminders())
    except Exception as e:
        logger.error(f"❌ Ошибка в планировщике: {e}")

def setup_scheduler():
    """Настраивает планировщик"""
    scheduler = BackgroundScheduler()
    
    scheduler.add_job(
        check_reminders,
        trigger=IntervalTrigger(minutes=10),
        id='reminder_check'
    )
    
    scheduler.start()
    logger.info("✅ Планировщик напоминаний запущен (каждые 10 минут)")
    return scheduler

def main():
    init_db()
    logger.info("✅ База данных готова")
    
    # Запускаем планировщик
    scheduler = setup_scheduler()
    
    application = Application.builder().token(config.BOT_TOKEN).build()
    
    # Обработчики команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("admin", admin_handlers.admin_start))
    
    # Обработчики кнопок пользователя
    application.add_handler(MessageHandler(filters.Text("📅 Забронировать столик"), booking_handlers.booking_start))
    application.add_handler(MessageHandler(filters.Text("❌ Отменить бронь"), booking_handlers.booking_cancel))
    application.add_handler(MessageHandler(filters.Text("📊 Мои бронирования"), booking_handlers.booking_list))
    application.add_handler(MessageHandler(filters.Text("✅ Подтвердить бронь"), booking_handlers.booking_confirm))
    application.add_handler(MessageHandler(filters.Text("❌ Отменить процесс"), booking_handlers.booking_cancel_process))
    application.add_handler(MessageHandler(filters.Regex(r"^❌ Отменить бронь \d+$"), booking_handlers.handle_cancel_choice))
    application.add_handler(MessageHandler(filters.Text("🔙 Назад"), booking_handlers.handle_cancel_choice))
    
    # Обработчики выбора гостей
    application.add_handler(MessageHandler(filters.Text("1 гость"), booking_handlers.handle_guests_selection))
    application.add_handler(MessageHandler(filters.Text("2 гостя"), booking_handlers.handle_guests_selection))
    application.add_handler(MessageHandler(filters.Text("3 гостя"), booking_handlers.handle_guests_selection))
    application.add_handler(MessageHandler(filters.Text("4 гостя"), booking_handlers.handle_guests_selection))
    application.add_handler(MessageHandler(filters.Text("5+ гостей"), booking_handlers.handle_guests_selection))
    
    # Обработчики телефона
    application.add_handler(MessageHandler(filters.Text("📞 Пропустить"), booking_handlers.handle_phone_input))
    
    # Обработчики админ-панели
    application.add_handler(MessageHandler(filters.Text("📊 Статистика"), admin_handlers.admin_stats))
    application.add_handler(MessageHandler(filters.Text("📅 Брони на сегодня"), admin_handlers.admin_today_bookings))
    application.add_handler(MessageHandler(filters.Text("🗓️ Брони на завтра"), admin_handlers.admin_tomorrow_bookings))
    application.add_handler(MessageHandler(filters.Text("❌ Управление бронями"), admin_handlers.admin_manage_bookings))
    application.add_handler(MessageHandler(filters.Text("🔙 В главное меню"), admin_handlers.admin_back_to_main))
    application.add_handler(MessageHandler(filters.Text("🔙 В админ-меню"), admin_handlers.admin_handle_management))
    application.add_handler(MessageHandler(filters.Regex(r"^❌ Отменить бронь админ \d+$"), admin_handlers.admin_handle_management))
    
    # Обработчики текста (должны быть последними!)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, booking_handlers.handle_all_text))    
    logger.info("🚀 Бот запускается...")
    
    try:
        application.run_polling()
    except KeyboardInterrupt:
        logger.info("⏹️ Останавливаем бота...")
        scheduler.shutdown()

if __name__ == "__main__":
    main()
