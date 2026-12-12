from django.urls import path
from . import views
app_name = "restaurant"
urlpatterns = [
    path("", views.home, name="home"),
    path("menu/", views.menu, name="menu"),
    path("cart/", views.cart, name="cart"),
    path("order/", views.checkout, name="checkout"),
    path("order/complete/<str:order_number>/", views.order_complete, name="order_complete"),
    path("feedback/", views.feedback, name="feedback"),
    path("join/", views.join, name="join"),
    path("unsubscribe/", views.unsubscribe, name="unsubscribe"),
    path("loyalty/", views.loyalty, name="loyalty"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("qr-menu/", views.qr_menu, name="qr_menu"),
]
