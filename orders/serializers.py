from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductSerializer
from products.models import Product
from django.db import transaction

class OrderItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(write_only=True)
    product = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product_id", "product", "price", "quantity"]
        read_only_fields = ["id", "price", "product"]

    def get_product(self, obj):
        return {"id": obj.product.id, "name": obj.product.name, "sku": obj.product.sku}

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    customer = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Order
        fields = ["id", "tenant", "customer", "total", "status", "items", "created_at", "updated_at"]
        read_only_fields = ["id", "tenant", "customer", "total", "status", "created_at", "updated_at"]

    def validate(self, data):
        # Basic validation: ensure items present
        items = data.get("items", [])
        if not items:
            raise serializers.ValidationError("Order must contain at least one item.")
        return data

    @transaction.atomic
    def create(self, validated_data):
        request = self.context.get("request")
        tenant = request.user.tenant
        customer = request.user

        items_data = validated_data.pop("items")

        # create order
        order = Order.objects.create(tenant=tenant, customer=customer, total=0, status="pending")
        total = 0

        for item in items_data:
            product_id = item.get("product_id")
            quantity = int(item.get("quantity", 1))
            # make sure product exists and belongs to tenant and is active
            try:
                product = Product.objects.select_for_update().get(id=product_id, tenant=tenant, is_active=True)
            except Product.DoesNotExist:
                raise serializers.ValidationError({"items": f"Product id {product_id} not found for this tenant or is inactive."})

            if product.stock < quantity:
                raise serializers.ValidationError({"items": f"Not enough stock for product {product.name} (available {product.stock})"})

            price = product.price
            OrderItem.objects.create(order=order, product=product, price=price, quantity=quantity)
            total += price * quantity

            # decrement stock
            product.stock = product.stock - quantity
            product.save(update_fields=["stock"])

        order.total = total
        order.save(update_fields=["total"])
        return order
