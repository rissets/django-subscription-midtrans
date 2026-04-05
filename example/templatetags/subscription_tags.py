from django import template
from django.utils.safestring import mark_safe
import json

register = template.Library()


@register.filter
def jsonify(value):
    """Convert a Python dict to a pretty JSON string for template display."""
    if isinstance(value, dict):
        return mark_safe(json.dumps(value, indent=2, default=str))
    return value


@register.filter
def currency_idr(value):
    """Format a number as IDR currency."""
    try:
        amount = int(float(value))
        return f"Rp {amount:,.0f}"
    except (ValueError, TypeError):
        return value


@register.filter
def status_badge_class(status):
    """Return CSS class for status badge."""
    mapping = {
        "active": "bg-green-100 text-green-800",
        "trialing": "bg-blue-100 text-blue-800",
        "pending": "bg-yellow-100 text-yellow-800",
        "past_due": "bg-orange-100 text-orange-800",
        "paused": "bg-gray-100 text-gray-800",
        "cancelled": "bg-red-100 text-red-800",
        "expired": "bg-red-100 text-red-800",
        "settlement": "bg-green-100 text-green-800",
        "capture": "bg-green-100 text-green-800",
        "deny": "bg-red-100 text-red-800",
        "cancel": "bg-red-100 text-red-800",
        "expire": "bg-red-100 text-red-800",
        "refund": "bg-purple-100 text-purple-800",
        "failure": "bg-red-100 text-red-800",
        "paid": "bg-green-100 text-green-800",
        "issued": "bg-blue-100 text-blue-800",
        "draft": "bg-gray-100 text-gray-800",
        "overdue": "bg-orange-100 text-orange-800",
        "void": "bg-red-100 text-red-800",
    }
    return mapping.get(status, "bg-gray-100 text-gray-800")
