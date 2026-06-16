

from django.core.cache import cache
from django.db.models import Avg
from django.shortcuts import get_object_or_404
from locations.models import Location
from .models import Review, ReviewVote
from users.models import User
from .tasks import send_new_review_notification


def add_review(user: User, location_id: int, text: str, score: int) -> Review:
    location = get_object_or_404(Location, id=location_id)
    
    review = Review.objects.create(
        user=user,
        location=location,
        text=text,
        score=score
    )
    
    avg_score = location.reviews.aggregate(Avg('score'))['score__avg']
    location.rating = round(avg_score, 2) if avg_score else 0.00
    location.save()
    cache.clear()
    
    # ВИКЛИК CELERY ТАСКИ:
    # Метод .delay() відправляє задачу в чергу Redis і миттєво відпускає HTTP-запит
    send_new_review_notification.delay(location.id, text)
    
    return review

def toggle_review_vote(user: User, review_id: int, is_like: bool):
    """
    Ставить лайк/дизлайк відгуку. Якщо користувач вже голосував так само - голос знімається.
    Якщо голосував інакше - голос змінюється.
    """
    review = get_object_or_404(Review, id=review_id)
    
    # Шукаємо існуючий голос користувача за цей відгук
    vote = ReviewVote.objects.filter(user=user, review=review).first()
    
    if vote:
        if vote.is_like == is_like:
            # Якщо користувач натиснув на ту саму кнопку (наприклад, лайк -> лайк), видаляємо голос
            vote.delete()
            return {"message": "Голос видалено"}
        else:
            # Змінюємо лайк на дизлайк (або навпаки)
            vote.is_like = is_like
            vote.save()
            return {"message": "Голос змінено"}
    else:
        # Створюємо новий голос
        ReviewVote.objects.create(user=user, review=review, is_like=is_like)
        return {"message": "Голос додано"}