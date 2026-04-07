from django.urls import path
from .views import (
    OrderCreateView,
    OrderListView,
    OrderDetailView,
    OrderStatusUpdateView,
    RouteCalculateView,
)

urlpatterns = [
    # Расчёт маршрута (вызывается ДО создания заказа из Flutter)
    path("route/calculate/", RouteCalculateView.as_view(), name="route-calculate"),

    # Заказы
    path("orders/", OrderListView.as_view(), name="order-list"),
    path("orders/create/", OrderCreateView.as_view(), name="order-create"),
    path("orders/<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path("orders/<int:pk>/status/", OrderStatusUpdateView.as_view(), name="order-status"),
]