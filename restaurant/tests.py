from datetime import timedelta
from decimal import Decimal
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from .models import Category, MenuItem, PickupOrder
from .views import food_image_for


class MenuPageTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Biryani", slug="biryani")

    def test_menu_page_loads(self):
        response = self.client.get(reverse("restaurant:menu"))
        self.assertEqual(response.status_code, 200)

    def test_menu_item_can_be_created(self):
        item = MenuItem.objects.create(name="Chicken Biryani", category=self.category, price="180.00")
        self.assertEqual(str(item), "Chicken Biryani")

    def test_seeded_dish_has_dish_specific_photo(self):
        item = MenuItem.objects.create(name="Chicken Biryani", category=self.category, price=Decimal("180.00"))
        self.assertIn("/food/catalog/card1-01.webp", food_image_for(item))

    def test_unverified_dish_has_no_image_mapping(self):
        item = MenuItem.objects.create(name="Chicken Thumsup (6 P)", category=self.category, price=Decimal("220.00"))
        self.assertIsNone(food_image_for(item))

    def test_curated_individual_dish_has_exact_photo(self):
        item = MenuItem.objects.create(name="Gobi Manchuria", category=self.category, price=Decimal("140.00"))
        self.assertIn("/food/individual/gobi-manchurian.webp", food_image_for(item))

    @override_settings(MEDIA_ROOT="/tmp/kcd-test-media")
    def test_supplied_menu_sheet_photo_takes_priority_over_old_upload(self):
        item = MenuItem.objects.create(name="Chicken Biryani", category=self.category, price=Decimal("180.00"),
            image=SimpleUploadedFile("dish.jpg", b"fake-image", content_type="image/jpeg"))
        self.assertIn("/food/catalog/card1-01.webp", food_image_for(item))

    def test_menu_page_displays_each_item_and_image(self):
        MenuItem.objects.create(name="Chicken Biryani", category=self.category, price=Decimal("180.00"))
        response = self.client.get(reverse("restaurant:menu"))
        self.assertContains(response, "Chicken Biryani")
        self.assertContains(response, "card1-01.webp")


class CheckoutTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Biryani", slug="biryani")
        self.item = MenuItem.objects.create(name="Chicken Biryani", category=self.category, price=Decimal("180.00"))
        self.payload = {"customer_name": "Test Customer", "mobile": "9876543210",
            "pickup_date": (timezone.localdate() + timedelta(days=1)).isoformat(),
            "pickup_time": "18:30", "instructions": "", "cart_json": "[]"}

    def test_checkout_uses_database_price_not_browser_price(self):
        self.payload["cart_json"] = '[{"id":%s,"qty":2,"price":1}]' % self.item.pk
        response = self.client.post(reverse("restaurant:checkout"), self.payload)
        self.assertEqual(response.status_code, 302)
        order = PickupOrder.objects.get()
        self.assertEqual(order.total, Decimal("360.00"))

    def test_checkout_rejects_unavailable_or_unpriced_item(self):
        self.item.price = None
        self.item.save()
        self.payload["cart_json"] = '[{"id":%s,"qty":1}]' % self.item.pk
        response = self.client.post(reverse("restaurant:checkout"), self.payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(PickupOrder.objects.count(), 0)

    def test_checkout_rejects_past_pickup_date(self):
        self.payload["cart_json"] = '[{"id":%s,"qty":1}]' % self.item.pk
        self.payload["pickup_date"] = (timezone.localdate() - timedelta(days=1)).isoformat()
        response = self.client.post(reverse("restaurant:checkout"), self.payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(PickupOrder.objects.count(), 0)
