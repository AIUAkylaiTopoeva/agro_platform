from rest_framework import generics, permissions, views, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Order
from .serializers import OrderCreateSerializer, OrderSerializer
from accounts.permissions import IsCustomer, IsFarmer
from accounts.models import FarmerProfile
from services.route_calculator import calculate_best_route


class RouteCalculateView(views.APIView):
    """
    POST /api/route/calculate/
    
    Считает выгодный путь ДО создания заказа.
    Flutter вызывает этот эндпоинт при выборе товара,
    чтобы сразу показать карточку "Рекомендация".

    Body:
    {
        "farmer_id": 3,
        "customer_lat": 42.87,
        "customer_lon": 74.59
    }
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        farmer_id = request.data.get("farmer_id")
        customer_lat = request.data.get("customer_lat")
        customer_lon = request.data.get("customer_lon")

        if not all([farmer_id, customer_lat, customer_lon]):
            return Response(
                {"error": "farmer_id, customer_lat, customer_lon are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        profile = get_object_or_404(FarmerProfile, user_id=farmer_id)

        if not profile.farm_lat or not profile.farm_lon:
            return Response(
                {"error": "Farmer has not set farm coordinates yet."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = calculate_best_route(
            farmer_lat=profile.farm_lat,
            farmer_lon=profile.farm_lon,
            customer_lat=float(customer_lat),
            customer_lon=float(customer_lon),
            base_fee=profile.base_fee,
            cost_per_km=profile.cost_per_km,
        )

        return Response(result)


class OrderCreateView(generics.CreateAPIView):
    """
    POST /api/orders/
    Создаёт заказ и автоматически сохраняет расчёт маршрута в БД.
    """
    serializer_class = OrderCreateSerializer
    permission_classes = [permissions.IsAuthenticated, IsCustomer]

    def perform_create(self, serializer):
        order = serializer.save()

        # Сохраняем расчёт маршрута в заказ
        profile = FarmerProfile.objects.filter(user=order.farmer).first()
        if profile and profile.farm_lat and profile.farm_lon:
            result = calculate_best_route(
                farmer_lat=profile.farm_lat,
                farmer_lon=profile.farm_lon,
                customer_lat=order.delivery_lat,
                customer_lon=order.delivery_lon,
                base_fee=profile.base_fee,
                cost_per_km=profile.cost_per_km,
            )
            order.recommended_type = result["recommended_type"]
            order.distance_km = result["delivery"]["distance_km"]
            order.delivery_cost = result["delivery"]["cost_som"]
            order.save(update_fields=["recommended_type", "distance_km", "delivery_cost"])


class OrderListView(generics.ListAPIView):
    """
    GET /api/orders/
    Покупатель видит свои заказы, фермер — полученные заказы.
    """
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == "farmer":
            return Order.objects.filter(farmer=user).select_related("customer", "farmer").prefetch_related("items__product").order_by("-created_at")
        return Order.objects.filter(customer=user).select_related("customer", "farmer").prefetch_related("items__product").order_by("-created_at")


class OrderDetailView(generics.RetrieveAPIView):
    """
    GET /api/orders/<id>/
    """
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == "farmer":
            return Order.objects.filter(farmer=user)
        return Order.objects.filter(customer=user)


class OrderStatusUpdateView(generics.UpdateAPIView):
    """
    PATCH /api/orders/<id>/status/
    Только фермер может менять статус заказа (planned / done).
    """
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated, IsFarmer]
    http_method_names = ["patch"]

    def get_queryset(self):
        return Order.objects.filter(farmer=self.request.user)

    def partial_update(self, request, *args, **kwargs):
        order = self.get_object()
        new_status = request.data.get("status")
        allowed = ["pending", "planned", "done"]
        if new_status not in allowed:
            return Response({"error": f"Status must be one of {allowed}"}, status=400)
        order.status = new_status
        order.save(update_fields=["status"])
        return Response(OrderSerializer(order).data)