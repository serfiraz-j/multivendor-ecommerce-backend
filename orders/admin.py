from django.contrib import admin
from .models import Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1



@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "total_amount", "currency", "created_at")
    list_filter = ("status", "currency", "created_at")
    search_fields = ("id", "user__username", "user__email")
    inlines = [OrderItemInline]
    readonly_fields = ("created_at", "updated_at")

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        if getattr(request.user, "is_seller", False):
            # satıcıya ait ürünlerin bulunduğu siparişler
            return qs.filter(items__product__store__seller__user=request.user).distinct()
        return qs

    def has_module_permission(self, request):
        return request.user.is_superuser or getattr(request.user, "is_seller", False)
