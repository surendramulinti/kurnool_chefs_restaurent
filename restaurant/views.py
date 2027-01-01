
import json
from functools import lru_cache
from urllib.parse import quote
from django.conf import settings
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Category, MenuItem, DailySpecial, GalleryImage, RestaurantSettings, PickupOrder, CustomerLead, LoyaltyCustomer
from .forms import LeadForm, PickupForm, FeedbackForm


def restaurant_settings():
    return RestaurantSettings.objects.first() or RestaurantSettings.objects.create()


@lru_cache(maxsize=1)
def _menu_image_map():
    """Return only verified dish-to-image matches.

    The generated catalog for cards 2-4 contains several shifted/incorrect
    assignments, so those entries are deliberately not exposed to customers.
    Card 1's 37 generated images retain their verified item order. A small
    additional allowlist uses standalone images whose subject is an exact dish
    match. No category-based or generic fallback is permitted.
    """
    mapping_path = settings.BASE_DIR / "restaurant" / "menu_image_map.json"
    try:
        raw = json.loads(mapping_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raw = {}

    def normalize(value):
        import re
        return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()

    # Only card 1's sequence is currently verified item-by-item.
    mapping = {
        normalize(name): ("catalog/" + filename)
        for name, filename in raw.items()
        if str(filename).startswith("card1-")
    }

    # Exact standalone matches for selected dishes from cards 2-4.
    curated = {
        "chicken 65": "chicken-65.webp",
        "gobi manchuria": "gobi-manchurian.webp",
        "paneer chilly": "chilli-paneer.webp",
        "baby corn 65": "baby-corn-manchurian.webp",
        "andhra chicken": "andhra-chicken-curry.webp",
        "mutton rayalaseema": "rayalaseema-mutton-curry.webp",
        "apollo fish": "fish-fry.webp",
        "prawns fry": "prawns-fry.webp",
    }

    for name, filename in curated.items():
        mapping[normalize(name)] = "individual/" + filename

    return mapping


def food_image_for(item):
    """Return a verified, item-specific image URL or None when no match exists."""
    import re
    normalized_name = re.sub(
        r"[^a-z0-9]+", " ", item.name.lower()
    ).strip()

    relative_path = _menu_image_map().get(normalized_name)

    if not relative_path:
        return None

    image_path = (
        settings.BASE_DIR
        / "static"
        / "restaurant"
        / "food"
        / relative_path
    )

    if not image_path.is_file():
        return None

    return (
        settings.STATIC_URL.rstrip("/")
        + "/restaurant/food/"
        + relative_path
    )


def home(request):
    cfg = restaurant_settings()

    special = (
        DailySpecial.objects.filter(
            active=True,
            starts_at__lte=timezone.now()
        )
        .filter(ends_at__isnull=True)
        .first()
    )

    if not special:
        special = next(
            (
                x for x in DailySpecial.objects.filter(
                    active=True,
                    starts_at__lte=timezone.now()
                )
                if x.currently_valid
            ),
            None
        )

    featured_names = [
        "Gobi Manchuria",
        "Paneer Chilly",
        "Paneer 65",
        "Chicken Fried Rice",
        "Prawns Fried Rice",
        "Lemon Fried Rice",
        "Paneer Fried Rice",
        "Mushroom Fried Rice",
        "Kaju Fried Rice",
        "Finger Chips",
        "Butter Naan",
        "Baby Corn 65"
    ]

    favourites = MenuItem.objects.filter(
        available=True,
        price__isnull=False,
        name__in=featured_names
    ).order_by("-popular", "sort_order", "id")

    gallery = GalleryImage.objects.filter(
        active=True
    ).order_by("sort_order")[:8]

    verified_favourites = []

    for item in favourites:
        item.display_image_url = food_image_for(item)

        if item.display_image_url:
            verified_favourites.append(item)

    favourites = verified_favourites

    return render(
        request,
        "restaurant/home.html",
        {
            "cfg": cfg,
            "special": special,
            "special_image_url": (
                special.image.url
                if special and special.image
                else settings.STATIC_URL.rstrip("/")
                + "/restaurant/food/biryani.webp"
            ),
            "favourites": favourites,
            "gallery": gallery
        }
    )


def cart(request):
    return render(request, "restaurant/cart.html")


def menu(request):
    items = list(
        MenuItem.objects.filter(
            available=True
        ).select_related("category")
    )

    q = request.GET.get("q", "").strip()
    cat = request.GET.get("category", "")
    kind = request.GET.get("kind", "")

    if q:
        items = [
            item for item in items
            if q.casefold() in item.name.casefold()
        ]

    if cat:
        items = [
            item for item in items
            if item.category.slug == cat
        ]

    if kind == "veg":
        items = [
            item for item in items
            if item.is_veg
        ]

    elif kind == "nonveg":
        items = [
            item for item in items
            if not item.is_veg
        ]

    # Hide dishes without a verified matching image.
    verified_items = []

    for item in items:
        item.display_image_url = food_image_for(item)

        if item.display_image_url:
            verified_items.append(item)

    items = verified_items

    visible_category_ids = {
        item.category_id for item in items
    }

    categories = [
        category
        for category in Category.objects.filter(active=True)
        if category.id in visible_category_ids
    ]

    return render(
        request,
        "restaurant/menu.html",
        {
            "categories": categories,
            "items": items,
            "q": q,
            "selected_category": cat,
            "kind": kind,
        }
    )


# UPDATED CHECKOUT: DELIVERY AND PICKUP THROUGH WHATSAPP
def checkout(request):
    cfg = restaurant_settings()

    whatsapp_number = "".join(
        filter(
            str.isdigit,
            str(cfg.whatsapp_number or "")
        )
    )

    if not whatsapp_number:
        whatsapp_number = "918367284637"

    return render(
        request,
        "restaurant/checkout.html",
        {
            "whatsapp_number": whatsapp_number,
        }
    )


def order_complete(request, order_number):
    order = get_object_or_404(
        PickupOrder,
        order_number=order_number
    )

    cfg = restaurant_settings()

    lines = "\n".join(
        f'{x["name"]} x {x["quantity"]} - ₹{x["line_total"]}'
        for x in order.items_json
    )

    msg = (
        f"Hello Kurnool Chefs! I submitted pickup order "
        f"{order.order_number}.\n"
        f"{lines}\n"
        f"Total: ₹{order.total}\n"
        f"Please confirm availability and acceptance."
    )

    wa = (
        f"https://wa.me/{cfg.whatsapp_number}"
        f"?text={quote(msg)}"
    )

    return render(
        request,
        "restaurant/order_complete.html",
        {
            "order": order,
            "wa": wa
        }
    )


def feedback(request):
    form = FeedbackForm(
        request.POST or None,
        request.FILES or None
    )

    if request.method == "POST" and form.is_valid():
        form.save()

        messages.success(
            request,
            "Thank you. Your feedback has been received."
        )

        return redirect("restaurant:feedback")

    return render(
        request,
        "restaurant/feedback.html",
        {"form": form}
    )


def join(request):
    form = LeadForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        obj = form.save(commit=False)

        if obj.marketing_consent:
            obj.consented_at = timezone.now()

        try:
            obj.save()

            messages.success(
                request,
                "Thanks for joining Kurnool Chefs updates."
            )

        except IntegrityError:
            messages.info(
                request,
                "This mobile number is already registered."
            )

        return redirect("restaurant:home")

    return render(
        request,
        "restaurant/join.html",
        {"form": form}
    )


def unsubscribe(request):
    if request.method == "POST":

        mobile = request.POST.get("mobile", "")

        CustomerLead.objects.filter(
            mobile=mobile
        ).update(
            unsubscribed=True,
            marketing_consent=False
        )

        messages.success(
            request,
            "If the number was registered, marketing preferences have been updated."
        )

        return redirect("restaurant:home")

    return render(
        request,
        "restaurant/unsubscribe.html"
    )


def loyalty(request):
    customer = None

    mobile = request.GET.get("mobile", "")

    if mobile:
        customer = LoyaltyCustomer.objects.filter(
            mobile=mobile
        ).first()

    return render(
        request,
        "restaurant/loyalty.html",
        {
            "customer": customer,
            "mobile": mobile,
            "progress": (
                customer.qualifying_orders % 10
                if customer else 0
            )
        }
    )


def about(request):
    return render(
        request,
        "restaurant/about.html",
        {"cfg": restaurant_settings()}
    )


def contact(request):
    return render(
        request,
        "restaurant/contact.html",
        {"cfg": restaurant_settings()}
    )


def qr_menu(request):
    url = settings.SITE_URL.rstrip("/") + "/menu/"

    try:
        import qrcode

        img = qrcode.make(url)

        from io import BytesIO

        buff = BytesIO()
        img.save(buff, format="PNG")

        return HttpResponse(
            buff.getvalue(),
            content_type="image/png"
        )

    except Exception:
        return HttpResponse(
            "QR generation unavailable. Install qrcode[pil].",
            status=500
        )
