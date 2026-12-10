from django.contrib import admin
from django.db.models import Count

from .models import Category, Dish, Order, OrderItem, Tag

# Register your models here.



admin.site.register(Tag)


class DishInline(admin.TabularInline):
    model =Dish
    fields =["name","price","is_available"]
    extra =0
    


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display =["name","position"]
    ordering = ["position","name"]
    inlines =[DishInline]

@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display =["name", "category", "price", "veg", "is_available" , "times_ordered"]
    ordering = ["category__position", "name"]
    list_filter = ["category", "veg", "is_available" ,"tags"]
    search_fields = ["name",  "tags__name"]
    list_editable= ["price",  "is_available"]
    filter_horizontal =["tags"]
    fieldsets=[
        ("The dish" ,{"fields" : ["name","category","price","photo"]}),
        ("On the Menu" ,{"fields" : ["veg","is_available","tags"]}),
        ("About",{"fields":["about"] , "classes":["collapse"]})
    ]
    actions =["sold_out","back_on"]
    
    def get_queryset(self,request):
        # One-dish orders point at the dish; cart orders reach it through
        # their items. Two joins at once repeat rows, hence distinct=True.
        return super().get_queryset(request).select_related("category").annotate(
            order_count=Count("order", distinct=True) + Count("orderitem", distinct=True))
    
    @admin.display(description="Orders", ordering="order_count")
    def times_ordered(self,obj):
        return obj.order_count
    
    
    @admin.action(description="Sold out for the today")
    def sold_out(self , request, queryset):
        count =queryset.update(is_available=False)
        self.message_user(request, f"{count} dish(es) marked as sold out.")

    @admin.action(description="Back on the menu")
    def back_on(self , request, queryset):
        count =queryset.update(is_available=True)
        self.message_user(request, f"{count} dish(es) marked as back on the menu.")
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    fields = ["dish", "quantity", "price"]
    autocomplete_fields = ["dish"]
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display =["customer_name","dishes","quantity","parcel", "total" , "created_at"]
    inlines = [OrderItemInline]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("items__dish")

    @admin.display(description="Dish")
    def dishes(self, obj):
        if obj.dish_id:
            return obj.dish.name
        return ", ".join(str(item) for item in obj.items.all())
    list_filter=["parcel","dish__category","created_at"]
    search_fields =["customer_name","dish__name"]
    date_hierarchy = "created_at"
    list_select_related = ["dish"]
    autocomplete_fields = ["dish"]
    readonly_fields = ["created_at"]
    
    
admin.site.site_header = "Namma Cafe Office"
admin.site.site_title = "Namma Cafe Office"
admin.site.index_title = "What do you want to change?"