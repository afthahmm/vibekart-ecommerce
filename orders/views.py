from django.shortcuts import render, redirect
from customers.models import Customer
from . models import Order, OrderedItem
from django.contrib import messages
from product.models import Product
from django.db import transaction
from django.views.decorators.http import require_http_methods
from decimal import Decimal, ROUND_HALF_UP

# Create your views here.
def show_cart(request):
    if not request.user.is_authenticated:
         return redirect('account') # user login allenkil login page-ilekku redirect cheyyunnu
    user = request.user
    # 1. First, user-inte customer profile edukuka
    customer = user.customer_profile # Ninakku 'customer' related_name undo ennu nokuka
     # 2. User-inte active cart (Order) edukuka
    cart_obj,created = Order.objects.get_or_create(
        owner=customer,
        order_status=Order.CART_STAGE
    )

    total_price = 0
    for item in cart_obj.added_items.all():
        total_price += item.subtotal  # oro item-inteyum subtotal kootunnu
    
    # 3. Aa cart-il ulla items ellam context vazhi template-ileku ayakkuka
    context = {
        'cart': cart_obj,
        'total_price': total_price
    }
    return render(request, 'cart.html', context)



@require_http_methods(["GET", "POST"])
def checkout_cart(request):

    if not request.user.is_authenticated:
        return redirect("account")

    customer = Customer.objects.filter(
        user=request.user
    ).first()

    if customer is None:
        messages.error(
            request,
            "Customer profile not found."
        )
        return redirect("cart")

    with transaction.atomic():

        cart = Order.objects.select_for_update().filter(
            owner=customer,
            order_status=Order.CART_STAGE
        ).first()

        if cart is None:
            messages.error(
                request,
                "Your shopping cart is empty."
            )
            return redirect("cart")

        items = list(
            cart.added_items.select_related("product").all()
        )

        if not items:
            messages.error(
                request,
                "Your shopping cart is empty."
            )
            return redirect("cart")

        total_price = Decimal("0.00")

        for item in items:

            if (
                item.product is None
                or item.quantity <= 0
                or item.product.delete_status != Product.LIVE
            ):
                messages.error(
                    request,
                    "An item in your cart is unavailable."
                )
                return redirect("cart")

            price = Decimal(str(item.product.price))

            if not price.is_finite() or price < 0:
                messages.error(
                    request,
                    "Invalid product price."
                )
                return redirect("cart")

            item.checkout_subtotal = (
                price * item.quantity
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

            total_price += item.checkout_subtotal

        if request.method == "POST":

            if request.POST.get("cart_id") != str(cart.id):
                messages.error(
                    request,
                    "Your cart has changed. Please review it."
                )
                return redirect("checkout")

            if request.POST.get("confirm_order") != "yes":
                messages.error(
                    request,
                    "Please confirm your delivery details."
                )
                return redirect("checkout")

            if (
                not customer.address.strip()
                or not customer.phone.strip()
            ):
                messages.error(
                    request,
                    "Delivery address and phone are required."
                )
                return redirect("checkout")

            cart.total_price = float(total_price)
            cart.order_status = Order.ORDER_CONFIRMED

            cart.save(
                update_fields=[
                    "total_price",
                    "order_status",
                    "updated_at"
                ]
            )

            messages.success(
                request,
                "Your order has been placed successfully."
            )

            return redirect("orders")

        context = {
            "cart": cart,
            "items": items,
            "customer": customer,
            "total_price": total_price,
        }

    return render(
        request,
        "checkout.html",
        context
    )

def show_orders(request):

    if not request.user.is_authenticated:
        return redirect("account")

    customer = Customer.objects.filter(
        user=request.user
    ).first()

    all_orders = Order.objects.filter(
        owner=customer
    ).exclude(
        order_status=Order.CART_STAGE
    ).prefetch_related(
        "added_items__product"
    ).order_by("-created_at") if customer else Order.objects.none()

    context = {
        "orders": all_orders
    }

    return render(
        request,
        "orders.html",
        context
    )


def add_to_cart(request):
    if not request.user.is_authenticated:
         return redirect('account') # user login allenkil login page-ilekku redirect cheyyunnu
    if request.method == "POST":
        user = request.user
        customer, _ = Customer.objects.get_or_create(user=user)

        product_id = request.POST.get("product_id")
        quantity = int(request.POST.get("quantity", 1))
        size = request.POST.get("size")

        product = Product.objects.get(id=product_id)

        # Get or create the active cart
        cart_obj, _ = Order.objects.get_or_create(
            owner=customer,
            order_status=Order.CART_STAGE,
        )

        # FIX: Use get_or_create and then update the quantity
        # We don't put quantity in the filter, we put it in 'defaults'
        item, created = OrderedItem.objects.get_or_create(
            owner=cart_obj,
            product=product,
            size=size,
            defaults={'quantity': quantity}
        )
       

        # If the item already existed in the cart, just increase the quantity
        if not created:
            item.quantity += quantity
            item.save()

        return redirect("cart")

def remove_from_cart(request, pk):
     if request.method == "GET": # templates-il <a href> eppozhum GET request aanu
        item = OrderedItem.objects.get(pk=pk)
        if item:
            item.delete()
     return redirect('cart')