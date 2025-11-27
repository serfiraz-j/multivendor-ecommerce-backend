from django.shortcuts import render

from decimal import Decimal
from accounts.models import Address
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Order, OrderItem
from .serializers import OrderSerializer
from cart.models import Cart, CartItem
from catalog.models import Product


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by("-created_at")


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class CreateOrderFromCartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        # 1) Kullanıcının sepetini al
        try:
            cart = Cart.objects.get(user=request.user)
        except Cart.DoesNotExist:
            return Response({"detail": "Cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        cart_items = cart.items.select_related("sku").all()
        if not cart_items:
            return Response({"detail": "Cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        # 2) Adres bilgilerini al
        address_id = request.data.get("address_id")

        if address_id:
            # Kullanıcı kayıtlı adreslerinden birini seçmiş
            try:
                address = Address.objects.get(id=address_id, user=request.user)
            except Address.DoesNotExist:
                return Response({"detail": "Address not found."}, status=status.HTTP_404_NOT_FOUND)

            full_name = address.full_name
            address_line1 = address.address_line1
            address_line2 = address.address_line2
            city = address.city
            country = address.country
            postal_code = address.postal_code
            phone = address.phone

        else:
            # Adres elle giriliyor
            full_name = request.data.get("full_name")
            address_line1 = request.data.get("address_line1")
            address_line2 = request.data.get("address_line2", "")
            city = request.data.get("city")
            country = request.data.get("country", "Turkey")
            postal_code = request.data.get("postal_code", "")
            phone = request.data.get("phone", "")

            required_fields = [full_name, address_line1, city]
            if any(field in (None, "") for field in required_fields):
                return Response(
                    {"detail": "full_name, address_line1 and city are required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # 3) Order oluştur
        order = Order.objects.create(
            user=request.user,
            status="pending",
            total_amount=Decimal("0.00"),
            currency="TRY",
            full_name=full_name,
            address_line1=address_line1,
            address_line2=address_line2,
            city=city,
            country=country,
            postal_code=postal_code,
            phone=phone,
        )

        total = Decimal("0.00")

        # 4) CartItem → OrderItem çevir
        for item in cart_items:
            # SKU → Variant → Product
            product = Product.objects.filter(variants__skus=item.sku).distinct().first()
            if not product:
                # güvenlik için: ürün yoksa o cart item’ı atla
                continue

            unit_price = product.base_price
            line_total = unit_price * item.quantity

            OrderItem.objects.create(
                order=order,
                product=product,
                sku=item.sku,
                quantity=item.quantity,
                unit_price=unit_price,
                line_total=line_total,
            )

            total += line_total

        # 5) Sipariş toplamını güncelle
        order.total_amount = total
        order.save()

        # 6) Sepeti temizle
        cart.items.all().delete()

        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

