import hashlib
from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    category = models.CharField(max_length=80, default="General")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def low_stock(self):
        """True when stock is running low (but not sold out)."""
        return 0 < self.stock <= 8

    @property
    def image_path(self):
        """Local SVG illustration for this product, keyed by slug.

        Templates render ``{% static product.image_path %}`` with an
        ``onerror`` fallback to ``img/products/generic.svg``, so products
        without dedicated artwork still display nicely.
        """
        return f"img/products/{self.slug}.svg"

    @property
    def mrp(self):
        """Demo 'list price' shown struck through next to the selling price."""
        raw = (self.price * Decimal("1.45")).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        return int(raw) // 10 * 10 + 9  # friendly ...9 ending, e.g. 4349

    @property
    def discount_percent(self):
        if not self.mrp:
            return 0
        return round((1 - float(self.price) / self.mrp) * 100)

    @property
    def savings(self):
        """Demo saving vs. list price (MRP - selling price)."""
        return Decimal(self.mrp) - self.price

    @property
    def rating(self):
        """Deterministic demo rating (3.9-4.9) derived from the slug.

        There is no reviews table yet; the UI labels these as demo ratings.
        """
        digest = int(hashlib.md5(self.slug.encode()).hexdigest()[:4], 16)
        return round(3.9 + (digest % 11) / 10, 1)

    @property
    def rating_count(self):
        digest = int(hashlib.md5(self.slug.encode()).hexdigest()[4:8], 16)
        return 40 + digest % 900

    @property
    def rating_percent(self):
        """Star-bar fill width as a percentage."""
        return round(self.rating / 5 * 100)

    @property
    def features(self):
        """Short selling points shown on the product page (demo copy)."""
        known = {
            "wireless-headphones": [
                "Bluetooth 5.3 with multipoint pairing",
                "Active noise cancellation for focus and travel",
                "Up to 40 hours of playback on one charge",
                "USB-C fast charging — 10 minutes for 5 hours",
            ],
            "python-programming-book": [
                "Beginner-friendly, project-first approach",
                "Covers Python basics through Django and APIs",
                "Practice exercises with solutions in every chapter",
                "Printed on recycled paper with lay-flat binding",
            ],
            "smart-watch": [
                "Heart-rate, sleep and step tracking",
                "Bright AMOLED display, always-on mode",
                "Call and message notifications on your wrist",
                "5ATM water resistance for workouts and rain",
            ],
            "laptop-stand": [
                "Six adjustable height and angle settings",
                "Sturdy aluminium build, folds flat for travel",
                "Open design keeps your laptop cool",
                "Fits laptops from 11 to 17 inches",
            ],
            "mechanical-keyboard": [
                "Hot-swappable tactile switches",
                "PBT keycaps that resist shine",
                "Bluetooth, 2.4 GHz and USB-C connectivity",
                "Aluminium frame with a satisfying typing feel",
            ],
            "wireless-mouse": [
                "Silent clicks for shared spaces",
                "Ergonomic shape for all-day comfort",
                "Up to 18 months of battery life",
                "Connects to three devices, switch in one tap",
            ],
            "everyday-backpack": [
                "Padded 15.6-inch laptop sleeve",
                "Water-repellent recycled fabric",
                "Anti-theft pocket against your back",
                "Luggage strap for easy travel days",
            ],
            "desk-lamp": [
                "Warm-to-cool adjustable light temperature",
                "Auto-dimming sensor matches your room",
                "Flexible arm, folds away when not needed",
                "USB-C powered with a touch dimmer",
            ],
        }
        return known.get(
            self.slug,
            [
                "Quality-checked before dispatch",
                "Covered by SmartCart's easy returns (demo store)",
                "Ships in recyclable packaging",
            ],
        )


class CartItem(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart_items"
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("user", "product")

    @property
    def subtotal(self):
        return self.product.price * self.quantity

    @property
    def mrp_subtotal(self):
        return self.product.mrp * self.quantity

    @property
    def savings(self):
        return self.mrp_subtotal - self.subtotal


class Order(models.Model):
    STATUS = [
        ("placed", "Placed"),
        ("paid", "Paid (mock)"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders"
    )
    status = models.CharField(max_length=20, choices=STATUS, default="placed")
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.pk} ({self.status})"

    @property
    def item_count(self):
        return sum(item.quantity for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def subtotal(self):
        return self.unit_price * self.quantity
