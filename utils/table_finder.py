from datetime import datetime, timedelta
from database import get_db
from models import Booking, Table

def find_available_tables(booking_date, guests=2):
    """
    Находит свободные столики на указанную дату
    """
    db = get_db()
    try:
        # Временной диапазон для проверки (бронь длится 2 часа)
        time_before = booking_date - timedelta(hours=2)
        time_after = booking_date + timedelta(hours=2)
        
        # Находим занятые столики в этот промежуток времени
        busy_tables = db.query(Booking.table_number).filter(
            Booking.booking_date.between(time_before, time_after),
            Booking.status == 'active'
        ).all()
        
        busy_table_numbers = [table[0] for table in busy_tables]
        
        # Находим все подходящие столики
        available_tables = db.query(Table).filter(
            Table.capacity >= guests,
            Table.is_active == True,
            ~Table.number.in_(busy_table_numbers) if busy_table_numbers else True
        ).order_by(Table.capacity).all()
        
        return available_tables
        
    except Exception as e:
        print(f"Ошибка поиска столиков: {e}")
        return []
    finally:
        db.close()
