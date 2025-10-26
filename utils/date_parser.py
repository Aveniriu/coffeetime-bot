import re
from datetime import datetime, timedelta

def parse_date_time(text):
    """
    Простой парсер русских дат
    """
    text = text.lower().strip()
    now = datetime.now()
    
    # Сегодня + время
    today_match = re.match(r'сегодня\s+(\d{1,2}):(\d{2})', text)
    if today_match:
        hours, minutes = int(today_match[1]), int(today_match[2])
        result = now.replace(hour=hours, minute=minutes, second=0, microsecond=0)
        if result > now:
            return result, "✅ Сегодня"
        else:
            return None, "❌ Это время уже прошло сегодня"
    
    # Завтра + время  
    tomorrow_match = re.match(r'завтра\s+(\d{1,2}):(\d{2})', text)
    if tomorrow_match:
        hours, minutes = int(tomorrow_match[1]), int(tomorrow_match[2])
        result = (now + timedelta(days=1)).replace(hour=hours, minute=minutes, second=0, microsecond=0)
        return result, "✅ Завтра"
    
    # Послезавтра + время
    after_tomorrow_match = re.match(r'послезавтра\s+(\d{1,2}):(\d{2})', text)
    if after_tomorrow_match:
        hours, minutes = int(after_tomorrow_match[1]), int(after_tomorrow_match[2])
        result = (now + timedelta(days=2)).replace(hour=hours, minute=minutes, second=0, microsecond=0)
        return result, "✅ Послезавтра"
    
    # Дата ДД.ММ + время
    date_match = re.match(r'(\d{1,2})\.(\d{1,2})\s+(\d{1,2}):(\d{2})', text)
    if date_match:
        day, month, hours, minutes = int(date_match[1]), int(date_match[2]), int(date_match[3]), int(date_match[4])
        year = now.year
        try:
            result = datetime(year, month, day, hours, minutes, 0)
            # Если дата уже прошла в этом году - берем следующий год
            if result < now:
                result = datetime(year + 1, month, day, hours, minutes, 0)
            return result, "✅ По дате"
        except ValueError:
            return None, "❌ Неверная дата"
    
    # Просто время (по умолчанию сегодня)
    time_match = re.match(r'(\d{1,2}):(\d{2})', text)
    if time_match:
        hours, minutes = int(time_match[1]), int(time_match[2])
        result = now.replace(hour=hours, minute=minutes, second=0, microsecond=0)
        if result > now:
            return result, "✅ Сегодня"
        else:
            # Если время прошло - на завтра
            result = (now + timedelta(days=1)).replace(hour=hours, minute=minutes, second=0, microsecond=0)
            return result, "✅ Завтра (время уже прошло)"
    
    return None, "❌ Не понимаю формат. Используйте: 'завтра 19:00' или '15.12 14:30'"
