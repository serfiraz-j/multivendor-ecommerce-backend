from django.urls import path
from .views import ProductReviewListView, CreateReviewView

urlpatterns = [
    path("product/<slug:slug>/", ProductReviewListView.as_view(), name="product-review-list"),
    path("create/", CreateReviewView.as_view(), name="review-create"),
]
