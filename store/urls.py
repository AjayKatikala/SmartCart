from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
urlpatterns=[
 path("",views.product_list,name="product_list"),
 path("products/<slug:slug>/",views.product_detail,name="product_detail"),
 path("register/",views.register,name="register"),
 path("login/",auth_views.LoginView.as_view(),name="login"),
 path("logout/",auth_views.LogoutView.as_view(),name="logout"),
 path("cart/",views.cart,name="cart"),
 path("cart/add/<slug:slug>/",views.add_to_cart,name="add_to_cart"),
 path("cart/remove/<int:item_id>/",views.remove_from_cart,name="remove_from_cart"),
 path("checkout/",views.checkout,name="checkout"),
 path("orders/",views.orders,name="orders"),
 path("api/products/",views.api_products,name="api_products"),
 path("api/products/<slug:slug>/",views.api_product_detail,name="api_product_detail"),
]
