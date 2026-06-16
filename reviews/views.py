from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated

from .models import Review, Subscription # Додай Subscription в імпорти
from .serializers import ReviewSerializer
from .services import add_review, toggle_review_vote
from django.shortcuts import get_object_or_404
from locations.models import Location



class LocationReviewListCreateView(generics.ListCreateAPIView):
    """
    GET: Отримати всі відгуки для конкретної локації.
    POST: Додати новий відгук до локації.
    """
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        # Повертаємо відгуки лише для тієї локації, ID якої передано в URL
        return Review.objects.filter(location_id=self.kwargs['location_id'])

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Викликаємо наш сервіс
        review = add_review(
            user=request.user,
            location_id=self.kwargs['location_id'],
            text=serializer.validated_data['text'],
            score=serializer.validated_data['score']
        )
        
        response_serializer = self.get_serializer(review)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class ReviewVoteView(APIView):
    """
    POST: Поставити лайк або дизлайк відгуку.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, review_id):
        # Очікуємо в JSON тілі щось типу {"is_like": true}
        is_like = request.data.get('is_like')
        
        if is_like is None:
            return Response(
                {"error": "Поле is_like є обов'язковим (true/false)"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        result = toggle_review_vote(
            user=request.user, 
            review_id=review_id, 
            is_like=bool(is_like)
        )
        
        return Response(result, status=status.HTTP_200_OK)
    

class SubscribeLocationView(APIView):
    """
    POST: Підписатися на локацію або скасувати підписку.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, location_id):
        location = get_object_or_404(Location, id=location_id)
        
        # get_or_create повертає об'єкт і булеве значення (створено чи вже існувало)
        subscription, created = Subscription.objects.get_or_create(
            user=request.user, 
            location=location
        )
        
        if not created:
            # Якщо підписка вже була, ми її видаляємо (логіка відписки)
            subscription.delete()
            return Response({"message": "Ви успішно відписалися від оновлень"}, status=status.HTTP_200_OK)
            
        return Response({"message": "Ви успішно підписалися на оновлення"}, status=status.HTTP_201_CREATED)