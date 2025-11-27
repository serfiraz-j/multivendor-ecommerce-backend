from rest_framework import serializers
from .models import Cart, CartItem
from catalog.serializers import ProductDetailSerializer
from catalog.models import Product


class CartItemSerializer(serializers.ModelSerializer):
    product = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ["id", "sku", "quantity", "product"]

    def get_product(self, obj):
        # SKU → Variant → Product
        product = Product.objects.filter(variants__skus=obj.sku).distinct().first()
        if product:
            return {
                "id": product.id,
                "title": product.title,
                "slug": product.slug,
                "base_price": str(product.base_price),
                "currency": product.currency,
            }
        return None


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.IntegerField(source="total_items", read_only=True)

    class Meta:
        model = Cart
        fields = ["id", "items", "total_items", "created_at", "updated_at"]
