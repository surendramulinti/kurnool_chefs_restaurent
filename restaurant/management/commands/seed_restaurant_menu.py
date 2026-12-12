"""Idempotently seed the restaurant menu and gallery without deleting records.

Printed prices are retained where supplied. Items without a readable source price
use editable estimated INR prices so the public menu never shows a blank price.
Existing menu records are never overwritten by this seed command.
"""
from decimal import Decimal
from pathlib import Path
from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from restaurant.models import Category, MenuItem, RestaurantSettings, GalleryImage

MENU = [
    ("Light Snacks", [
        ("Masala Papad",30,True), ("Roast Papad",25,True), ("Fry Papad",25,True), ("Finger Chips",110,True),
    ]),
    ("Vegetarian Starters", [
        ("Onion Pakoda",100,True), ("Ring Pakoda",120,True), ("Veg Manchuria",140,True),
        ("Veg Chilli",140,True), ("Veg 65",140,True), ("Veg Burani",150,True),
        ("Veg Basket",150,True), ("Veg Sangrella",160,True), ("Veg Pakoda",140,True),
        ("Special Veg Pudin(a) Dry",160,True), ("Special Veg Pithiyala",160,True), ("Special Veg Mangolia",160,True),
    ]),
    ("Gobi Starters", [
        ("Gobi Manchuria",140,True), ("Gobi Chilly",140,True), ("Gobi 65 Dry",140,True),
        ("Gobi Mangolia",160,True), ("Gobi Sezwan",160,True),
    ]),
    ("Paneer Starters", [
        ("Paneer Chilly",170,True), ("Paneer Megistic",170,True), ("Paneer 65",170,True), ("Paneer Manchuria",170,True),
    ]),
    ("Baby Corn Starters", [
        ("Baby Corn Mangolia",160,True), ("Baby Corn Capse",160,True), ("Baby Corn Pudina",160,True),
        ("Baby Corn Gulzar",160,True), ("Baby Corn 65",160,True),
    ]),
    ("Mushroom Starters", [
        ("Mushroom Chilly",160,True), ("Mushroom Paper Dry",160,True), ("Mushroom Mangolia",160,True),
        ("Mushroom Pudina",160,True), ("Mushroom Gulzar",160,True),
    ]),
    ("Biryani", [
        ("Chicken Biryani",None,False), ("Chicken Roast Biryani",None,False), ("Chicken Special Biryani",None,False),
        ("Natu Kodi Biryani",None,False), ("Mutton Biryani",None,False), ("Fish Biryani",None,False),
        ("Prawns Biryani",None,False), ("Egg Biryani",None,False), ("Veg Biryani",None,True),
        ("Chicken Rayalaseema Biryani",None,False), ("Kamju Biryani",None,False),
    ]),
    ("Chinese Fried Rice", [
        ("Chicken Fried Rice",150,False), ("Mutton Fried Rice",200,False), ("Prawns Fried Rice",180,False),
        ("Fish Fried Rice",180,False), ("Egg Fried Rice",None,False), ("Veg Fried Rice",None,True),
        ("Masala Fried Rice",None,True), ("Lemon Fried Rice",90,True), ("Tomato Fried Rice",None,True),
        ("Jeera Fried Rice",None,True), ("Paneer Fried Rice",160,True), ("Mushroom Fried Rice",160,True),
        ("Kaju Fried Rice",180,True), ("All Mix Veg Fried Rice",180,True), ("All Mix Non-Veg Fried Rice",200,False),
    ]),
    ("Roti and Indian Breads", [
        ("Roti",20,True), ("Butter Naan",30,True), ("Plain Naan",25,True), ("Butter Kulcha",30,True),
        ("Masala Kulcha",40,True), ("Plain Kulcha",25,True), ("Aloo Parota",35,True),
        ("Pulka",None,True), ("Chapati",20,True), ("Butter Roti",25,True),
    ]),
    ("Chicken Dry Items", [
        (n,None,False) for n in ["Chicken Chilly","Chicken 65","Chicken Paper Dry","Chicken Manchuria","Chicken Majestic",
        "Special Chicken 555","Special Chicken Sangrella","Special Chicken Busket","Special Chicken Alluddin",
        "Special Chicken Khaju","Soya Chicken","Chicken Pataka","Rayalaseema Dry","Chicken Thumsup (6 P)",
        "Chicken Lalipap (6 P)","Chicken Drum Sticks","Special Lemon Chicken","Special Garlic Chicken Dry"]
    ]),
    ("Chicken Curries", [
        (n,None,False) for n in ["Chicken Kolapuri","Chicken Kadai","Butter Chicken","Chicken Rayalaseema","Andhra Chicken",
        "Chicken Maharani","Chicken Afgani","Ginger Chicken","Chicken Sulthana","Special Chicken Curry",
        "Chicken Mandakeni","Chicken Curry Bon(s)","Chicken Hyderabad","Chicken Dil Kush","Chicken Nawab",
        "Chicken Hundai","Chicken Shai Kurma"]
    ]),
    ("Natu Kodi Items", [(n,None,False) for n in ["Natukodi Dry","Natukodi Roast","Natukodi Pulusu","Natukodi Curry"]]),
    ("Mutton Items", [(n,None,False) for n in ["Mutton Manchuriya","Mutton Chilly","Mutton 65","Mutton Mangali","Mutton Paper Dry",
        "Mutton Rayalaseema","Kadai Mutton","Butter Mutton","Mutton Kolapuri","Special Mutton Curry","Mutton Sulthan"]]),
    ("Fish and Prawns", [(n,None,False) for n in ["Apollo Fish","Fish Manchuri","Fish Chilly","Special Lemon Coriander Fish",
        "Fish Rayalaseema","Fish Colopuri","Fish Kadai","Butter Fish","Fish Andhra","Loose Prawns",
        "Prawns Manchuria","Prawns Chilly","Prawns 65","Prawns Fry","Paper Prawns","Prawns Rayalaseema",
        "Prawns Kolpuri","Prawns Andhra","Prawns Kadai","Prawns Masala","Prawns Sulthana"]]),
    ("Kamju", [(n,None,False) for n in ["Kamju Rost","Kamju Chilly","Kamju Munchuria","Kamju Curry"]]),
]


# Estimated INR prices for menu items whose printed prices were unavailable.
# These are suggested starting prices and should be reviewed by the restaurant.
PRICE_SUGGESTIONS = {'Chicken Biryani': 190, 'Chicken Roast Biryani': 220, 'Chicken Special Biryani': 240, 'Natu Kodi Biryani': 260, 'Mutton Biryani': 260, 'Fish Biryani': 220, 'Prawns Biryani': 240, 'Egg Biryani': 150, 'Veg Biryani': 170, 'Chicken Rayalaseema Biryani': 230, 'Kamju Biryani': 250, 'Egg Fried Rice': 150, 'Veg Fried Rice': 130, 'Masala Fried Rice': 140, 'Tomato Fried Rice': 120, 'Jeera Fried Rice': 130, 'Pulka': 15, 'Chicken Chilly': 190, 'Chicken 65': 200, 'Chicken Paper Dry': 210, 'Chicken Manchuria': 190, 'Chicken Majestic': 220, 'Special Chicken 555': 240, 'Special Chicken Sangrella': 240, 'Special Chicken Busket': 250, 'Special Chicken Alluddin': 260, 'Special Chicken Khaju': 240, 'Soya Chicken': 180, 'Chicken Pataka': 220, 'Rayalaseema Dry': 230, 'Chicken Thumsup (6 P)': 240, 'Chicken Lalipap (6 P)': 250, 'Chicken Drum Sticks': 250, 'Special Lemon Chicken': 220, 'Special Garlic Chicken Dry': 220, 'Chicken Kolapuri': 220, 'Chicken Kadai': 220, 'Butter Chicken': 220, 'Chicken Rayalaseema': 230, 'Andhra Chicken': 230, 'Chicken Maharani': 240, 'Chicken Afgani': 240, 'Ginger Chicken': 220, 'Chicken Sulthana': 250, 'Special Chicken Curry': 250, 'Chicken Mandakeni': 250, 'Chicken Curry Bon(s)': 240, 'Chicken Hyderabad': 230, 'Chicken Dil Kush': 240, 'Chicken Nawab': 240, 'Chicken Hundai': 240, 'Chicken Shai Kurma': 250, 'Natukodi Dry': 250, 'Natukodi Roast': 260, 'Natukodi Pulusu': 240, 'Natukodi Curry': 250, 'Mutton Manchuriya': 240, 'Mutton Chilly': 240, 'Mutton 65': 250, 'Mutton Mangali': 260, 'Mutton Paper Dry': 250, 'Mutton Rayalaseema': 270, 'Kadai Mutton': 260, 'Butter Mutton': 270, 'Mutton Kolapuri': 270, 'Special Mutton Curry': 280, 'Mutton Sulthan': 280, 'Apollo Fish': 220, 'Fish Manchuri': 200, 'Fish Chilly': 200, 'Special Lemon Coriander Fish': 220, 'Fish Rayalaseema': 220, 'Fish Colopuri': 220, 'Fish Kadai': 220, 'Butter Fish': 220, 'Fish Andhra': 220, 'Loose Prawns': 200, 'Prawns Manchuria': 220, 'Prawns Chilly': 220, 'Prawns 65': 220, 'Prawns Fry': 220, 'Paper Prawns': 230, 'Prawns Rayalaseema': 240, 'Prawns Kolpuri': 240, 'Prawns Andhra': 230, 'Prawns Kadai': 240, 'Prawns Masala': 240, 'Prawns Sulthana': 250, 'Kamju Rost': 260, 'Kamju Chilly': 260, 'Kamju Munchuria': 260, 'Kamju Curry': 240}

class Command(BaseCommand):
    help = "Add the supplied Kurnool Chefs Family Restaurant reference menu and restaurant gallery safely."
    def handle(self, *args, **options):
        # Seeding the reference menu must never rewrite the restaurant's existing settings.
        created = 0
        for order, (category_name, dishes) in enumerate(MENU, 1):
            slug = "-".join(category_name.lower().replace("&", "and").split())
            category, _ = Category.objects.get_or_create(name=category_name, defaults={"slug":slug,"sort_order":order*10})
            for index, (name, price, veg) in enumerate(dishes, 1):
                effective_price = price if price is not None else PRICE_SUGGESTIONS.get(name)
                obj, was_created = MenuItem.objects.get_or_create(
                    name=name, category=category,
                    defaults={"price":Decimal(str(effective_price)) if effective_price is not None else None,
                              "price_needs_verification":effective_price is None,
                              "is_veg":veg,"available":True,"sort_order":index*10,
                              "description":"Prepared fresh to order."})
                created += int(was_created)
        assets = Path(settings.BASE_DIR) / "static" / "restaurant" / "images"
        gallery = [
            ("Restaurant entrance", "restaurant-entry.jpg", "A warm welcome at Kurnool Chefs Family Restaurant."),
            ("Family garden dining", "restaurant-garden.jpg", "Open-air seating for family dining."),
            ("Restaurant exterior", "restaurant-front.jpg", "Visit us at our Kurnool location."),
            ("Roti and curry", "food-roti-curry.jpg", "Freshly prepared Indian breads served with curry."),
        ]
        for order, (title, filename, caption) in enumerate(gallery, 1):
            if not GalleryImage.objects.filter(title=title).exists() and (assets/filename).exists():
                with open(assets/filename, "rb") as f:
                    GalleryImage.objects.create(title=title, image=File(f, name=filename), caption=caption, sort_order=order*10)
        self.stdout.write(self.style.SUCCESS(f"Menu seed complete. Added {created} new dishes; existing records were preserved."))
        self.stdout.write(self.style.WARNING("Items with unclear handwritten prices are saved as 'price to be verified' and cannot be ordered until an admin confirms the price."))
