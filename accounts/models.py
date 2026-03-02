from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ("farmer", "Farmer"),
        ("customer", "Customer"),
        ("admin", "Admin"),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="customer")

class FarmerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="farmer_profile")
    farm_lat = models.FloatField(null=True, blank=True)
    farm_lon = models.FloatField(null=True, blank=True)
    pickup_radius_km = models.FloatField(default=5.0)
    vehicle_capacity_kg = models.FloatField(default=100.0)
    cost_per_km = models.FloatField(default=15.0)
    base_fee = models.FloatField(default=100.0)

    def __str__(self):
        return f"FarmerProfile({self.user.username})"