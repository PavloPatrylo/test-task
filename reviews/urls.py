from django.urls import path
from .views import LocationReviewListCreateView, ReviewVoteView

from .views import LocationReviewListCreateView, ReviewVoteView, SubscribeLocationView

urlpatterns = [
    path('locations/<int:location_id>/reviews/', LocationReviewListCreateView.as_view(), name='location-reviews'),
    path('reviews/<int:review_id>/vote/', ReviewVoteView.as_view(), name='review-vote'),
    # Новий маршрут:
    path('locations/<int:location_id>/subscribe/', SubscribeLocationView.as_view(), name='location-subscribe'),
]