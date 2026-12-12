from django.contrib import admin
from django.utils.html import format_html
from .models import (RestaurantSettings, Category, MenuItem, GalleryImage, DailySpecial,
                     CustomerLead, PickupOrder, WebsiteFeedback, LoyaltyCustomer, FestivalGreeting)

admin.site.site_header = "Kurnool Chefs – Administration"
admin.site.site_title = "Kurnool Chefs Admin"
admin.site.index_title = "Restaurant management"

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "image_preview", "price_needs_verification", "available", "popular")
    readonly_fields = ("image_preview",)
    fieldsets = (
        (None, {"fields": ("name", "category", "description", "price", "price_needs_verification", "is_veg", "available", "popular", "sort_order")}),
        ("Food photograph", {"fields": ("image", "image_preview")}),
    )

    @admin.display(description="Photo")
    def image_preview(self, obj):
        if obj and obj.image:
            try:
                return format_html('<img src="{}" style="max-width:110px;max-height:75px;object-fit:cover;border-radius:8px;" />', obj.image.url)
            except (ValueError, OSError):
                pass
        return "Using menu fallback"
    list_filter = ("category", "available", "is_veg", "price_needs_verification")
    search_fields = ("name", "description")
    list_per_page = 50
    list_editable = ("price", "available", "popular", "price_needs_verification")

@admin.register(PickupOrder)
class PickupOrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "customer_name", "mobile", "pickup_date", "pickup_time", "total", "status", "created_at")
    list_filter = ("status", "pickup_date", "payment_status", "payment_method")
    search_fields = ("order_number", "customer_name", "mobile")
    readonly_fields = ("order_number", "items_json", "total", "created_at")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    list_per_page = 50
    actions = ("mark_accepted", "mark_preparing", "mark_ready", "mark_completed", "mark_cancelled")

    @admin.action(description="Mark selected orders as accepted")
    def mark_accepted(self, request, queryset):
        queryset.update(status="accepted")

    @admin.action(description="Mark selected orders as preparing")
    def mark_preparing(self, request, queryset):
        queryset.update(status="preparing")

    @admin.action(description="Mark selected orders as ready for pickup")
    def mark_ready(self, request, queryset):
        queryset.update(status="ready")

    @admin.action(description="Mark selected orders as completed")
    def mark_completed(self, request, queryset):
        queryset.update(status="completed")

    @admin.action(description="Cancel selected orders")
    def mark_cancelled(self, request, queryset):
        queryset.update(status="cancelled")

@admin.register(CustomerLead)
class CustomerLeadAdmin(admin.ModelAdmin):
    list_display = ("name", "mobile", "marketing_consent", "unsubscribed", "submitted_at")
    list_filter = ("marketing_consent", "unsubscribed")
    search_fields = ("name", "mobile")

@admin.register(WebsiteFeedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("name", "overall", "reviewed", "created_at")
    list_filter = ("reviewed", "overall")
    list_editable = ("reviewed",)

for model in [RestaurantSettings, Category, GalleryImage, DailySpecial, LoyaltyCustomer, FestivalGreeting]:
    admin.site.register(model)
