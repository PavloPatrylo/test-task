from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Subscription, Location

@shared_task
def send_new_review_notification(location_id: int, review_text: str):
    """
    Асинхронна задача для розсилки листів підписникам локації.
    """
    # 1. Отримуємо локацію
    location = Location.objects.get(id=location_id)
    
    # 2. Шукаємо всіх користувачів, які підписані на неї
    # select_related оптимізує SQL-запит, підтягуючи дані користувачів одразу
    subscriptions = Subscription.objects.filter(location=location).select_related('user')
    
    # 3. Формуємо список email-адрес
    recipient_list = [sub.user.email for sub in subscriptions if sub.user.email]
    
    if not recipient_list:
        return "Немає підписників з валідною поштою"

    # 4. Формуємо та відправляємо лист
    subject = f"Новий відгук на локацію: {location.name}"
    message = f"Один із користувачів щойно залишив новий відгук:\n\n\"{review_text}\"\n\nПоспішайте переглянути!"
    
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=recipient_list,
        fail_silently=False,
    )
    
    return f"Успішно відправлено {len(recipient_list)} листів"