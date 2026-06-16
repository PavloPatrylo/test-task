from rest_framework import serializers
from .models import Location

class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id', 'name', 'description', 'category', 'rating', 'created_at']
        # Рейтинг та дата створюються системою, користувач не може передати їх у POST-запиті
        read_only_fields = ['rating', 'created_at']

    def validate_name(self, value):
        if len(value) < 3:
            raise serializers.ValidationError("Назва локації має містити щонайменше 3 символи.")
        return value