from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from .services import create_user, request_password_reset, confirm_password_reset
from .services import create_user

class CSRFTokenView(APIView):
    """Ендпоінт для отримання CSRF-токена (встановлює cookie csrftoken)"""
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'csrfToken': get_token(request)})

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')

        if not all([username, email, password]):
            return Response(
                {"error": "Усі поля (username, email, password) є обов'язковими"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = create_user(username=username, email=email, password=password)
            return Response({"message": "Користувача успішно створено"}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user) # Встановлює sessionid у cookies
            return Response({"message": "Успішний вхід"}, status=status.HTTP_200_OK)
        
        return Response(
            {"error": "Невірний логін або пароль"}, 
            status=status.HTTP_401_UNAUTHORIZED
        )

class LogoutView(APIView):
    def post(self, request):
        logout(request) # Видаляє сесію
        return Response({"message": "Ви успішно вийшли"}, status=status.HTTP_200_OK)
    
class PasswordResetRequestView(APIView):
    """
    POST: Приймає email і запускає процес відправки листа для скидання пароля.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response(
                {"error": "Поле email є обов'язковим"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        request_password_reset(email)
        
        # Завжди повертаємо 200 OK з міркувань безпеки
        return Response(
            {"message": "Якщо такий email зареєстровано, інструкції відправлено на пошту"}, 
            status=status.HTTP_200_OK
        )

class PasswordResetConfirmView(APIView):
    """
    POST: Встановлює новий пароль, використовуючи uid та токен з URL.
    """
    permission_classes = [AllowAny]

    def post(self, request, uidb64, token):
        new_password = request.data.get('new_password')

        if not new_password:
            return Response(
                {"error": "Поле new_password є обов'язковим"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        success = confirm_password_reset(uidb64, token, new_password)

        if success:
            return Response({"message": "Пароль успішно змінено"}, status=status.HTTP_200_OK)
            
        return Response(
            {"error": "Недійсне або протерміноване посилання для скидання"}, 
            status=status.HTTP_400_BAD_REQUEST
        )