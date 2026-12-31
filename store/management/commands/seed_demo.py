from django.core.management.base import BaseCommand

from store.models import Product

DEMO = [
    (
        "Wireless Headphones",
        "wireless-headphones",
        "Over-ear Bluetooth headphones with active noise cancellation, plush "
        "memory-foam cushions and up to 40 hours of playback — made for focus, "
        "commutes and long coding sessions.",
        "2999.00",
        20,
        "Audio",
    ),
    (
        "Python Programming Book",
        "python-programming-book",
        "A beginner-friendly, project-first guide to Python: variables and loops "
        "through functions, OOP, Django and REST APIs, with exercises and "
        "solutions in every chapter.",
        "799.00",
        35,
        "Books",
    ),
    (
        "Smart Watch",
        "smart-watch",
        "Fitness tracking, heart-rate and sleep monitoring, call notifications "
        "and a bright always-on AMOLED display in a lightweight aluminium case.",
        "4999.00",
        15,
        "Wearables",
    ),
    (
        "Laptop Stand",
        "laptop-stand",
        "Adjustable aluminium laptop stand with six height settings. Raises your "
        "screen to eye level, keeps your laptop cool and folds flat for travel.",
        "1299.00",
        50,
        "Accessories",
    ),
    (
        "Mechanical Keyboard",
        "mechanical-keyboard",
        "Hot-swappable tactile switches, PBT keycaps and an aluminium frame. "
        "Connects over Bluetooth, 2.4 GHz or USB-C — a keyboard that makes "
        "typing feel like a hobby again.",
        "3499.00",
        18,
        "Computers",
    ),
    (
        "Wireless Mouse",
        "wireless-mouse",
        "Silent-click ergonomic mouse with multi-device pairing and up to 18 "
        "months of battery life. Comfortable for marathon workdays.",
        "1499.00",
        6,
        "Computers",
    ),
    (
        "Everyday Backpack",
        "everyday-backpack",
        "Water-repellent recycled-fabric backpack with a padded 15.6-inch laptop "
        "sleeve, anti-theft pocket and a luggage strap for easy travel days.",
        "1999.00",
        25,
        "Lifestyle",
    ),
    (
        "Desk Lamp",
        "desk-lamp",
        "Adjustable desk lamp with warm-to-cool light, an auto-dimming sensor "
        "and a flexible arm that folds away. Gentle on late-night eyes.",
        "1199.00",
        4,
        "Home",
    ),
]


class Command(BaseCommand):
    help = "Create demo products"

    def handle(self, *args, **options):
        for name, slug, desc, price, stock, cat in DEMO:
            Product.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "description": desc,
                    "price": price,
                    "stock": stock,
                    "category": cat,
                },
            )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(DEMO)} products"))
