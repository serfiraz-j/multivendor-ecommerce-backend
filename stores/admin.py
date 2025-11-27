from django.contrib import admin
from .models import SellerProfile, Store
from django.utils.html import format_html

@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "company_name", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("user__username", "company_name")


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "store_name",
        "seller",
        "logo_thumb",
        "rating_avg",
        "rating_count",
        "is_open",
        "created_at",
    )
    list_filter = ("is_open",)
    search_fields = ("store_name", "seller__user__username")

    def logo_thumb(self, obj):
        if getattr(obj, "logo", None):
            return format_html(
                '<img src="{}" width="50" height="50" style="object-fit:cover;border-radius:4px;" />',
                obj.logo.url,
            )
        return "-"
    logo_thumb.short_description = "Logo"

    # SATIClYA GÖRE FİLTRELEME
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        # satıcı ise sadece kendi mağazası
        if getattr(request.user, "is_seller", False):
            return qs.filter(seller__user=request.user)
        # başka staff türü varsa onlara da hepsi görünebilir veya istersen kısıtlayabilirsin
        return qs

    def has_module_permission(self, request):
        # Süperuser veya satıcıysa Stores modülünü görebilsin
        return request.user.is_superuser or getattr(request.user, "is_seller", False)