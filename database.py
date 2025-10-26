from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import config
from models import Base, Booking, Table

engine = create_engine(config.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    
    # Создаем столики если их нет
    db = SessionLocal()
    try:
        # Проверяем есть ли уже столики
        existing_tables = db.query(Table).count()
        if existing_tables == 0:
            # Создаем 10 столиков
            for i in range(1, 11):
                table = Table(
                    number=i,
                    capacity=4 if i <= 5 else 2  # первые 5 столиков на 4 человека, остальные на 2
                )
                db.add(table)
            db.commit()
            print("✅ Создано 10 столиков")
    except Exception as e:
        print(f"❌ Ошибка создания столиков: {e}")
    finally:
        db.close()

def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()
