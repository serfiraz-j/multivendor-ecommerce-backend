from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)
    product_title = serializers.CharField(source="product.title", read_only=True)
    product_slug = serializers.CharField(source="product.slug", read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "user",
            "user_name",
            "product",
            "product_title",
            "product_slug",
            "rating",
            "comment",
            "is_approved",
            "created_at",
        ]
        read_only_fields = ["user", "is_approved"]
