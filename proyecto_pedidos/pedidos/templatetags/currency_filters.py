from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()


@register.filter
def cop(value):
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return value

    formatted = f"{amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"COP ${formatted}"
