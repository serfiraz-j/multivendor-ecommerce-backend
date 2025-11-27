from django.db import models

from django.db import models
from django.conf import settings
from catalog.models import Product

User = settings.AUTH_USER_MODEL


class Review(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]  # 1–5 arası

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reviews")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True)
    is_approved = models.BooleanField(default=True)  # istersen moderasyon ekleriz
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "product")  # aynı ürün için 1 yorum

    def __str__(self):
        return f"{self.user} - {self.product} ({self.rating})"

