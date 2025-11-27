from django.db import models
from stores.models import Store 
from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="children",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        # parent varsa "Elektronik > Telefon" gibi gözüksün
        if self.parent:
            return f"{self.parent} > {self.name}"
        return self.name

class Product(models.Model):
    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name="products",
        null=True,      # şimdilik test kolay olsun diye nullable
        blank=True,
    )
    primary_category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    summary = models.CharField(max_length=500, blank=True)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="TRY")

    status = models.CharField(
        max_length=20,
        choices=(
            ("draft", "Draft"),
            ("active", "Active"),
            ("inactive", "Inactive"),
        ),
        default="active",
    )

    rating_avg = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    rating_count = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class ProductMedia(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="media",
    )
    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True, 
    )
    alt_text = models.CharField(max_length=255, blank=True)
    is_main = models.BooleanField(default=False)
    sort_order = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.product.title} - {self.image.name if self.image else 'no-image'}"



class Variant(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants",
    )
    name = models.CharField(max_length=100)  # Örn: "Kırmızı / M"
    attributes_json = models.JSONField(default=dict, blank=True)
    # Örn: {"color": "red", "size": "M"}
    extra_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Varyant ekstra fiyat farkı varsa",
    )

    def __str__(self):
        return f"{self.product.title} - {self.name}"


class SKU(models.Model):
    variant = models.ForeignKey(
        Variant,
        on_delete=models.CASCADE,
        related_name="skus",
    )
    sku_code = models.CharField(max_length=100, unique=True)
    stock_qty = models.IntegerField(default=0)
    stock_reserved = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    weight_g = models.IntegerField(default=0)
    width_mm = models.IntegerField(default=0)
    height_mm = models.IntegerField(default=0)
    depth_mm = models.IntegerField(default=0)

    def __str__(self):
        return self.sku_code