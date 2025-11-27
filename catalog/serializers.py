from rest_framework import serializers
from .models import Category
from rest_framework import serializers
from .models import Category, Product, ProductMedia, Variant, SKU


class CategorySerializer(serializers.ModelSerializer):
    parent = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "parent", "is_active", "created_at"]


class CategorySerializer(serializers.ModelSerializer):
    parent = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "parent", "is_active", "created_at"]


class ProductMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductMedia
        fields = ["image", "alt_text", "is_main", "sort_order"]


class SKUSerializer(serializers.ModelSerializer):
    class Meta:
        model = SKU
        fields = [
            "id",
            "sku_code",
            "stock_qty",
            "stock_reserved",
            "is_active",
            "weight_g",
            "width_mm",
            "height_mm",
            "depth_mm",
        ]


class VariantSerializer(serializers.ModelSerializer):
    skus = SKUSerializer(many=True, read_only=True)

    class Meta:
        model = Variant
        fields = ["id", "name", "attributes_json", "extra_price", "skus"]


class ProductListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "base_price",
            "currency",
            "rating_avg",
            "rating_count",
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    media = ProductMediaSerializer(many=True, read_only=True)
    variants = VariantSerializer(many=True, read_only=True)
    primary_category = CategorySerializer(read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "description",
            "base_price",
            "currency",
            "rating_avg",
            "rating_count",
            "status",
            "primary_category",
            "media",
            "variants",
            "created_at",
            "updated_at",
        ]
