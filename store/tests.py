from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import CartItem,Order,Product
class SmartCartTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user("ajay",password="test-pass-123")
        self.product=Product.objects.create(name="Headphones",slug="headphones",description="Wireless",price=Decimal("999.00"),stock=5,category="Audio")
    def test_product_list_and_api(self):
        self.assertContains(self.client.get(reverse("product_list")), "Headphones")
        data=self.client.get(reverse("api_products")).json()
        self.assertEqual(data["products"][0]["slug"],"headphones")
    def test_cart_requires_login(self):
        self.assertEqual(self.client.get(reverse("cart")).status_code,302)
    def test_add_to_cart_and_checkout(self):
        self.client.login(username="ajay",password="test-pass-123")
        self.client.post(reverse("add_to_cart",args=["headphones"]))
        self.assertEqual(CartItem.objects.get(user=self.user).quantity,1)
        self.client.post(reverse("checkout"))
        order=Order.objects.get(user=self.user)
        self.assertEqual(order.total,Decimal("999.00"))
        self.product.refresh_from_db(); self.assertEqual(self.product.stock,4)
        self.assertEqual(CartItem.objects.count(),0)
