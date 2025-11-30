from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from .models import CustomUser

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if email and password:
            user = authenticate(request, username=email, password=password)
            if user is not None:
                # Get guest cart from session before login
                session_cart = request.session.get('cart', {})
                
                # Log the user in
                login(request, user)
                
                # Merge guest cart with user's database cart
                if session_cart:
                    from cart.models import Cart, CartItem
                    from products.models import Product
                    
                    # Get or create user's cart
                    user_cart, created = Cart.objects.get_or_create(user=user)
                    
                    # Add each item from session cart to database cart
                    for product_id, quantity in session_cart.items():
                        try:
                            product = Product.objects.get(id=product_id)
                            cart_item, created = CartItem.objects.get_or_create(
                                cart=user_cart,
                                product=product
                            )
                            if created:
                                cart_item.quantity = quantity
                            else:
                                # If item already exists, add quantities
                                cart_item.quantity += quantity
                            cart_item.save()
                        except Product.DoesNotExist:
                            continue
                    
                    # Clear the session cart after merging
                    request.session['cart'] = {}
                    request.session.modified = True
                
                return redirect('home')
            else:
                return render(request, 'auth/login.html', {'error': 'Invalid credentials'})
    
    return render(request, 'auth/login.html')

def register_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        re_password = request.POST.get('re_password')

        if password != re_password:
            return render(request, 'auth/register.html', {'error': 'Passwords do not match'})
        
        if CustomUser.objects.filter(email=email).exists():
            return render(request, 'auth/register.html', {'error': 'Email already exists'})

        try:
            # Get guest cart from session before creating user
            session_cart = request.session.get('cart', {})
            
            # Create user and log them in
            user = CustomUser.objects.create_user(email=email, password=password)
            login(request, user)
            
            # Merge guest cart with new user's cart
            if session_cart:
                from cart.models import Cart, CartItem
                from products.models import Product
                
                # Create user's cart
                user_cart = Cart.objects.create(user=user)
                
                # Add each item from session cart to database cart
                for product_id, quantity in session_cart.items():
                    try:
                        product = Product.objects.get(id=product_id)
                        CartItem.objects.create(
                            cart=user_cart,
                            product=product,
                            quantity=quantity
                        )
                    except Product.DoesNotExist:
                        continue
                
                # Clear the session cart after merging
                request.session['cart'] = {}
                request.session.modified = True
            
            return redirect('home')
        except Exception as e:
            return render(request, 'auth/register.html', {'error': str(e)})

    return render(request, 'auth/register.html')

def logout_view(request):
    logout(request)
    return redirect('home')
