from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('products/', views.admin_product_list, name='admin_product_list'),
    path('products/add/', views.admin_product_add, name='admin_product_add'),
    path('products/<int:pk>/edit/', views.admin_product_edit, name='admin_product_edit'),
    path('products/<int:pk>/delete/', views.admin_product_delete, name='admin_product_delete'),
    path('orders/', views.admin_order_list, name='admin_order_list'),
    path('orders/<int:pk>/', views.admin_order_detail, name='admin_order_detail'),
    path('orders/<int:pk>/update-status/', views.update_order_status, name='update_order_status'),
    path('login/', views.admin_login_view, name='admin_login'),
    path('logout/', views.admin_logout_view, name='admin_logout'),
    path('api/analytics/', views.AnalyticsView.as_view(), name='admin_analytics'),
]
