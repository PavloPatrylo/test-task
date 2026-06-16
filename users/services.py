from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from .models import User

def create_user(username: str, email: str, password: str) -> User:
    # Твоя існуюча функція створення юзера
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password
    )
    return user

def request_password_reset(email: str) -> None:
    """
    Шукає користувача за email, генерує безпечний токен і відправляє лист.
    """
    user = User.objects.filter(email=email).first()
    if not user:
        # Ми свідомо нічого не робимо, якщо email не знайдено.
        # Це захист від перебору адрес (щоб зловмисники не дізналися, чи є такий email у базі)
        return

    # Кодуємо ID користувача у base64 для безпечної передачі через URL
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    # Генеруємо унікальний токен, який "згорить" після зміни пароля
    token = default_token_generator.make_token(user)

    # У реальному житті тут буде посилання на сторінку фронтенду (React/Vue)
    # Зараз ми просто формуємо посилання на наш майбутній ендпоінт
    reset_url = f"http://127.0.0.1:8000/api/auth/password-reset-confirm/{uid}/{token}/"

    send_mail(
        subject="Скидання пароля",
        message=f"Для встановлення нового пароля перейдіть за посиланням:\n{reset_url}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )

def confirm_password_reset(uidb64: str, token: str, new_password: str) -> bool:
    """
    Розкодовує ID, перевіряє валідність токена і встановлює новий пароль.
    """
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    # Перевіряємо, чи токен правильний і чи належить він цьому користувачу
    if user is not None and default_token_generator.check_token(user, token):
        user.set_password(new_password)
        user.save()
        return True
        
    return False