"""URL configuration for the example app."""
from django.urls import path
from . import views

app_name = "example"

urlpatterns = [
    # Public
    path("", views.landing_page, name="landing"),
    path("api-info/", views.api_info, name="api_info"),

    # Auth
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Dashboard
    path("dashboard/", views.dashboard, name="dashboard"),

    # Subscribe
    path("subscribe/<slug:plan_slug>/", views.subscribe, name="subscribe"),
    path("subscribe/<slug:plan_slug>/process/", views.process_subscription, name="process_subscription"),

    # Payments
    path("payments/", views.payment_history, name="payment_history"),
    path("payment/<uuid:payment_id>/", views.payment_detail, name="payment_detail"),
    path("payment/<uuid:payment_id>/check/", views.payment_status_check, name="payment_status_check"),
    path("payment/callback/", views.payment_callback, name="payment_callback"),

    # Subscription management
    path("subscription/<uuid:sub_id>/", views.subscription_detail, name="subscription_detail"),
    path("subscription/<uuid:sub_id>/cancel/", views.subscription_cancel, name="subscription_cancel"),
    path("subscription/<uuid:sub_id>/pause/", views.subscription_pause, name="subscription_pause"),
    path("subscription/<uuid:sub_id>/resume/", views.subscription_resume, name="subscription_resume"),
    path("subscription/<uuid:sub_id>/change-plan/", views.subscription_change_plan, name="subscription_change_plan"),

    # Invoices
    path("invoices/", views.invoice_list, name="invoice_list"),
    path("invoice/<uuid:invoice_id>/", views.invoice_detail, name="invoice_detail"),

    # Notifications
    path("notifications/", views.notification_list, name="notification_list"),
    path("notification/<uuid:notification_id>/read/", views.notification_mark_read, name="notification_mark_read"),

    # Webhook simulator (staff only)
    path("webhook-simulator/", views.webhook_simulator, name="webhook_simulator"),
    path("webhook-simulator/simulate/", views.webhook_simulate_payment, name="webhook_simulate_payment"),

    # Wallet
    path("wallet/", views.wallet_dashboard, name="wallet_dashboard"),
    path("wallet/topup/", views.wallet_topup, name="wallet_topup"),
    path("wallet/topup/process/", views.process_topup, name="process_topup"),
    path("wallet/topup/<uuid:topup_id>/", views.topup_detail, name="topup_detail"),
    path("wallet/topup/<uuid:topup_id>/check/", views.topup_status_check, name="topup_status_check"),
]
