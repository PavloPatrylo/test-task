from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.http import HttpResponse

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

from .models import Location
from .serializers import LocationSerializer
from .services import create_location, get_locations_export_file

class LocationListCreateView(generics.ListCreateAPIView):
    """
    GET: Повертає список локацій із підтримкою фільтрації та пошуку (Кешується на 15 хвилин).
    POST: Створює нову локацію (тільки для авторизованих).
    """
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    permission_classes = [IsAuthenticatedOrReadOnly] 
    
    # Підключення фільтрації та пошуку
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['category']  
    search_fields = ['name', 'description']  

    # Додаємо кешування GET-запитів у Redis на 15 хвилин (60 секунд * 15)
    @method_decorator(cache_page(60 * 15))
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        # 1. Валідація вхідних даних
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # 2. Передача даних у сервісний шар
        location = create_location(
            name=serializer.validated_data['name'],
            description=serializer.validated_data['description'],
            category=serializer.validated_data.get('category', 'OTHER')
        )
        
        # 3. Формування відповіді
        response_serializer = self.get_serializer(location)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class LocationExportView(APIView):
    """
    GET /api/locations/export/?format=csv або ?format=json
    Експорт усіх локацій у вибраному форматі за допомогою Pandas.
    """
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request, *args, **kwargs):
        # Отримуємо формат із query-параметрів (дефолт: csv)
        export_format = request.query_params.get('format', 'csv').lower()
        
        if export_format not in ['csv', 'json']:
            return Response(
                {"error": "Непідтримуваний формат. Доступні лише 'csv' та 'json'."},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        # Викликаємо сервіс бізнес-логіки
        file_data, content_type, filename = get_locations_export_file(export_format)
        
        # Формуємо класичну HTTP-відповідь для завантаження файлів
        response = HttpResponse(file_data, content_type=content_type)
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response