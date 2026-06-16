from django.urls import path
from .views import LocationListCreateView, LocationExportView

urlpatterns = [
    path('', LocationListCreateView.as_view(), name='location-list'),
    path('export/', LocationExportView.as_view(), name='location-export'), # Новий ендпоінт
]