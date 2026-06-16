import os
from celery import Celery

# Вказуємо Celery, де шукати базові налаштування Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Створюємо екземпляр додатку Celery
app = Celery('config')

# Зчитуємо конфігурацію з settings.py. 
# namespace='CELERY' означає, що всі налаштування Celery матимуть префікс CELERY_ (наприклад, CELERY_BROKER_URL)
app.config_from_object('django.conf:settings', namespace='CELERY')

# Автоматично шукає файли tasks.py у всіх встановлених додатках (наприклад, у reviews/tasks.py)
app.autodiscover_tasks()