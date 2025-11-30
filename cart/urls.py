from django.urls import path
from .views import CartView, AddToCartView, RemoveFromCartView, MergeCartView

urlpatterns = [
    path("", CartView.as_view()),                    # GET cart
    path("add/", AddToCartView.as_view()),           # POST add
    path("remove/<int:pk>/", RemoveFromCartView.as_view()),  # DELETE remove
    path("merge/", MergeCartView.as_view()),
]
