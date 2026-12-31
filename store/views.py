from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import CartItem, Order, OrderItem, Product

FREE_SHIPPING_THRESHOLD = Decimal("999")


def _cart_summary(items):
    """Display-only totals for the cart/checkout summary cards.

    The amount actually charged at checkout is still just the subtotal
    (mock payment, free demo delivery) — see checkout() below.
    """
    total = sum((i.subtotal for i in items), Decimal("0"))
    savings = sum((i.savings for i in items), Decimal("0"))
    remaining = max(FREE_SHIPPING_THRESHOLD - total, Decimal("0"))
    progress = min(int(total / FREE_SHIPPING_THRESHOLD * 100), 100) if total else 0
    return {
        "total": total,
        "savings": savings,
        "free_shipping_threshold": FREE_SHIPPING_THRESHOLD,
        "free_shipping_remaining": remaining,
        "free_shipping_progress": progress,
    }


def product_list(request):
    q = request.GET.get("q", "").strip()
    products = Product.objects.all().order_by("name")
    if q:
        products = products.filter(
            Q(name__icontains=q) | Q(description__icontains=q) | Q(category__icontains=q)
        )
    categories = (
        Product.objects.values("category")
        .annotate(count=Count("id"))
        .order_by("category")
    )
    return render(
        request,
        "store/product_list.html",
        {
            "products": products,
            "q": q,
            "categories": categories,
            "total_products": Product.objects.count(),
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related = list(
        Product.objects.filter(category=product.category)
        .exclude(pk=product.pk)
        .order_by("name")[:4]
    )
    if len(related) < 4:  # top up with other products so the row looks full
        related += list(
            Product.objects.exclude(pk=product.pk)
            .exclude(pk__in=[p.pk for p in related])
            .order_by("name")[: 4 - len(related)]
        )
    return render(
        request,
        "store/product_detail.html",
        {"product": product, "related": related},
    )


def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        messages.success(request, "Welcome to SmartCart — your account is ready.")
        return redirect("product_list")
    return render(request, "registration/register.html", {"form": form})


@login_required
@require_POST
def add_to_cart(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if product.stock < 1:
        messages.error(request, "Out of stock.")
        return redirect("product_detail", slug=slug)
    item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    if not created:
        if item.quantity >= product.stock:
            messages.error(request, "No more stock available.")
            return redirect("cart")
        item.quantity += 1
        item.save(update_fields=["quantity"])
    messages.success(request, f"Added {product.name} to cart.")
    return redirect("cart")


@login_required
def cart(request):
    items = list(request.user.cart_items.select_related("product").all())
    return render(request, "store/cart.html", {"items": items, **_cart_summary(items)})


@login_required
@require_POST
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    name = item.product.name
    item.delete()
    messages.success(request, f"Removed {name} from your cart.")
    return redirect("cart")


@login_required
@transaction.atomic
def checkout(request):
    items = list(request.user.cart_items.select_related("product").all())
    if not items:
        messages.error(request, "Your cart is empty.")
        return redirect("cart")
    if request.method == "POST":
        # Mock payment: in production call a payment gateway here and verify its webhook.
        total = sum((i.subtotal for i in items), Decimal("0"))
        for i in items:
            if i.quantity > i.product.stock:
                messages.error(request, f"Not enough stock for {i.product.name}.")
                return redirect("cart")
        order = Order.objects.create(user=request.user, status="paid", total=total)
        for i in items:
            OrderItem.objects.create(
                order=order,
                product=i.product,
                quantity=i.quantity,
                unit_price=i.product.price,
            )
            i.product.stock -= i.quantity
            i.product.save(update_fields=["stock"])
        request.user.cart_items.all().delete()
        messages.success(request, f"Order #{order.pk} placed (mock payment).")
        return redirect("orders")
    return render(
        request, "store/checkout.html", {"items": items, **_cart_summary(items)}
    )


@login_required
def orders(request):
    return render(
        request,
        "store/orders.html",
        {
            "orders": request.user.orders.prefetch_related("items__product").order_by(
                "-created_at"
            )
        },
    )


def api_products(request):
    data = [
        {
            "id": p.id,
            "name": p.name,
            "slug": p.slug,
            "price": str(p.price),
            "stock": p.stock,
            "category": p.category,
        }
        for p in Product.objects.all().order_by("name")
    ]
    return JsonResponse({"products": data})


def api_product_detail(request, slug):
    p = get_object_or_404(Product, slug=slug)
    return JsonResponse(
        {
            "id": p.id,
            "name": p.name,
            "slug": p.slug,
            "description": p.description,
            "price": str(p.price),
            "stock": p.stock,
            "category": p.category,
        }
    )
