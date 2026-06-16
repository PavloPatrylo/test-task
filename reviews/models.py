from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from locations.models import Location

class Review(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='reviews'
    )
    location = models.ForeignKey(
        Location, 
        on_delete=models.CASCADE, 
        related_name='reviews'
    )
    text = models.TextField(verbose_name="Текст відгуку")
    score = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Оцінка"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.user.username} for {self.location.name}"


class ReviewVote(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='review_votes'
    )
    review = models.ForeignKey(
        Review, 
        on_delete=models.CASCADE, 
        related_name='votes'
    )
    is_like = models.BooleanField(default=True)

    class Meta:
        # один користувач може проголосувати за один відгук лише один раз
        unique_together = ('user', 'review')

    def __str__(self):
        vote_type = "Like" if self.is_like else "Dislike"
        return f"{vote_type} by {self.user.username} on Review #{self.review.id}"
    
class Subscription(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='subscriptions'
    )
    location = models.ForeignKey(
        Location, 
        on_delete=models.CASCADE, 
        related_name='subscriptions'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # один користувач може підписатися на конкретну локацію лише один раз (many to many)
        unique_together = ('user', 'location')
        verbose_name = "Підписка"
        verbose_name_plural = "Підписки"

    def __str__(self):
        return f"Підписка {self.user.username} на {self.location.name}"