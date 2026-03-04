from django.contrib import admin
from .models import User, FarmerProfile
# Register your models here.
admin.site.register(User)
admin.site.register(FarmerProfile)