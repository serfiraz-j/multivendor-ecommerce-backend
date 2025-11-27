from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Review
from .serializers import ReviewSerializer
from catalog.models import Product
from orders.models import Order, OrderItem


class ProductReviewListView(generics.ListAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        product_slug = self.kwargs.get("slug")
        return Review.objects.filter(
            product__slug=product_slug,
            is_approved=True
        ).order_by("-created_at")


class CreateReviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        product_id = request.data.get("product")
        rating = request.data.get("rating")
        comment = request.data.get("comment", "")

        if not product_id or not rating:
            return Response(
                {"detail": "product and rating are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({"detail": "Product not found."}, status=status.HTTP_404_NOT_FOUND)

        # Opsiyonel: sadece ürünü satın alan yorum yazsın
        has_order = OrderItem.objects.filter(
            order__user=request.user,
            order__status="paid",
            product=product,
        ).exists()

        if not has_order:
            return Response(
                {"detail": "You can only review products you have purchased."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Eğer kullanıcı daha önce yorum yaptıysa update edelim
        review, created = Review.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={"rating": rating, "comment": comment},
        )

        if not created:
            review.rating = rating
            review.comment = comment
            review.save()

        # Product rating_avg / rating_count güncelle
        self.update_product_rating(product)

        serializer = ReviewSerializer(review)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update_product_rating(self, product):
        qs = Review.objects.filter(product=product, is_approved=True)
        count = qs.count()
        if count == 0:
            product.rating_avg = 0
            product.rating_count = 0
            product.save()
            return

        total = sum(r.rating for r in qs)
        product.rating_avg = total / count
        product.rating_count = count
        product.save()
