from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import F, Q, Sum
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape
from django.views.decorators.http import require_POST

from .forms import OrderForm
from .models import Category, Dish, Order, Tag

HOURS ={
    "Monday to Friday": "9:00 AM to 10:00 PM",
    "Saturday and Sunday": "7:00 AM to 11:00 PM",
    
}


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("menu")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})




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
    dishes = Dish.objects.filter(is_available=True).select_related("category").prefetch_related("tags")
    q = request.GET.get("q" ,"").strip()
    if q:
        dishes = dishes.filter(Q(name__icontains=q) | Q(tags__name__icontains=q)).distinct()
    if request.GET.get("veg"):
        dishes = dishes.filter(veg=True)
    max_price = request.GET.get("max", "").strip()
    if max_price.isdigit():
        dishes = dishes.filter(price__lte=max_price)
    sort = request.GET.get("sort" ,"price")
    if sort not in ("price" ,"-price" ,"name"):
        sort ="price"
    
    dishes = dishes.order_by("category__position", sort)
    return render(request ,"order/menu.html",{"dishes" : dishes,"q" : q ,"veg":request.GET.get("veg") , "max_price" : max_price})


def tag_dishes(request, name):
    tag= get_object_or_404(Tag, name=name)
    dishes = tag.dishes.filter(is_available=True).select_related("category")
    return render(request ,"order/tag.html", {"tag": tag, "dishes": dishes})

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
            messages.success(request,f" Order {order.id} placed { order.quantity} X {order.dish.name}.")
            return redirect("receipt", order_id=order.id)
    
    else:
        form = OrderForm()
    
    return render(request, "order/place_order.html", {"form": form})
        
def receipt(request , order_id):
    order= get_object_or_404(Order, id=order_id)
    return render(request, "order/receipt.html", {"order": order})

@login_required 
def order_list(request):
    today= timezone.localdate()
    orders = (Order.objects.filter(created_at__date=today)
             .select_related("dish").order_by("-created_at"))
    totals = orders.aggregate(plates=Sum("quantity"), money=Sum(F("quantity") * F("dish__price")))
    
    return render(request,"order/order_list.html" ,{"orders" :orders , "totals": totals})



@require_POST
def add_to_cart(request,dish_id):
    dish= get_object_or_404(Dish, id=dish_id , is_available=True)
    cart = request.session.setdefault("cart",{})
    cart[str(dish.id)] = cart.get(str(dish.id),0)+1
    request.session["cart"] =cart
    messages.success(request,f"Added {dish.name} to your cart ")
    return redirect("menu")

def cart_page(request):
    cart = request.session.get("cart",{})
    dishes = Dish.objects.filter(id__in=cart.keys())
    lines = [{"dish":d ,"quantity":cart[str(d.id)],"total": d.price * cart[str(d.id)]} for d in dishes]
    grand = sum(line["total"] for line in lines );return render(request,"order/cart.html" ,{"lines" : lines,"grand":grand})
