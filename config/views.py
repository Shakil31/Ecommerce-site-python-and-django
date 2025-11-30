from django.shortcuts import render

from products.models import Product

def home(request):
    products = Product.objects.all()[:4]
    return render(request, 'index.html', {'products': products})
