from django.db.models import Sum


def cart_count(request):
    """Total number of items in the signed-in user's cart (for the header badge)."""
    if not getattr(request, "user", None) or not request.user.is_authenticated:
        return {"cart_count": 0}
    total = request.user.cart_items.aggregate(total=Sum("quantity"))["total"]
    return {"cart_count": total or 0}
