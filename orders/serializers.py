from rest_framework import serializers
from .models import Order, OrderItem
from catalog.models import Product


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_price = serializers.DecimalField(source="product.price", max_digits=10, decimal_places=2, read_only=True)
    item_weight = serializers.FloatField(read_only=True)

    class Meta:
        model = OrderItem
        fields = ("id", "product", "product_name", "product_price", "qty", "item_weight")


class OrderCreateSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "farmer",
            "delivery_lat",
            "delivery_lon",
            "items",
        )

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Order must have at least one item.")
        return items

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        customer = self.context["request"].user

        # Считаем суммарный вес
        total_weight = sum(
            item["qty"] * float(item["product"].weight_kg)
            for item in items_data
        )

        order = Order.objects.create(
            customer=customer,
            total_weight_kg=total_weight,
            **validated_data,
        )

        for item in items_data:
            OrderItem.objects.create(order=order, **item)

        return order


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    customer_username = serializers.CharField(source="customer.username", read_only=True)
    farmer_username = serializers.CharField(source="farmer.username", read_only=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "customer",
            "customer_username",
            "farmer",
            "farmer_username",
            "delivery_lat",
            "delivery_lon",
            "recommended_type",
            "distance_km",
            "delivery_cost",
            "total_weight_kg",
            "status",
            "created_at",
            "items",
        )
        read_only_fields = fields