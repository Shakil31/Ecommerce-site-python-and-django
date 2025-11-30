from rest_framework import serializers
from .models import Order, OrderItem
from products.models import Product


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["product", "quantity", "price"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    status = serializers.CharField(read_only=True) 

    class Meta:
        model = Order
        fields = ["id", "user", "total_amount", "status", "items", "shipping_address", "payment_method", "coupon", "created_at"]
        read_only_fields = ["user", "created_at", "status"]


    def create(self, validated_data):
        items_data = validated_data.pop("items")
        user = self.context["request"].user

        # Validate stock before creating order
        for item in items_data:
            product = item["product"]
            quantity = item["quantity"]
            if product.stock < quantity:
                raise serializers.ValidationError(f"Insufficient stock for {product.title}. Available: {product.stock}")

        # Calculate total amount
        total_amount = 0
        for item in items_data:
            total_amount += item["product"].price * item["quantity"]
        
        # Apply coupon discount
        coupon = validated_data.get('coupon')
        if coupon:
            if coupon.discount_percentage:
                discount = (total_amount * coupon.discount_percentage) / 100
                total_amount -= discount
            elif coupon.discount_amount:
                total_amount -= coupon.discount_amount
        
        # Ensure total is not negative
        total_amount = max(total_amount, 0)

        order = Order.objects.create(user=user, total_amount=total_amount, **validated_data)

        for item in items_data:
            product = item["product"]
            quantity = item["quantity"]
            price = product.price

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=price
            )
            
            # Reduce stock
            product.stock -= quantity
            product.save()

        return order


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ["status"]
