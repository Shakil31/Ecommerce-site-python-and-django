from django.urls import path
from .views import WishlistView, AddToWishlistView, RemoveFromWishlistView, MergeWishlistView

urlpatterns = [
    path("", WishlistView.as_view()),
    path("add/", AddToWishlistView.as_view()),
    path("remove/<int:pk>/", RemoveFromWishlistView.as_view()),
    path("merge/", MergeWishlistView.as_view()),
]
