from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from products.views import ProductViewSet, CategoryViewSet
from .views import home
from django.conf import settings
from django.conf.urls.static import static

router = DefaultRouter()
router.register('products', ProductViewSet)
router.register('categories', CategoryViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),

    # Djoser auth routes
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.jwt")),
    path("auth/", include("authentication.urls")),
    
    # API Routes
    path("api/", include(router.urls)),
    path("api/orders/", include("orders.urls")),
    path("api/cart/", include("cart.urls")),
    path("api/wishlist/", include("wishlist.urls")),
    path('api/payments/', include('payments.urls')),
    path("api/products/", include("products.urls")),
    
    # Frontend/Page Routes
    path("orders/", include("orders.urls_pages")),
    path("cart/", include("cart.urls_pages")),
    path("products/", include("products.urls_pages")),
    path("custom-admin/", include("custom_admin.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
