from django.db import models

class LocationCategory(models.TextChoices):
    RESTAURANT = 'RESTAURANT', 'Ресторан'
    CAFE = 'CAFE', 'Кафе'
    PARK = 'PARK', 'Парк'
    MUSEUM = 'MUSEUM', 'Музей'
    OTHER = 'OTHER', 'Інше'

class Location(models.Model):
    name = models.CharField(max_length=255, verbose_name="Назва")
    description = models.TextField(verbose_name="Опис")
    category = models.CharField(
        max_length=50, 
        choices=LocationCategory.choices, 
        default=LocationCategory.OTHER,
        verbose_name="Категорія"
    )
    rating = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        default=0.00,
        verbose_name="Рейтинг"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-rating']
        verbose_name = "Локація"
        verbose_name_plural = "Локації"

    def __str__(self):
        return self.name