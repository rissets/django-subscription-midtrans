# Django Subscription Midtrans

A comprehensive, plug-and-play Django package for subscription management with **Midtrans Core API** payment gateway integration. Features Django REST Framework API, Django Unfold admin UI, Celery task scheduling, and full notification/invoice management.

> **Important**: This package uses the **Midtrans Core API** (direct charge), NOT Snap. All payment processing is done server-side through `/v2/charge`, `/v1/subscriptions`, and `/v1/invoices` endpoints.

---

## Features

- **Subscription Plans** — Configurable plans with interval billing, trial periods, max cycles
- **Multiple Payment Types** — Credit card, bank transfer (BCA/BNI/BRI/Mandiri/Permata), GoPay, ShopeePay, QRIS, e-channel (Mandiri Bill)
- **Automatic Billing** — Celery Beat tasks handle recurring charges, retries, and expiration
- **Invoice Management** — Auto-generated invoices with line items, PDF-ready
- **Webhook Processing** — Secure Midtrans notification handling with signature verification
- **Django Unfold Admin** — Rich admin interface with actions, filters, status badges
- **Notification System** — Email/webhook/in-app notification logging
- **Middleware** — Path-based subscription access control
- **Signals** — Django signals for all subscription lifecycle events
- **Fully Customizable** — Override settings, extend models, plug your own logic

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Django Admin (Unfold)                   │
├─────────────────────────────────────────────────────────────┤
│                    REST API (DRF ViewSets)                   │
├─────────────────────────────────────────────────────────────┤
│                   Service Layer (Business Logic)             │
├─────────────┬───────────────┬───────────────────────────────┤
│  Models     │  Midtrans     │  Celery Tasks                 │
│  (ORM)      │  Client       │  (Beat Scheduler)             │
├─────────────┴───────────────┴───────────────────────────────┤
│              Midtrans Core API (v2/charge, v1/subscriptions) │
└─────────────────────────────────────────────────────────────┘
```

---

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Create `.env` file:

```env
SECRET_KEY=your-django-secret-key
DEBUG=True

# Midtrans Credentials
MIDTRANS_SERVER_KEY=SB-Mid-server-xxxxx
MIDTRANS_CLIENT_KEY=SB-Mid-client-xxxxx
MIDTRANS_MERCHANT_ID=G123456789
MIDTRANS_IS_PRODUCTION=False

# Redis (for Celery)
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### 3. Add to INSTALLED_APPS

The apps are already configured in `config/settings.py`. If integrating into an existing project, ensure these apps are in order:

```python
INSTALLED_APPS = [
    "unfold",
    "unfold.contrib.filters",
    "django.contrib.admin",
    # ... other django apps
    "rest_framework",
    "django_celery_beat",
    "subscriptions",
]
```

### 4. Run Migrations

```bash
python manage.py migrate
```

### 5. Set Up Periodic Tasks

```bash
python manage.py setup_periodic_tasks
```

### 6. Seed Sample Plans (Optional)

```bash
python manage.py seed_plans
```

### 7. Start Services

```bash
# Django server
python manage.py runserver

# Celery worker
celery -A config worker -l info

# Celery beat scheduler
celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

---

## API Endpoints

### Plans (Public)

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/subscriptions/plans/` | List all active plans |
| GET | `/api/subscriptions/plans/{slug}/` | Get plan details |

### Subscriptions (Authenticated)

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/subscriptions/subscriptions/` | List user's subscriptions |
| POST | `/api/subscriptions/subscriptions/` | Create subscription |
| GET | `/api/subscriptions/subscriptions/{id}/` | Get subscription detail |
| POST | `/api/subscriptions/subscriptions/{id}/cancel/` | Cancel subscription |
| POST | `/api/subscriptions/subscriptions/{id}/pause/` | Pause subscription |
| POST | `/api/subscriptions/subscriptions/{id}/resume/` | Resume subscription |
| POST | `/api/subscriptions/subscriptions/{id}/change_plan/` | Change plan |
| POST | `/api/subscriptions/subscriptions/{id}/sync/` | Sync with Midtrans |
| GET | `/api/subscriptions/subscriptions/active/` | Get active subscription |

### Payments (Authenticated)

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/subscriptions/payments/` | List user's payments |
| GET | `/api/subscriptions/payments/{id}/` | Get payment detail |
| POST | `/api/subscriptions/payments/{id}/charge/` | Create charge |
| POST | `/api/subscriptions/payments/{id}/refund/` | Refund payment |
| POST | `/api/subscriptions/payments/{id}/check_status/` | Check Midtrans status |

### Invoices (Authenticated)

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/subscriptions/invoices/` | List user's invoices |
| GET | `/api/subscriptions/invoices/{id}/` | Get invoice detail |

### Webhook (Public, No Auth)

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/subscriptions/webhook/notification/` | Midtrans notification handler |

### Notifications (Authenticated)

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/subscriptions/notifications/` | List notifications |
| GET | `/api/subscriptions/notifications/unread/` | Get unread notifications |
| POST | `/api/subscriptions/notifications/{id}/mark_read/` | Mark as read |

---

## API Usage Examples

### Create Subscription (Bank Transfer)

```bash
curl -X POST http://localhost:8000/api/subscriptions/subscriptions/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "plan_slug": "pro-monthly",
    "payment_type": "bank_transfer",
    "payment_params": {
      "bank": "bca"
    }
  }'
```

### Create Subscription (GoPay)

```bash
curl -X POST http://localhost:8000/api/subscriptions/subscriptions/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "plan_slug": "basic-monthly",
    "payment_type": "gopay",
    "payment_params": {
      "callback_url": "https://myapp.com/gopay-callback"
    }
  }'
```

### Create Subscription (Credit Card - Native Midtrans)

```bash
curl -X POST http://localhost:8000/api/subscriptions/subscriptions/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "plan_slug": "pro-monthly",
    "payment_type": "credit_card",
    "payment_params": {
      "card_token": "tok_xxx"
    }
  }'
```

### Cancel Subscription

```bash
curl -X POST http://localhost:8000/api/subscriptions/subscriptions/<uuid>/cancel/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"reason": "Too expensive", "immediate": false}'
```

---

## Configuration

All settings are in `SUBSCRIPTION_SETTINGS`:

```python
SUBSCRIPTION_SETTINGS = {
    "GRACE_PERIOD_DAYS": 3,            # Days after expiry to keep access
    "AUTO_RETRY_FAILED_PAYMENTS": True, # Auto-retry failed charges
    "MAX_RETRY_ATTEMPTS": 3,           # Max retries before giving up
    "INVOICE_NUMBER_PREFIX": "INV",    # Invoice number prefix
    "PAYMENT_EXPIRY_MINUTES": 60,      # Payment token expiry
    "EXPIRY_REMINDER_DAYS": [7, 3, 1], # Send reminder N days before expiry
    "PROTECTED_PATHS": [],             # Paths requiring active subscription
    "SUBSCRIPTION_REQUIRED_REDIRECT": "/pricing/",
}
```

---

## Subscription Lifecycle

```
  ┌──────────┐
  │ PENDING  │──── payment success ────► ACTIVE
  └──────────┘                              │
       │                                    │
  payment expired                      period ends
       │                                    │
       ▼                                    ▼
  ┌──────────┐                        ┌──────────┐
  │ EXPIRED  │◄── grace period over ──│ PAST_DUE │
  └──────────┘                        └──────────┘
                                           │
                                      retry success
                                           │
                                           ▼
                                      ┌──────────┐
                                      │  ACTIVE  │
                                      └──────────┘

  ACTIVE ──── user cancels ────► CANCELLED
  ACTIVE ──── user pauses  ────► PAUSED ──── resume ────► ACTIVE
  ACTIVE ──── trial start  ────► TRIALING ── trial ends ─► ACTIVE
```

---

## Payment Types & Midtrans Core API

### Supported Payment Methods

| Type | Method | API Endpoint |
|------|--------|-------------|
| `credit_card` | Credit/Debit Card | `POST /v2/charge` + `/v1/subscriptions` |
| `bank_transfer` | BCA/BNI/BRI/Permata VA | `POST /v2/charge` |
| `echannel` | Mandiri Bill | `POST /v2/charge` |
| `gopay` | GoPay | `POST /v2/charge` + `/v1/subscriptions` |
| `shopeepay` | ShopeePay | `POST /v2/charge` |
| `qris` | QRIS | `POST /v2/charge` |

### Two Subscription Modes

1. **Native Midtrans Subscription** (credit_card, gopay): Uses `/v1/subscriptions` for automatic recurring billing managed by Midtrans.
2. **Manual Charge Subscription** (bank_transfer, qris, etc.): Each billing cycle creates a new charge via `/v2/charge`, managed by Celery Beat.

---

## Webhook Setup

### Midtrans Dashboard Configuration

1. Go to **Settings → Configuration** in Midtrans Dashboard
2. Set **Payment Notification URL** to: `https://yourdomain.com/api/subscriptions/webhook/notification/`
3. Enable notifications for all transaction statuses

### Signature Verification

All webhooks are verified using SHA-512:
```
SHA512(order_id + status_code + gross_amount + server_key)
```

Duplicate notifications are automatically detected and skipped.

---

## Celery Tasks

| Task | Schedule | Description |
|------|----------|-------------|
| `process_due_subscriptions` | Every 1 hour | Charge due subscriptions |
| `process_expired_subscriptions` | Every 6 hours | Cancel end-of-period subs |
| `process_past_due_expiration` | Every 12 hours | Expire past grace period |
| `retry_failed_payments` | Every 4 hours | Retry failed charges |
| `mark_overdue_invoices` | Daily 1:00 AM | Mark overdue invoices |
| `send_expiry_reminders` | Daily 9:00 AM | Send expiry reminders |
| `sync_midtrans_subscriptions` | Every 6 hours | Sync native sub status |
| `send_pending_email_notifications` | Every 5 minutes | Process email queue |

---

## Django Signals

Connect to subscription lifecycle events:

```python
from subscriptions.signals import (
    subscription_created,
    subscription_activated,
    subscription_cancelled,
    payment_success,
    payment_failed,
    invoice_created,
    webhook_received,
)

@receiver(subscription_activated)
def on_subscription_activated(sender, subscription, **kwargs):
    # Grant access to premium features
    grant_premium_access(subscription.user)

@receiver(payment_success)
def on_payment_success(sender, payment, **kwargs):
    # Send receipt email
    send_receipt(payment.user, payment)

@receiver(payment_failed)
def on_payment_failed(sender, payment, **kwargs):
    # Notify user of failed payment
    send_payment_failed_email(payment.user)
```

### Available Signals

- `subscription_created`, `subscription_activated`, `subscription_cancelled`
- `subscription_paused`, `subscription_resumed`, `subscription_expired`
- `subscription_renewed`, `subscription_plan_changed`
- `payment_created`, `payment_success`, `payment_failed`, `payment_refunded`
- `invoice_created`, `invoice_paid`, `invoice_overdue`, `invoice_voided`
- `webhook_received`, `webhook_processed`

---

## Admin Dashboard

The Django Unfold admin provides:

- **Plan Management** — Create/edit plans, activate/deactivate, view subscriber counts
- **Subscription Management** — View all subscriptions with status badges, pause/resume/cancel actions, sync from Midtrans
- **Payment Tracking** — View payments with fraud status, check/cancel/expire from admin
- **Invoice Management** — View invoices with line items, mark paid, void
- **Webhook Logs** — Read-only log of all Midtrans notifications with processing status
- **Notification Logs** — Track all sent notifications, resend failed ones

Access at: `http://localhost:8000/admin/`

---

## Middleware

Enable subscription-based path protection:

```python
# settings.py
MIDDLEWARE = [
    # ...
    "subscriptions.middleware.SubscriptionAccessMiddleware",
]

SUBSCRIPTION_SETTINGS = {
    "PROTECTED_PATHS": ["/api/premium/", "/dashboard/"],
    "SUBSCRIPTION_REQUIRED_REDIRECT": "/pricing/",
}
```

- Staff users bypass the check
- API requests get JSON 403 response
- HTML requests get redirected to pricing page

---

## Customization

### Extend Models

```python
from subscriptions.models import Subscription

class CustomSubscription(Subscription):
    class Meta:
        proxy = True

    def custom_method(self):
        pass
```

### Override Service

```python
from subscriptions.services import SubscriptionService

class MySubscriptionService(SubscriptionService):
    def activate_subscription(self, subscription):
        super().activate_subscription(subscription)
        # Your custom logic
        send_welcome_package(subscription.user)
```

### Custom Celery Tasks

```python
from subscriptions.signals import subscription_activated

@receiver(subscription_activated)
def my_custom_handler(sender, subscription, **kwargs):
    # Trigger your own task
    my_custom_task.delay(subscription.id)
```

---

## Testing

```bash
python manage.py test subscriptions
```

For sandbox testing, use Midtrans test credentials:

- **Server Key**: `SB-Mid-server-BXWnUrKezhlFn07hHhuWS8PG`
- **Client Key**: `SB-Mid-client-3h32F9TaL8K3sQV4`
- **BCA VA Test**: Any amount, use VA number from response
- **Credit Card Test**: `4811 1111 1111 1114`, exp `01/25`, CVV `123`

---

## Project Structure

```
├── config/
│   ├── __init__.py          # Celery app import
│   ├── celery.py            # Celery configuration
│   ├── settings.py          # Django settings
│   ├── urls.py              # Root URL config
│   └── wsgi.py              # WSGI entry
├── subscriptions/
│   ├── __init__.py
│   ├── admin.py             # Django Unfold admin
│   ├── apps.py              # App config
│   ├── client.py            # Midtrans Core API client
│   ├── middleware.py         # Subscription access middleware
│   ├── models.py            # Database models
│   ├── serializers.py       # DRF serializers
│   ├── services.py          # Business logic service
│   ├── signals.py           # Django signals
│   ├── tasks.py             # Celery tasks
│   ├── urls.py              # API URL routing
│   ├── views.py             # DRF viewsets
│   ├── management/
│   │   └── commands/
│   │       ├── seed_plans.py
│   │       └── setup_periodic_tasks.py
│   └── tests/
│       ├── factories.py
│       ├── test_client.py
│       ├── test_middleware.py
│       ├── test_models.py
│       ├── test_services.py
│       └── test_views.py
├── manage.py
├── requirements.txt
└── .env
```

---

## License

MIT
