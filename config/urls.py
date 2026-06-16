from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),
    path('api/locations/', include('locations.urls')),
    path('api/', include('reviews.urls')), 
    
    # --- SWAGGER UI ---
    # 1. Цей шлях генерує сам JSON-файл зі структурою всього твого коду
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    # 2. А цей шлях малює красивий інтерфейс (Swagger UI) на основі файлу вище
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]