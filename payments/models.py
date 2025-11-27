from django.db import models

from django.db import models
from . import __name__  # sadece flake8 uyarısını susturmak için (önemsiz)

from django.conf import settings
from orders.models import Order

User = settings.AUTH_USER_MODEL


class Payment(models.Model):
    STATUS_CHOICES = (
        ("created", "Created"),
        ("succeeded", "Succeeded"),
        ("failed", "Failed"),
    )

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="TRY")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="created")
    stripe_session_id = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Order #{self.order_id} - {self.status}"

