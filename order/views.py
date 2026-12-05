from django.db.models import Q ,F ,Sum
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape 

from .forms import OrderForm
from .models import Dish, Order

DISHES = {
    1: {"name": "Masala Dosa", "price": 55 ,"veg": True ,
        "tags":["crispy", "bestseller"],
        "about":"A thin, crispy pancake made from fermented rice and lentil batter, filled with a spicy potato mixture."},
    
    2: {"name": "Filter Coffee", "price": 30, "veg": True,
        "tags":["hot", "energizing"],
        "about":"A strong, aromatic coffee made by brewing finely ground coffee beans with hot water, served with milk and sugar."},
    
    3: {"name": "Idli Vada", "price": 60, "veg": True,
        "tags":["soft", "traditional"],
        "about":"A soft, fluffy rice cake made from fermented rice and lentil batter, served with sambar and chutney."},
    
    4: {"name": "Pongal", "price": 70, "veg": True,
        "tags":["warm", "comforting"],
        "about":"A warm, comforting dish made from rice and moong dal, cooked with spices and served with ghee."},
    
    5: {"name": "Chicken Biryani", "price": 160, "veg": False,
        "tags":["spicy", "flavorful"],
        "about":"A flavorful rice dish made with basmati rice, marinated chicken, and a blend of aromatic spices, cooked together to perfection."}, 
}

HOURS ={
    "Monday to Friday": "9:00 AM to 10:00 PM",
    "Saturday and Sunday": "7:00 AM to 11:00 PM",
    
}

def home(request):
    menu_like= reverse("menu")
    return HttpResponse(f"Welcome to Namma Cafe!<a href='{menu_like}'>View Menu</a>")


def dish(request, dish_id):
    dish = get_object_or_404(Dish, id=dish_id)
    return render(request ,"order/dish.html", {"dish": dish})



def hello(request):
    name = request.GET.get("name", "guest")
    return HttpResponse(f"Hello, {escape(name)}! You sent a {request.method} request to {request.path}")


def menu_page(request):
    dishes = Dish.objects.filter(is_available=True)
    q = request.GET.get("q" ,"").strip()
    if q:
        dishes = dishes.filter(Q(name__icontains=q) | Q(tags__icontains=q) | Q(about__icontains=q))
    if request.GET.get("veg"):
        dishes = dishes.filter(veg=True)
    max_price = request.GET.get("max", "").strip()
    if max_price.isdigit():
        dishes = dishes.filter(price__lte=max_price)
    sort = request.GET.get("sort" ,"price")
    if sort not in ("price" ,"-price" ,"name"):
        sort ="price"
    
    dishes = dishes.order_by(sort)
    return render(request ,"order/menu.html",{"dishes" : dishes,"q" : q ,"veg":request.GET.get("veg") , "max_price" : max_price})


def hello_name(request ,name ):
    # return HttpResponse(f"Hello {name} ! welcome to Namma Cafe!")
    return render(request, "order/name.html", {"name": name})

def about(request):
    return render(request ,"order/about.html" , {"hours": HOURS})

def services(request):
    services_list = ["Dine-in", "Takeaway", "Home Delivery", "Catering"]
    return render(request, "order/services.html", {"services": services_list})

def bill(request,dish_id, qty ):
    dish = get_object_or_404(Dish, id=dish_id)
    total = qty* dish.price
    return render(request ,"order/bill.html", {"dish": dish, "qty": qty, "total": total})

def shout(request ,word):
    return HttpResponse(f"<h1>Shout</h1><p>{escape(word)}</p>")

def order_page(request):
    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save()
            return redirect("receipt", order_id=order.id)
    
    else:
        form = OrderForm()
    
    return render(request, "order/place_order.html", {"form": form})
        
def receipt(request , order_id):
    order= get_object_or_404(Order, id=order_id)
    return render(request, "order/receipt.html", {"order": order})


def order_list(request):
    today= timezone.localdate()
    orders = (Order.objects.filter(created_at__date=today)
             .select_related("dish").order_by("-created_at"))
    totals = orders.aggregate(plates=Sum("quantity"), money=Sum(F("quantity") * F("dish__price")))
    
    return render(request,"order/order_list.html" ,{"orders" :orders , "totals": totals})