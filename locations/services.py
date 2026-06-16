from .models import Location
import io
import pandas as pd
from django.utils import timezone
from .models import Location


def create_location(name: str, description: str, category: str) -> Location:
    """
    Чиста функція для створення локації.
    Ізолює роботу з базою даних від HTTP-контролерів.
    """
    location = Location.objects.create(
        name=name,
        description=description,
        category=category
    )
    return location

def get_locations_export_file(export_format: str) -> tuple[str, str, str]:
    """
    Генерує файл експорту локацій за допомогою Pandas.
    Повертає кортеж: (вміст_файлу, content_type, filename)
    """
    # 1. Витягуємо дані з БД через values(), що повертає список словників, 
    # який Pandas DataFrame приймає миттєво без зайвих ітерацій.
    queryset = Location.objects.values('id', 'name', 'description', 'category', 'rating', 'created_at')
    df = pd.DataFrame(list(queryset))
    
    # 2. Якщо дані є, форматуємо дату у зручний вигляд для звітів
    if not df.empty and 'created_at' in df.columns:
        df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d %H:%M:%S')
    
    # Генеруємо таймстемп для унікальності назви файлу
    timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
    
    # 3. Форматування відповідно до запиту користувача
    if export_format == 'json':
        json_data = df.to_json(orient='records', force_ascii=False)
        filename = f"locations_{timestamp}.json"
        return json_data, 'application/json', filename
        
    # За замовчуванням генеруємо CSV за допомогою StringIO (запис у пам'ять без створення файлів на диску)
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False, encoding='utf-8')
    filename = f"locations_{timestamp}.csv"
    return csv_buffer.getvalue(), 'text/csv', filename