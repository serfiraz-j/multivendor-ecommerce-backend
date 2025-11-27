from django.shortcuts import render

import stripe
from decimal import Decimal

from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order
from .models import Payment

stripe.api_key = settings.STRIPE_SECRET_KEY


class CreateCheckoutSessionView(APIView):
    """
    Kullanıcı, ödemek istediği order_id ile istek atar.
    Biz Stripe Checkout Session oluşturup URL'yi döneriz.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"detail": "order_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            order = Order.objects.get(id=order_id, user=request.user)
        except Order.DoesNotExist:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

        if order.status not in ["pending"]:
            return Response({"detail": "Order is not in pending state."}, status=status.HTTP_400_BAD_REQUEST)

        amount = order.total_amount
        if amount <= 0:
            return Response({"detail": "Order amount must be > 0."}, status=status.HTTP_400_BAD_REQUEST)

        # Ödeme kaydı oluştur veya varsa al
        payment, created = Payment.objects.get_or_create(
            order=order,
            defaults={
                "user": request.user,
                "amount": amount,
                "currency": order.currency,
                "status": "created",
            },
        )

        domain = getattr(settings, "FRONTEND_DOMAIN", "http://localhost:3000")

        try:
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=["card"],
                mode="payment",
                line_items=[
                    {
                        "price_data": {
                            "currency": order.currency.lower(),
                            "product_data": {
                                "name": f"Order #{order.id}",
                            },
                            "unit_amount": int(amount * Decimal("100")),  # TL → kuruş
                        },
                        "quantity": 1,
                    }
                ],
                success_url=f"{domain}/payment-success?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{domain}/payment-cancelled?order_id={order.id}",
                metadata={
                    "order_id": str(order.id),
                    "user_id": str(request.user.id),
                },
            )
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        order.stripe_session_id = checkout_session["id"]
        order.save()

        payment.stripe_session_id = checkout_session["id"]
        payment.save()

        return Response(
            {
                "sessionId": checkout_session["id"],
                "checkout_url": checkout_session["url"],
            },
            status=status.HTTP_200_OK,
        )


@method_decorator(csrf_exempt, name="dispatch")
class StripeWebhookView(APIView):
    """
    Stripe'dan gelen webhook'ları dinler.
    checkout.session.completed olunca siparişi 'paid' yapar.
    """

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
        endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

        try:
            event = stripe.Webhook.construct_event(
                payload=payload,
                sig_header=sig_header,
                secret=endpoint_secret,
            )
        except ValueError:
            # Invalid payload
            return Response(status=400)
        except stripe.error.SignatureVerificationError:
            # Invalid signature
            return Response(status=400)

        # checkout.session.completed event
        if event["type"] == "checkout.session.completed":
            session = event["data"]["object"]
            session_id = session.get("id")

            try:
                order = Order.objects.get(stripe_session_id=session_id)
            except Order.DoesNotExist:
                return Response(status=200)

            order.status = "paid"
            order.save()

            Payment.objects.filter(stripe_session_id=session_id).update(status="succeeded")

        return Response(status=200)

