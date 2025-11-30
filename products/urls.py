from django.urls import path
from .views import AddReviewView, UpdateDeleteReviewView

urlpatterns = [
    path("<int:pk>/reviews/add/", AddReviewView.as_view()),  # POST review
    path("reviews/<int:pk>/", UpdateDeleteReviewView.as_view()),  # GET/PUT/DELETE review
]
