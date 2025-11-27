from django.contrib import admin
from .models import Category, Product, ProductMedia, Variant, SKU
from django.utils.html import format_html


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug", "parent", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class ProductMediaInline(admin.TabularInline):
    model = ProductMedia
    extra = 1


class VariantInline(admin.TabularInline):
    model = Variant
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "slug", "store", "base_price", "currency", "status", "rating_avg", "rating_count", "created_at")
    list_filter = ("status", "currency")
    search_fields = ("title", "slug", "store__store_name")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProductMediaInline, VariantInline]

    # 🔽 SATIClYA GÖRE FİLTRELEME
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        if getattr(request.user, "is_seller", False):
            return qs.filter(store__seller__user=request.user)
        return qs

    def has_module_permission(self, request):
        return request.user.is_superuser or getattr(request.user, "is_seller", False)


@admin.register(ProductMedia)
class ProductMediaAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "thumbnail", "is_main", "sort_order")
    list_filter = ("is_main",)

    def thumbnail(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="60" height="60" style="object-fit:cover;border-radius:4px;" />',
                obj.image.url,
            )
        return "-"
    thumbnail.short_description = "Önizleme"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        if getattr(request.user, "is_seller", False):
            return qs.filter(product__store__seller__user=request.user)
        return qs

    def has_module_permission(self, request):
        return request.user.is_superuser or getattr(request.user, "is_seller", False)


@admin.register(Variant)
class VariantAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "name")
    search_fields = ("name", "product__title")

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        if getattr(request.user, "is_seller", False):
            return qs.filter(product__store__seller__user=request.user)
        return qs

    def has_module_permission(self, request):
        return request.user.is_superuser or getattr(request.user, "is_seller", False)


@admin.register(SKU)
class SKUAdmin(admin.ModelAdmin):
    list_display = ("id", "sku_code", "variant", "stock_qty", "stock_reserved", "is_active")
    list_filter = ("is_active",)
    search_fields = ("sku_code",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        if getattr(request.user, "is_seller", False):
            return qs.filter(variant__product__store__seller__user=request.user)
        return qs

    def has_module_permission(self, request):
        return request.user.is_superuser or getattr(request.user, "is_seller", False)