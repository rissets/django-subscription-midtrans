"""
Example views demonstrating full usage of the Django Subscription Midtrans package.

Includes:
- Landing page with plans
- User registration/login
- Subscription creation with ALL payment methods
- Payment status & details
- Subscription management (pause, resume, cancel, change plan)
- Invoice listing
- Notification center
- Webhook simulator for testing
"""
import hashlib
import uuid
from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from subscriptions.client import MidtransAPIError
from subscriptions.models import (
    Invoice,
    NotificationLog,
    Payment,
    Plan,
    Subscription,
    TopUp,
    WebhookLog,
)
from subscriptions.services import SubscriptionService, WalletService


# ─── Public Pages ─────────────────────────────────────────────────────────────


def landing_page(request):
    """Landing page showing available subscription plans."""
    plans = Plan.objects.filter(status=Plan.Status.ACTIVE).order_by("sort_order", "price")
    active_sub = None
    if request.user.is_authenticated:
        active_sub = SubscriptionService.get_active_subscription(request.user)
    return render(request, "example/landing.html", {
        "plans": plans,
        "active_subscription": active_sub,
    })


# ─── Auth ─────────────────────────────────────────────────────────────────────


def register_view(request):
    """Simple user registration."""
    if request.user.is_authenticated:
        return redirect("example:dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        errors = []
        if not username:
            errors.append("Username is required.")
        if not email:
            errors.append("Email is required.")
        if not password or len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != password2:
            errors.append("Passwords do not match.")
        if User.objects.filter(username=username).exists():
            errors.append("Username already taken.")

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, "example/register.html")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=request.POST.get("first_name", ""),
            last_name=request.POST.get("last_name", ""),
        )
        login(request, user)
        messages.success(request, "Account created successfully!")
        return redirect("example:dashboard")

    return render(request, "example/register.html")


def login_view(request):
    """Simple login view."""
    if request.user.is_authenticated:
        return redirect("example:dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get("next", "example:dashboard")
            return redirect(next_url)
        messages.error(request, "Invalid credentials.")

    return render(request, "example/login.html")


def logout_view(request):
    logout(request)
    return redirect("example:landing")


# ─── Dashboard ────────────────────────────────────────────────────────────────


@login_required
def dashboard(request):
    """User dashboard showing subscription status, recent payments, and notifications."""
    active_sub = SubscriptionService.get_active_subscription(request.user)
    subscriptions = Subscription.objects.filter(user=request.user).select_related("plan")[:10]
    recent_payments = Payment.objects.filter(user=request.user).order_by("-created_at")[:5]
    unread_notifications = NotificationLog.objects.filter(
        user=request.user,
        status=NotificationLog.Status.QUEUED,
    ).count()

    wallet = WalletService.get_wallet(request.user)
    wallet_balance = wallet.balance if wallet else None

    return render(request, "example/dashboard.html", {
        "active_subscription": active_sub,
        "subscriptions": subscriptions,
        "recent_payments": recent_payments,
        "unread_notifications": unread_notifications,
        "wallet_balance": wallet_balance,
    })


# ─── Subscribe / Payment ─────────────────────────────────────────────────────

PAYMENT_METHODS = [
    {
        "id": "bank_transfer",
        "name": "Bank Transfer (VA)",
        "icon": "account_balance",
        "description": "Pay via Virtual Account (BCA, BNI, BRI, Mandiri, Permata)",
        "banks": ["bca", "bni", "bri", "permata"],
    },
    {
        "id": "echannel",
        "name": "Mandiri Bill Payment",
        "icon": "account_balance_wallet",
        "description": "Pay via Mandiri Bill (e-Channel)",
    },
    {
        "id": "qris",
        "name": "QRIS",
        "icon": "qr_code_2",
        "description": "Scan QR code with any QRIS-compatible app (GoPay, OVO, DANA, etc.)",
    },
    {
        "id": "gopay",
        "name": "GoPay",
        "icon": "smartphone",
        "description": "Pay directly from GoPay wallet",
    },
    {
        "id": "shopeepay",
        "name": "ShopeePay",
        "icon": "shopping_bag",
        "description": "Pay with ShopeePay wallet",
    },
    {
        "id": "credit_card",
        "name": "Credit/Debit Card",
        "icon": "credit_card",
        "description": "Pay with Visa, Mastercard, JCB, or Amex",
    },
]


@login_required
def subscribe(request, plan_slug):
    """Choose payment method and subscribe to a plan."""
    plan = get_object_or_404(Plan, slug=plan_slug, status=Plan.Status.ACTIVE)
    active_sub = SubscriptionService.get_active_subscription(request.user)

    if active_sub and active_sub.plan == plan:
        messages.info(request, "You already have an active subscription to this plan.")
        return redirect("example:dashboard")

    # Wallet info
    wallet = WalletService.get_wallet(request.user)
    wallet_balance = wallet.balance if wallet else None
    can_afford_plan = wallet.can_afford(plan.price) if wallet else False

    # Midtrans JS URL
    if settings.MIDTRANS_IS_PRODUCTION:
        midtrans_js_url = "https://api.midtrans.com/v2/assets/js/midtrans-new-3ds.min.js"
        midtrans_env = "production"
    else:
        midtrans_js_url = "https://api.sandbox.midtrans.com/v2/assets/js/midtrans-new-3ds.min.js"
        midtrans_env = "sandbox"

    return render(request, "example/subscribe.html", {
        "plan": plan,
        "payment_methods": PAYMENT_METHODS,
        "active_subscription": active_sub,
        "midtrans_client_key": settings.MIDTRANS_CLIENT_KEY,
        "midtrans_js_url": midtrans_js_url,
        "midtrans_environment": midtrans_env,
        "wallet_balance": wallet_balance,
        "can_afford_plan": can_afford_plan,
    })


@login_required
@require_POST
def process_subscription(request, plan_slug):
    """Process subscription creation with selected payment method."""
    plan = get_object_or_404(Plan, slug=plan_slug, status=Plan.Status.ACTIVE)
    payment_type = request.POST.get("payment_type", "")
    bank = request.POST.get("bank", "bca")
    token = request.POST.get("token", "")
    callback_url = request.build_absolute_uri("/example/payment/callback/")

    # Build customer details
    customer_details = {
        "first_name": request.user.first_name or request.user.username,
        "last_name": request.user.last_name or "",
        "email": request.user.email,
        "phone": request.POST.get("phone", ""),
    }

    # Handle wallet payment separately
    if payment_type == "wallet":
        wallet_service = WalletService()
        try:
            subscription = wallet_service.create_subscription_from_wallet(
                user=request.user,
                plan=plan,
                customer_details=customer_details,
            )
            messages.success(request, "Subscription activated! Paid from wallet balance.")
            return redirect("example:subscription_detail", sub_id=subscription.id)
        except ValueError as e:
            messages.error(request, str(e))
            return redirect("example:subscribe", plan_slug=plan_slug)

    service = SubscriptionService()

    # Metadata for payment-specific config
    metadata = {
        "bank": bank,
        "callback_url": callback_url,
    }

    try:
        subscription = service.create_subscription(
            user=request.user,
            plan=plan,
            payment_type=payment_type,
            token=token if payment_type == "credit_card" else None,
            gopay_account_id=token if payment_type == "gopay" else None,
            customer_details=customer_details,
            metadata=metadata,
        )

        # Get the latest payment
        payment = subscription.payments.order_by("-created_at").first()

        if payment:
            return redirect("example:payment_detail", payment_id=payment.id)
        else:
            messages.success(request, "Subscription created! Awaiting first billing cycle.")
            return redirect("example:subscription_detail", sub_id=subscription.id)

    except MidtransAPIError as e:
        messages.error(request, f"Payment error: {e.message}")
        return redirect("example:subscribe", plan_slug=plan_slug)


# ─── Payment Detail & Status ─────────────────────────────────────────────────


@login_required
def payment_detail(request, payment_id):
    """Show payment details with payment instructions based on method."""
    payment = get_object_or_404(Payment, id=payment_id, user=request.user)
    return render(request, "example/payment_detail.html", {
        "payment": payment,
        "details": payment.payment_details,
    })


@login_required
def payment_status_check(request, payment_id):
    """AJAX endpoint to check payment status from Midtrans."""
    payment = get_object_or_404(Payment, id=payment_id, user=request.user)
    service = SubscriptionService()
    try:
        status_data = service.client.get_transaction_status(payment.order_id)
        new_status = status_data.get("transaction_status", payment.status)
        fraud_status = status_data.get("fraud_status", "")
        payment_type = status_data.get("payment_type", "")
        # Use the full notification handler to update payment, subscription, and invoice
        if new_status != payment.status:
            service._handle_transaction_status(
                order_id=payment.order_id,
                transaction_status=new_status,
                fraud_status=fraud_status,
                payment_type=payment_type,
                payload=status_data,
            )
        return JsonResponse({
            "status": new_status,
            "fraud_status": fraud_status,
            "payment_type": payment_type,
        })
    except MidtransAPIError as e:
        return JsonResponse({"status": payment.status, "error": str(e)})


@login_required
def payment_history(request):
    """List all payments for the user."""
    payments = Payment.objects.filter(user=request.user).select_related(
        "subscription", "subscription__plan"
    ).order_by("-created_at")
    return render(request, "example/payment_history.html", {"payments": payments})


# ─── Subscription Management ─────────────────────────────────────────────────


@login_required
def subscription_detail(request, sub_id):
    """Show subscription details."""
    subscription = get_object_or_404(
        Subscription.objects.select_related("plan"),
        id=sub_id,
        user=request.user,
    )
    payments = subscription.payments.order_by("-created_at")[:10]
    invoices = subscription.invoices.order_by("-issue_date")[:10]
    return render(request, "example/subscription_detail.html", {
        "subscription": subscription,
        "payments": payments,
        "invoices": invoices,
    })


@login_required
@require_POST
def subscription_cancel(request, sub_id):
    """Cancel a subscription."""
    subscription = get_object_or_404(Subscription, id=sub_id, user=request.user)
    immediate = request.POST.get("immediate") == "true"
    reason = request.POST.get("reason", "")

    service = SubscriptionService()
    service.cancel_subscription(subscription, reason=reason, immediate=immediate)

    if immediate:
        messages.success(request, "Subscription cancelled immediately.")
    else:
        messages.success(request, "Subscription will be cancelled at the end of the current period.")
    return redirect("example:subscription_detail", sub_id=sub_id)


@login_required
@require_POST
def subscription_pause(request, sub_id):
    """Pause a subscription."""
    subscription = get_object_or_404(Subscription, id=sub_id, user=request.user)
    if subscription.status != Subscription.Status.ACTIVE:
        messages.error(request, "Only active subscriptions can be paused.")
        return redirect("example:subscription_detail", sub_id=sub_id)

    service = SubscriptionService()
    service.pause_subscription(subscription)
    messages.success(request, "Subscription paused.")
    return redirect("example:subscription_detail", sub_id=sub_id)


@login_required
@require_POST
def subscription_resume(request, sub_id):
    """Resume a paused subscription."""
    subscription = get_object_or_404(Subscription, id=sub_id, user=request.user)
    if subscription.status != Subscription.Status.PAUSED:
        messages.error(request, "Only paused subscriptions can be resumed.")
        return redirect("example:subscription_detail", sub_id=sub_id)

    service = SubscriptionService()
    service.resume_subscription(subscription)
    messages.success(request, "Subscription resumed.")
    return redirect("example:subscription_detail", sub_id=sub_id)


@login_required
def subscription_change_plan(request, sub_id):
    """Change subscription plan."""
    subscription = get_object_or_404(Subscription, id=sub_id, user=request.user)
    plans = Plan.objects.filter(status=Plan.Status.ACTIVE).exclude(id=subscription.plan_id)

    if request.method == "POST":
        new_plan_id = request.POST.get("plan_id")
        new_plan = get_object_or_404(Plan, id=new_plan_id, status=Plan.Status.ACTIVE)

        service = SubscriptionService()
        try:
            service.change_plan(subscription, new_plan, immediate=True)
            messages.success(request, f"Plan changed to {new_plan.name}.")
            return redirect("example:subscription_detail", sub_id=sub_id)
        except MidtransAPIError as e:
            messages.error(request, f"Failed to change plan: {e.message}")

    return render(request, "example/change_plan.html", {
        "subscription": subscription,
        "plans": plans,
    })


# ─── Invoices ─────────────────────────────────────────────────────────────────


@login_required
def invoice_list(request):
    """List all invoices for the user."""
    invoices = Invoice.objects.filter(user=request.user).select_related(
        "subscription", "subscription__plan", "payment"
    ).prefetch_related("items").order_by("-issue_date")
    return render(request, "example/invoice_list.html", {"invoices": invoices})


@login_required
def invoice_detail(request, invoice_id):
    """Show invoice detail."""
    invoice = get_object_or_404(
        Invoice.objects.select_related("subscription", "subscription__plan", "payment").prefetch_related("items"),
        id=invoice_id,
        user=request.user,
    )
    return render(request, "example/invoice_detail.html", {"invoice": invoice, "items": invoice.items.all()})


# ─── Notifications ────────────────────────────────────────────────────────────


@login_required
def notification_list(request):
    """List notifications for the user."""
    notifications = NotificationLog.objects.filter(
        user=request.user
    ).order_by("-created_at")[:50]
    return render(request, "example/notification_list.html", {
        "notifications": notifications,
    })


@login_required
@require_POST
def notification_mark_read(request, notification_id):
    """Mark a notification as read."""
    notification = get_object_or_404(NotificationLog, id=notification_id, user=request.user)
    notification.status = NotificationLog.Status.SENT
    notification.sent_at = timezone.now()
    notification.save(update_fields=["status", "sent_at", "updated_at"])
    return JsonResponse({"status": "ok"})


# ─── Payment Callback ────────────────────────────────────────────────────────


def payment_callback(request):
    """Callback URL for e-wallet payments (GoPay, ShopeePay)."""
    order_id = request.GET.get("order_id", "")
    transaction_status = request.GET.get("transaction_status", "")

    if order_id and request.user.is_authenticated:
        try:
            payment = Payment.objects.get(order_id=order_id, user=request.user)
            return redirect("example:payment_detail", payment_id=payment.id)
        except Payment.DoesNotExist:
            pass

    messages.info(request, f"Payment status: {transaction_status}")
    return redirect("example:dashboard")


# ─── Webhook Test Simulator ──────────────────────────────────────────────────


@login_required
def webhook_simulator(request):
    """Simulate Midtrans webhook notifications for testing."""
    if not request.user.is_staff:
        messages.error(request, "Staff access required.")
        return redirect("example:dashboard")

    payments = Payment.objects.filter(status=Payment.Status.PENDING).order_by("-created_at")[:20]
    webhook_logs = WebhookLog.objects.order_by("-created_at")[:20]

    return render(request, "example/webhook_simulator.html", {
        "payments": payments,
        "webhook_logs": webhook_logs,
        "webhook_url": request.build_absolute_uri("/api/subscriptions/webhook/notification/"),
    })


@login_required
@require_POST
def webhook_simulate_payment(request):
    """Simulate a webhook notification for a payment."""
    if not request.user.is_staff:
        return JsonResponse({"error": "Staff access required"}, status=403)

    order_id = request.POST.get("order_id", "").strip()
    simulate_status = request.POST.get("transaction_status", "settlement")
    gross_amount_input = request.POST.get("gross_amount", "")
    payment_type_input = request.POST.get("payment_type", "bank_transfer")

    if not order_id:
        return JsonResponse({"success": False, "message": "Order ID is required"}, status=400)

    try:
        payment = Payment.objects.get(order_id=order_id)
    except Payment.DoesNotExist:
        return JsonResponse({"success": False, "message": f"Payment with order_id '{order_id}' not found"}, status=404)

    # Build a fake notification payload
    gross_amount = gross_amount_input or str(int(payment.gross_amount)) + ".00"
    if "." not in gross_amount:
        gross_amount += ".00"
    status_code_map = {
        "settlement": "200",
        "capture": "200",
        "pending": "201",
        "deny": "202",
        "cancel": "202",
        "expire": "202",
    }
    status_code = status_code_map.get(simulate_status, "200")

    # Generate valid signature
    server_key = settings.MIDTRANS_SERVER_KEY
    raw = payment.order_id + status_code + gross_amount + server_key
    signature = hashlib.sha512(raw.encode()).hexdigest()

    payload = {
        "transaction_id": f"sim-{uuid.uuid4().hex[:12]}",
        "order_id": payment.order_id,
        "transaction_status": simulate_status,
        "status_code": status_code,
        "gross_amount": gross_amount,
        "payment_type": payment_type_input or payment.payment_type,
        "fraud_status": "accept",
        "signature_key": signature,
        "transaction_time": timezone.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    # Process via the service
    service = SubscriptionService()
    try:
        webhook_log = service.process_notification(
            payload=payload,
            ip_address="127.0.0.1",
        )

        return JsonResponse({
            "success": True,
            "message": f"Webhook processed. Payment status: {Payment.objects.get(id=payment.id).status}",
            "response": {
                "webhook_log_id": str(webhook_log.id),
                "webhook_status": webhook_log.status,
                "payment_status": Payment.objects.get(id=payment.id).status,
            },
        })
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


# ─── API Info Page ────────────────────────────────────────────────────────────


def api_info(request):
    """Show API endpoints documentation and callback URL information."""
    webhook_url = request.build_absolute_uri("/api/subscriptions/webhook/notification/")
    base_url = request.build_absolute_uri("/").rstrip("/")

    endpoints = [
        {"method": "GET", "url": "/api/subscriptions/plans/", "desc": "List all active plans"},
        {"method": "GET", "url": "/api/subscriptions/plans/{id}/", "desc": "Plan detail"},
        {"method": "GET", "url": "/api/subscriptions/subscriptions/", "desc": "List user subscriptions"},
        {"method": "POST", "url": "/api/subscriptions/subscriptions/", "desc": "Create subscription"},
        {"method": "POST", "url": "/api/subscriptions/subscriptions/{id}/cancel/", "desc": "Cancel subscription"},
        {"method": "POST", "url": "/api/subscriptions/subscriptions/{id}/pause/", "desc": "Pause subscription"},
        {"method": "POST", "url": "/api/subscriptions/subscriptions/{id}/resume/", "desc": "Resume subscription"},
        {"method": "GET", "url": "/api/subscriptions/payments/", "desc": "List payments"},
        {"method": "GET", "url": "/api/subscriptions/payments/{id}/", "desc": "Payment detail"},
        {"method": "GET", "url": "/api/subscriptions/invoices/", "desc": "List invoices"},
        {"method": "POST", "url": "/api/subscriptions/webhook/notification/", "desc": "Midtrans webhook endpoint"},
    ]

    return render(request, "example/api_info.html", {
        "webhook_url": webhook_url,
        "base_url": base_url,
        "endpoints": endpoints,
        "midtrans_client_key": settings.MIDTRANS_CLIENT_KEY,
        "is_production": settings.MIDTRANS_IS_PRODUCTION,
    })


# ─── Wallet ──────────────────────────────────────────────────────────────────


@login_required
def wallet_dashboard(request):
    """Wallet dashboard showing balance and transaction history."""
    wallet = WalletService.get_or_create_wallet(request.user)
    transactions = wallet.transactions.order_by("-created_at")[:50]
    recent_topups = TopUp.objects.filter(user=request.user).order_by("-created_at")[:10]

    return render(request, "example/wallet.html", {
        "wallet": wallet,
        "transactions": transactions,
        "recent_topups": recent_topups,
    })


@login_required
def wallet_topup(request):
    """Choose amount and payment method for wallet top-up."""
    wallet = WalletService.get_or_create_wallet(request.user)

    topup_methods = [
        {
            "id": "bank_transfer",
            "name": "Bank Transfer (VA)",
            "icon": "account_balance",
            "banks": ["bca", "bni", "bri", "permata"],
        },
        {
            "id": "echannel",
            "name": "Mandiri Bill Payment",
            "icon": "account_balance_wallet",
        },
        {
            "id": "qris",
            "name": "QRIS",
            "icon": "qr_code_2",
        },
        {
            "id": "gopay",
            "name": "GoPay",
            "icon": "smartphone",
        },
        {
            "id": "shopeepay",
            "name": "ShopeePay",
            "icon": "shopping_bag",
        },
    ]

    return render(request, "example/topup.html", {
        "wallet": wallet,
        "topup_methods": topup_methods,
    })


@login_required
@require_POST
def process_topup(request):
    """Process wallet top-up request."""
    amount_str = request.POST.get("amount", "0")
    try:
        amount = Decimal(amount_str.replace(",", "").replace(".", ""))
    except Exception:
        messages.error(request, "Invalid amount.")
        return redirect("example:wallet_topup")

    if amount < 10000:
        messages.error(request, "Minimum top-up is Rp 10,000.")
        return redirect("example:wallet_topup")

    payment_type = request.POST.get("payment_type", "bank_transfer")
    bank = request.POST.get("bank", "bca")
    callback_url = request.build_absolute_uri("/example/payment/callback/")
    customer_details = {
        "first_name": request.user.first_name or request.user.username,
        "last_name": request.user.last_name or "",
        "email": request.user.email,
    }

    wallet_service = WalletService()
    try:
        topup = wallet_service.create_topup(
            user=request.user,
            amount=amount,
            payment_type=payment_type,
            bank=bank,
            callback_url=callback_url,
            customer_details=customer_details,
        )
        return redirect("example:topup_detail", topup_id=topup.id)
    except MidtransAPIError as e:
        messages.error(request, f"Payment error: {e.message}")
        return redirect("example:wallet_topup")


@login_required
def topup_detail(request, topup_id):
    """Show top-up payment instructions."""
    topup = get_object_or_404(TopUp, id=topup_id, user=request.user)
    return render(request, "example/topup_payment.html", {
        "topup": topup,
        "details": topup.payment_details,
    })


@login_required
def topup_status_check(request, topup_id):
    """AJAX endpoint to check top-up payment status."""
    topup = get_object_or_404(TopUp, id=topup_id, user=request.user)
    service = SubscriptionService()
    try:
        status_data = service.client.get_transaction_status(topup.order_id)
        new_status = status_data.get("transaction_status", "")
        fraud_status = status_data.get("fraud_status", "accept")
        if new_status in ("settlement", "capture") and topup.status != TopUp.Status.SUCCESS:
            # Let _handle_topup_notification manage status + wallet credit
            wallet_service = WalletService()
            wallet_service._handle_topup_notification(
                topup.order_id, new_status, fraud_status, status_data
            )
            topup.refresh_from_db()
        return JsonResponse({"status": topup.status})
    except MidtransAPIError as e:
        return JsonResponse({"status": topup.status, "error": str(e)})
