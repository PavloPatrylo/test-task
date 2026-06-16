from django.contrib import admin
from .models import Review, ReviewVote, Subscription

admin.site.register(Review)
admin.site.register(ReviewVote)
admin.site.register(Subscription)