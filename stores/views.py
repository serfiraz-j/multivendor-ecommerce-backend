from rest_framework import generics, permissions
from .models import Store
from .serializers import StoreListSerializer, StoreDetailSerializer
from catalog.serializers import ProductListSerializer
from catalog.models import Product


class StoreListView(generics.ListAPIView):
    queryset = Store.objects.filter(is_open=True).order_by("store_name")
    serializer_class = StoreListSerializer
    permission_classes = [permissions.AllowAny]


class StoreDetailView(generics.RetrieveAPIView):
    queryset = Store.objects.filter(is_open=True)
    serializer_class = StoreDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "store_slug"


class StoreProductsView(generics.ListAPIView):
    serializer_class = ProductListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        store_slug = self.kwargs.get("store_slug")
        return Product.objects.filter(
            store__store_slug=store_slug,
            status="active",
        ).order_by("-created_at")
