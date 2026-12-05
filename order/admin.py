from django.contrib import admin

from .models import Dish, Order

# Register your models here.


admin.site.register(Dish)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display=["customer_name", "dish", "quantity", "parcel" , "total" , "created_at"]