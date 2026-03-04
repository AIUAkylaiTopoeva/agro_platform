from django.db import models
from django.conf import settings
from catalog.models import Product

class Order(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("planned", "Planned"),
        ("done", "Done"),
    )
    DELIVERY_TYPE_CHOICES = (
        ("delivery", "Delivery"),
        ("pickup", "Pickup"),
    )

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    farmer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_orders")

    delivery_lat = models.FloatField()
    delivery_lon = models.FloatField()

    recommended_type = models.CharField(max_length=20, choices=DELIVERY_TYPE_CHOICES, null=True, blank=True)
    distance_km = models.FloatField(null=True, blank=True)
    delivery_cost = models.FloatField(null=True, blank=True)

    total_weight_kg = models.FloatField(default=0.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    qty = models.IntegerField(default=1)

    def item_weight(self):
        return self.qty * float(self.product.weight_kg)