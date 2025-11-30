from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_in
from cart.models import Cart, CartItem
from wishlist.models import Wishlist
from products.models import Product

@receiver(user_logged_in)
def merge_cart(sender, user, request, **kwargs):
    session_cart = request.session.get("cart", {})
    if not session_cart:
        return

    cart, created = Cart.objects.get_or_create(user=user)

    for product_id, qty in session_cart.items():
        product = Product.objects.get(id=product_id)
        item, created = CartItem.objects.get_or_create(cart=cart, product=product)

        if not created:
            item.quantity += qty
        else:
            item.quantity = qty

        item.save()

    request.session["cart"] = {}
    request.session.modified = True


@receiver(user_logged_in)
def merge_wishlist(sender, user, request, **kwargs):
    session_wishlist = request.session.get("wishlist", [])

    if not session_wishlist:
        return

    for product_id in session_wishlist:
        product = Product.objects.get(id=product_id)
        Wishlist.objects.get_or_create(user=user, product=product)

    
    request.session["wishlist"] = []
    request.session.modified = True