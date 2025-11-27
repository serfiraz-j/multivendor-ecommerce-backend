from rest_framework import serializers
from .models import SellerProfile, Store

class SellerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = SellerProfile
        fields = ["company_name", "tax_number", "status", "created_at"]


class StoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = ["store_name", "store_slug", "description", "rating_avg", "rating_count", "is_open", "created_at"]


class StoreListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = [
            "id",
            "store_name",
            "store_slug",
            "description",
            "rating_avg",
            "rating_count",
            "is_open",
            "logo",
            "banner"
        ]


class StoreDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = [
            "id",
            "store_name",
            "store_slug",
            "description",
            "rating_avg",
            "rating_count",
            "is_open",
            "created_at",
        ]
