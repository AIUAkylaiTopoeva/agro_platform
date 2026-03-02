from rest_framework import viewsets, permissions
from .models import Product
from .serializers import ProductSerializer
from accounts.permissions import IsFarmer

class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == "farmer":
            return Product.objects.filter(farmer=user).order_by("-created_at")
        return Product.objects.all().order_by("-created_at")

    def get_permissions(self):
        # Создавать/редактировать продукт может только farmer
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated(), IsFarmer()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(farmer=self.request.user)