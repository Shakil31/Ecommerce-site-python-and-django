from django.urls import path
from .views import OrderCreateView, OrderListView, UpdateOrderStatusView, OrderDetailView, ValidateCouponView

urlpatterns = [
    path("create/", OrderCreateView.as_view()),
    path("", OrderListView.as_view()),
    path("<int:pk>/", OrderDetailView.as_view()),
    path("validate-coupon/", ValidateCouponView.as_view()),
    path("update-status/<int:pk>/", UpdateOrderStatusView.as_view()),  # ADMIN ONLY
]
