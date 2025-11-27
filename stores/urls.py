from django.urls import path
from .views import StoreListView, StoreDetailView, StoreProductsView

urlpatterns = [
    path("", StoreListView.as_view(), name="store-list"),
    path("<slug:store_slug>/", StoreDetailView.as_view(), name="store-detail"),
    path("<slug:store_slug>/products/", StoreProductsView.as_view(), name="store-products"),
]
