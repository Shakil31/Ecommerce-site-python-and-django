from rest_framework import generics, permissions
from rest_framework.response import Response
from .models import Wishlist
from .serializers import WishlistSerializer
from products.models import Product
from rest_framework.views import APIView



class WishlistView(generics.ListAPIView):
    serializer_class = WishlistSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user)

class AddToWishlistView(APIView):
    permission_classes = []  # allow guest + logged in

    def post(self, request):
        product_id = request.data.get("product")
        product = Product.objects.get(id=product_id)

       
        if request.user.is_authenticated:
            wishlist, created = Wishlist.objects.get_or_create(
                user=request.user,
                product=product
            )
            if not created:
                return Response({"detail": "Already in wishlist"}, status=200)
            return Response({"detail": "Added to wishlist"}, status=201)


        session_wishlist = request.session.get("wishlist", [])

        if product_id not in session_wishlist:
            session_wishlist.append(product_id)

        request.session["wishlist"] = session_wishlist
        request.session.modified = True

        return Response({"detail": "Added to guest wishlist"}, status=200)


class RemoveFromWishlistView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk):
        try:
            item = Wishlist.objects.get(id=pk, user=request.user)
            item.delete()
            return Response({"detail": "Removed from wishlist"}, status=200)
        except Wishlist.DoesNotExist:
            return Response({"detail": "Not found"}, status=404)

class WishlistView(APIView):

    def get(self, request):

        if request.user.is_authenticated:
            wishlist_items = Wishlist.objects.filter(user=request.user)
            return Response(WishlistSerializer(wishlist_items, many=True).data)

        # CASE 2: GUEST USER → session wishlist
        session_wishlist = request.session.get("wishlist", [])
        products = Product.objects.filter(id__in=session_wishlist)

        response = []
        for p in products:
            response.append({
                "product": p.id,
                "title": p.title,
                "price": p.price
            })

        return Response({"guest_wishlist": response})

class MergeWishlistView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        session_wishlist = request.session.get("wishlist", [])
        if not session_wishlist:
            return Response({"detail": "No guest wishlist to merge"}, status=200)

        for product_id in session_wishlist:
            try:
                product = Product.objects.get(id=product_id)
                Wishlist.objects.get_or_create(user=request.user, product=product)
            except Product.DoesNotExist:
                continue
        
        # Clear session wishlist
        request.session["wishlist"] = []
        request.session.modified = True
        
        return Response({"detail": "Wishlist merged successfully"}, status=200)
