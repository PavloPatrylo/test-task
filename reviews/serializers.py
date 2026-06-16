from rest_framework import serializers
from .models import Review, ReviewVote

class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'user', 'username', 'location', 'text', 'score', 'created_at']
        read_only_fields = ['user', 'location']