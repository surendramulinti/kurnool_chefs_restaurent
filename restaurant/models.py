import uuid
from django.db import models
from django.utils import timezone

class RestaurantSettings(models.Model):
    name = models.CharField(max_length=160, default="Kurnool Chefs Family Restaurant")
    address = models.TextField(default="NH 44, Jaganatha Gattu Temple Road, Dupadu, Kurnool, Salkapuram, Andhra Pradesh – 518218")
    primary_phone = models.CharField(max_length=20, default="8985558182")
    additional_phone_1 = models.CharField(max_length=20, default="9160844828", blank=True)
    additional_phone_2 = models.CharField(max_length=20, default="9490641107", blank=True)
    whatsapp_number = models.CharField(max_length=20, default="918367284637")
    google_rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.1)
    google_review_count = models.PositiveIntegerField(default=1506)
    delivery_message = models.CharField(max_length=200, default="Free door delivery - confirm availability", blank=True)
    catering_available = models.BooleanField(default=True)
    opening_time = models.TimeField(default="09:00")
    closing_time = models.TimeField(default="23:00")
    class Meta:
        verbose_name = "Restaurant settings"
        verbose_name_plural = "Restaurant settings"
    def __str__(self): return self.name

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    sort_order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    class Meta: ordering = ["sort_order", "name"]
    def __str__(self): return self.name

class MenuItem(models.Model):
    name = models.CharField(max_length=140)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="items")
    description = models.CharField(max_length=300, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    price_needs_verification = models.BooleanField(default=False)
    is_veg = models.BooleanField(default=False)
    available = models.BooleanField(default=True)
    popular = models.BooleanField(default=False)
    image = models.ImageField(upload_to="menu/", blank=True, null=True)
    sort_order = models.PositiveIntegerField(default=0)
    class Meta: ordering = ["category__sort_order", "sort_order", "name"]
    def __str__(self): return self.name

class GalleryImage(models.Model):
    title = models.CharField(max_length=120)
    image = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=240, blank=True)
    active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    def __str__(self): return self.title

class DailySpecial(models.Model):
    name = models.CharField(max_length=140)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    offer_price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    image = models.ImageField(upload_to="specials/", blank=True, null=True)
    starts_at = models.DateTimeField(default=timezone.now)
    ends_at = models.DateTimeField(null=True, blank=True)
    active = models.BooleanField(default=True)
    sold_out = models.BooleanField(default=False)
    def __str__(self): return self.name
    @property
    def currently_valid(self):
        now = timezone.now()
        return self.active and self.starts_at <= now and (not self.ends_at or self.ends_at >= now)

class CustomerLead(models.Model):
    name = models.CharField(max_length=120)
    mobile = models.CharField(max_length=10)
    birthday = models.DateField(null=True, blank=True)
    marketing_consent = models.BooleanField(default=False)
    consented_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    unsubscribed = models.BooleanField(default=False)
    class Meta: constraints = [models.UniqueConstraint(fields=["mobile"], name="unique_lead_mobile")]
    def __str__(self): return f"{self.name} ({self.mobile})"

class PickupOrder(models.Model):
    STATUS_CHOICES = [
        ("new", "New"), ("accepted", "Accepted"), ("preparing", "Preparing"),
        ("ready", "Ready for pickup"), ("completed", "Completed"), ("cancelled", "Cancelled")
    ]
    order_number = models.CharField(max_length=16, unique=True, editable=False)
    customer_name = models.CharField(max_length=120)
    mobile = models.CharField(max_length=10)
    pickup_date = models.DateField()
    pickup_time = models.TimeField()
    instructions = models.TextField(blank=True)
    items_json = models.JSONField(default=list)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=12, choices=[("cash", "Cash on pickup"), ("upi", "UPI at restaurant (manual payment)")], default="cash")
    payment_status = models.CharField(max_length=12, choices=[("pending", "Payment pending"), ("paid", "Paid — verified by restaurant")], default="pending")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    estimated_minutes = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        if not self.order_number: self.order_number = "KCD-" + uuid.uuid4().hex[:8].upper()
        super().save(*args, **kwargs)
    def __str__(self): return self.order_number

class WebsiteFeedback(models.Model):
    name = models.CharField(max_length=120)
    mobile = models.CharField(max_length=10, blank=True)
    food_quality = models.PositiveSmallIntegerField()
    taste = models.PositiveSmallIntegerField()
    service = models.PositiveSmallIntegerField()
    ambience = models.PositiveSmallIntegerField()
    overall = models.PositiveSmallIntegerField()
    suggestions = models.TextField(blank=True)
    photo = models.ImageField(upload_to="feedback/", blank=True, null=True)
    reviewed = models.BooleanField(default=False)
    private_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"Feedback from {self.name}"

class LoyaltyCustomer(models.Model):
    name = models.CharField(max_length=120)
    mobile = models.CharField(max_length=10, unique=True)
    loyalty_id = models.CharField(max_length=16, unique=True, editable=False)
    qualifying_orders = models.PositiveIntegerField(default=0)
    points = models.PositiveIntegerField(default=0)
    birthday = models.DateField(null=True, blank=True)
    rewards_earned = models.PositiveIntegerField(default=0)
    rewards_redeemed = models.PositiveIntegerField(default=0)
    def save(self, *args, **kwargs):
        if not self.loyalty_id: self.loyalty_id = "KCDL-" + uuid.uuid4().hex[:8].upper()
        super().save(*args, **kwargs)
    def __str__(self): return f"{self.name} ({self.loyalty_id})"

class FestivalGreeting(models.Model):
    name = models.CharField(max_length=100)
    festival_date = models.DateField(null=True, blank=True)
    greeting_english = models.TextField(blank=True)
    greeting_telugu = models.TextField(blank=True)
    offer = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to="festivals/", blank=True, null=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name
