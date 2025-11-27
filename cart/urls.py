from django.urls import path
from .views import CartView, CartAddItemView, CartUpdateItemView, CartClearView

urlpatterns = [
    path("", CartView.as_view(), name="cart-detail"),
    path("add/", CartAddItemView.as_view(), name="cart-add-item"),
    path("update/", CartUpdateItemView.as_view(), name="cart-update-item"),
    path("clear/", CartClearView.as_view(), name="cart-clear"),
]
