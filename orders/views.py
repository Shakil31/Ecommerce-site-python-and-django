from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from .models import Order, Coupon
from .serializers import OrderSerializer, OrderStatusUpdateSerializer


class OrderCreateView(generics.CreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        coupon_code = self.request.data.get('coupon_code')
        coupon = None
        if coupon_code:
            try:
                coupon = Coupon.objects.get(code=coupon_code, active=True)
                if coupon.valid_from <= timezone.now() <= coupon.valid_to and coupon.used_count < coupon.usage_limit:
                    coupon.used_count += 1
                    coupon.save()
                else:
                    coupon = None # Invalid coupon
            except Coupon.DoesNotExist:
                pass
        
        order = serializer.save(coupon=coupon)

        # Send Order Confirmation Email
        subject = f"Order Confirmation - Order #{order.id}"
        message = f"Hi {order.user.email},\n\nThank you for your order! Your order ID is #{order.id}.\nTotal Amount: ${order.total_amount}\n\nWe will notify you when your order is shipped."
        recipient_list = [order.user.email]
        try:
            send_mail(subject, message, settings.EMAIL_HOST_USER, recipient_list, fail_silently=True)
        except Exception as e:
            print(f"Error sending email: {e}")


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

class UpdateOrderStatusView(generics.UpdateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderStatusUpdateSerializer
    permission_classes = [permissions.IsAdminUser]

    def perform_update(self, serializer):
        order = serializer.save()
        
        # Send Status Update Email
        subject = f"Order Update - Order #{order.id}"
        message = f"Hi {order.user.email},\n\nYour order status has been updated to: {order.status}."
        recipient_list = [order.user.email]
        try:
            send_mail(subject, message, settings.EMAIL_HOST_USER, recipient_list, fail_silently=True)
        except Exception as e:
            print(f"Error sending email: {e}")


class ValidateCouponView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        code = request.data.get('code')
        try:
            coupon = Coupon.objects.get(code=code, active=True)
            now = timezone.now()
            if coupon.valid_from <= now <= coupon.valid_to and coupon.used_count < coupon.usage_limit:
                return Response({
                    "valid": True,
                    "discount_amount": coupon.discount_amount,
                    "discount_percentage": coupon.discount_percentage
                })
            else:
                return Response({"valid": False, "detail": "Coupon expired or limit reached"}, status=status.HTTP_400_BAD_REQUEST)
        except Coupon.DoesNotExist:
            return Response({"valid": False, "detail": "Invalid coupon code"}, status=status.HTTP_404_NOT_FOUND)


def order_list_view(request):
    if request.user.is_authenticated:
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
    else:
        orders = []
    return render(request, 'orders/order_list.html', {'orders': orders})

def checkout_view(request):
    return render(request, 'orders/checkout.html')

def order_detail_view(request, pk):
    try:
        if request.user.is_staff:
            order = Order.objects.get(id=pk)
        else:
            order = Order.objects.get(id=pk, user=request.user)
    except Order.DoesNotExist:
        return render(request, '404.html')
    return render(request, 'orders/order_detail.html', {'order': order})

def cancel_order_view(request, pk):
    if request.user.is_staff:
        order = get_object_or_404(Order, id=pk)
    else:
        order = get_object_or_404(Order, id=pk, user=request.user)
    
    if request.method == 'POST':
        if order.status == 'PENDING':
            order.status = 'CANCELLED'
            order.save()
            messages.success(request, 'Order has been cancelled successfully.')
        else:
            messages.error(request, 'Cannot cancel order that is not pending.')
    
    return redirect('order_detail', pk=pk)