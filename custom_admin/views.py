from django.shortcuts import render, redirect
from django.contrib.auth.decorators import user_passes_test, login_required
from django.contrib.auth import authenticate, login, logout
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from products.models import Product, ProductImage
from orders.models import Order, OrderItem
from authentication.models import CustomUser

def is_superuser(user):
    return user.is_superuser

class AnalyticsView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        # 1. Total Stats
        total_sales = Order.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        total_orders = Order.objects.count()
        total_users = CustomUser.objects.count()
        total_products = Product.objects.count()

        # 2. Monthly Sales Chart
        monthly_sales = Order.objects.annotate(month=TruncMonth('created_at')).values('month').annotate(total=Sum('total_amount')).order_by('month')
        chart_data = [
            {'month': entry['month'].strftime('%Y-%m'), 'sales': entry['total']}
            for entry in monthly_sales if entry['month']
        ]

        # 3. Best Selling Products
        best_selling = OrderItem.objects.values('product__title').annotate(total_sold=Sum('quantity')).order_by('-total_sold')[:5]
        best_selling_data = [
            {'name': entry['product__title'], 'sold': entry['total_sold']}
            for entry in best_selling if entry['product__title']
        ]

        # 4. Recent Orders
        recent_orders = Order.objects.all().order_by('-created_at')[:5]
        recent_orders_data = [
            {
                'id': order.id,
                'user': order.user.email,
                'total': order.total_amount,
                'status': order.status,
                'date': order.created_at
            }
            for order in recent_orders
        ]

        return Response({
            'total_sales': total_sales,
            'total_orders': total_orders,
            'total_users': total_users,
            'total_products': total_products,
            'chart_data': chart_data,
            'best_selling': best_selling_data,
            'recent_orders': recent_orders_data
        })

@user_passes_test(is_superuser)
def admin_dashboard(request):
    # Keep existing view for template rendering if needed, or redirect to a frontend app that consumes the API
    return render(request, 'custom_admin/dashboard.html')

@user_passes_test(is_superuser)
def admin_product_list(request):
    products = Product.objects.all().order_by('-created_at')
    return render(request, 'custom_admin/products/list.html', {'products': products})

@user_passes_test(is_superuser)
def admin_product_add(request):
    if request.method == 'POST':
        # Handle form submission manually for simplicity or use Django Forms
        title = request.POST.get('title')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        description = request.POST.get('description')
        image = request.FILES.get('image')
        gallery_images = request.FILES.getlist('gallery_images')
        
        # Basic validation
        if title and price:
            product = Product.objects.create(
                title=title,
                price=price,
                stock=stock or 0,
                description=description,
                image=image,
                # category_id=... (assuming category handling later or optional)
                category_id=1 # Placeholder: ensure a category exists or handle it
            )
            
            for img in gallery_images:
                ProductImage.objects.create(product=product, image=img)
                
            return redirect('admin_product_list')
            
    return render(request, 'custom_admin/products/form.html')

@user_passes_test(is_superuser)
def admin_product_edit(request, pk):
    product = Product.objects.get(pk=pk)
    if request.method == 'POST':
        product.title = request.POST.get('title')
        product.price = request.POST.get('price')
        product.stock = request.POST.get('stock')
        product.description = request.POST.get('description')
        if request.FILES.get('image'):
            product.image = request.FILES.get('image')
        product.save()
        
        gallery_images = request.FILES.getlist('gallery_images')
        for img in gallery_images:
            ProductImage.objects.create(product=product, image=img)
            
        return redirect('admin_product_list')
        
    return render(request, 'custom_admin/products/form.html', {'product': product})

@user_passes_test(is_superuser)
def admin_product_delete(request, pk):
    if request.method == 'POST':
        product = Product.objects.get(pk=pk)
        product.delete()
    return redirect('admin_product_list')

@user_passes_test(is_superuser)
def admin_order_list(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'custom_admin/orders/list.html', {'orders': orders})

@user_passes_test(is_superuser)
def admin_order_detail(request, pk):
    order = Order.objects.get(pk=pk)
    return render(request, 'custom_admin/orders/detail.html', {'order': order})

@user_passes_test(is_superuser)
def update_order_status(request, pk):
    if request.method == 'POST':
        order = Order.objects.get(pk=pk)
        status = request.POST.get('status')
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save()
    return redirect('admin_order_detail', pk=pk)

def admin_login_view(request):
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('admin_dashboard')
        
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)
        
        if user is not None:
            if user.is_superuser:
                login(request, user)
                return redirect('admin_dashboard')
            else:
                return render(request, 'custom_admin/login.html', {'error': 'Access Denied. Admin privileges required.'})
        else:
            return render(request, 'custom_admin/login.html', {'error': 'Invalid credentials.'})
            
    return render(request, 'custom_admin/login.html')

def admin_logout_view(request):
    logout(request)
    return redirect('admin_login')
