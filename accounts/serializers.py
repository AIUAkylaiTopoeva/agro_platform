from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import FarmerProfile

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ("username", "password", "role")

    def create(self, validated_data):
        user = User(username=validated_data["username"], role=validated_data.get("role", "customer"))
        user.set_password(validated_data["password"])
        user.save()

        if user.role == "farmer":
            FarmerProfile.objects.create(user=user)

        return user

class MeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "role")