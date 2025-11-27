from django.shortcuts import render

from rest_framework import generics, permissions
from .models import Category
from rest_framework import generics, permissions
from .models import Category, Product
from .serializers import (
    CategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
)

class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.filter(is_active=True).order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.filter(is_active=True).order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductListView(generics.ListAPIView):
    serializer_class = ProductListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Product.objects.filter(status="active").order_by("-created_at")

        category_slug = self.request.query_params.get("category")
        store_id = self.request.query_params.get("store")
        min_price = self.request.query_params.get("min_price")
        max_price = self.request.query_params.get("max_price")
        search = self.request.query_params.get("search")

        if category_slug:
            qs = qs.filter(primary_category__slug=category_slug)

        if store_id:
            qs = qs.filter(store_id=store_id)

        if min_price:
            qs = qs.filter(base_price__gte=min_price)

        if max_price:
            qs = qs.filter(base_price__lte=max_price)

        if search:
            qs = qs.filter(title__icontains=search)

        return qs


class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.filter(status="active")
    serializer_class = ProductDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"
