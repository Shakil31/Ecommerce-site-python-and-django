from django.shortcuts import render
from django.contrib.sessions.models import Session
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import generics, status, permissions
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
from products.models import Product



def get_user_cart(user):
    cart, created = Cart.objects.get_or_create(user=user)
    return cart

class CartView(APIView):

    def get(self, request):
        # LOGGED IN — return DB cart
        if request.user.is_authenticated:
            cart = get_user_cart(request.user)
            return Response(CartSerializer(cart).data)

        # GUEST — return session cart
        session_cart = request.session.get("cart", {})
        items = []

        for product_id, qty in session_cart.items():
            product = Product.objects.get(id=product_id)
            items.append({
                "product_id": product.id,
                "title": product.title,
                "price": product.price,
                "quantity": qty
            })

        return Response({"items": items})


@method_decorator(csrf_exempt, name='dispatch')
class RemoveFromCartView(APIView):
    permission_classes = []  # Allow both guest and logged-in users

    
    def delete(self, request, pk):
        print(f"DEBUG: Attempting to remove item with ID={pk}, User authenticated={request.user.is_authenticated}")
        try:
            # CASE 1: USER LOGGED IN
            if request.user.is_authenticated:
                cart = get_user_cart(request.user)
                print(f"DEBUG: Looking for CartItem with id={pk} in cart for user {request.user.email}")
                try:
                    item = CartItem.objects.get(cart=cart, id=pk)
                    print(f"DEBUG: Found item: {item.product.title}, deleting...")
                    item.delete()
                    return Response({"detail": "Item removed"}, status=200)
                except CartItem.DoesNotExist:
                    print(f"DEBUG: CartItem with id={pk} not found in user's cart")
                    return Response({"detail": "Item not found in your cart"}, status=404)
            
            # CASE 2: GUEST USER (SESSION CART)
            # For guest users, pk is the product ID
            session_cart = request.session.get("cart", {})
            
            if str(pk) in session_cart:
                del session_cart[str(pk)]
                request.session["cart"] = session_cart
                request.session.modified = True
                return Response({"detail": "Item removed from guest cart"}, status=200)
            else:
                return Response({"detail": "Item not found in cart"}, status=404)
        
        except Exception as e:
            return Response({"detail": f"Error removing item: {str(e)}"}, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class AddToCartView(APIView):
    permission_classes = []  # allow both guest + logged-in


    def post(self, request):
        try:
            product_id = request.data.get("product")
            quantity = int(request.data.get("quantity", 1))
            
            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                return Response({"detail": "Product not found"}, status=404)

            # CASE 1: USER LOGGED IN
            if request.user.is_authenticated:
                print(f"DEBUG: Adding product {product_id} for logged-in user {request.user.email}")
                cart = get_user_cart(request.user)
                print(f"DEBUG: User cart ID: {cart.id}")
                item, created = CartItem.objects.get_or_create(cart=cart, product=product)
                print(f"DEBUG: CartItem created={created}, ID={item.id}")

                if not created:
                    item.quantity += quantity
                else:
                    item.quantity = quantity
                item.save()
                print(f"DEBUG: CartItem saved with quantity={item.quantity}")
                return Response({"detail": "Added to logged-in cart"}, status=200)

            # CASE 2: GUEST USER (SESSION CART)
            session_cart = request.session.get("cart", {})

            if str(product_id) in session_cart:
                session_cart[str(product_id)] += quantity
            else:
                session_cart[str(product_id)] = quantity

            request.session["cart"] = session_cart
            request.session.modified = True

            return Response({"detail": "Added to guest cart"}, status=200)
        
        except Exception as e:
            return Response({"detail": f"Error: {str(e)}"}, status=500)


class MergeCartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        session_cart = request.session.get("cart", {})
        if not session_cart:
            return Response({"detail": "No guest cart to merge"}, status=200)

        cart = get_user_cart(request.user)

        for product_id, qty in session_cart.items():
            try:
                product = Product.objects.get(id=product_id)
                item, created = CartItem.objects.get_or_create(cart=cart, product=product)
                if not created:
                    item.quantity += qty
                else:
                    item.quantity = qty
                item.save()
            except Product.DoesNotExist:
                continue
        
        # Clear session cart
        request.session["cart"] = {}
        request.session.modified = True
        
        return Response({"detail": "Cart merged successfully"}, status=200)


def cart_view(request):
    cart_items = []
    cart_total = 0

    if request.user.is_authenticated:
        cart = get_user_cart(request.user)
        items = CartItem.objects.filter(cart=cart)
        print(f"DEBUG: User {request.user.email} has {items.count()} items in cart")
        for item in items:
            print(f"DEBUG: CartItem ID={item.id}, Product={item.product.title}, Qty={item.quantity}")
            total_price = item.product.price * item.quantity
            cart_items.append({
                'id': item.id,
                'product': item.product,
                'quantity': item.quantity,
                'total_price': total_price
            })
            cart_total += total_price
    else:
        session_cart = request.session.get("cart", {})
        print(f"DEBUG: Guest cart has {len(session_cart)} items")
        for product_id, qty in session_cart.items():
            try:
                product = Product.objects.get(id=product_id)
                total_price = product.price * qty
                cart_items.append({
                    'id': product.id, # Using product ID as item ID for guest
                    'product': product,
                    'quantity': qty,
                    'total_price': total_price
                })
                cart_total += total_price
            except Product.DoesNotExist:
                continue

    return render(request, 'cart/cart.html', {
        'cart_items': cart_items,
        'cart_total': cart_total
    })
