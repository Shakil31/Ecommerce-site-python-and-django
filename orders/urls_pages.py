from django.urls import path
from .views import order_list_view, checkout_view, order_detail_view, cancel_order_view

urlpatterns = [
    path('', order_list_view, name='order_list'),
    path('checkout/', checkout_view, name='checkout'),
    path('<int:pk>/', order_detail_view, name='order_detail'),
    path('<int:pk>/cancel/', cancel_order_view, name='cancel_order'),
]
