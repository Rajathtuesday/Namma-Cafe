from django import forms

from .models import Dish, Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["customer_name", "dish", "quantity", "parcel"]
        labels = {"customer_name": "Your Name", "dish": "Select Dish",
                  "quantity": "Quantity", "parcel": "Parcel Order"}
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["dish"].queryset = Dish.objects.filter(is_available=True)