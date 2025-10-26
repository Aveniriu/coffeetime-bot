from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Table(Base):
    __tablename__ = "tables"
    
    id = Column(Integer, primary_key=True)
    number = Column(Integer, unique=True, nullable=False)
    capacity = Column(Integer, default=2)  # вместимость
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"Table(№{self.number}, {self.capacity} чел.)"

class Booking(Base):
    __tablename__ = "bookings"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    user_name = Column(String, nullable=False)
    phone = Column(String)
    booking_date = Column(DateTime, nullable=False)
    guests = Column(Integer, default=1)
    table_number = Column(Integer)
    status = Column(String, default="active")
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"Booking({self.user_name} на {self.booking_date})"
