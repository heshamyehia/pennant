"""Turning a cart into money.

This module adds up what's in the cart and works out the tax. It knows nothing
about payment or how the order is stored — it just does the arithmetic, in whole
cents, so the numbers are exact.
"""

from __future__ import annotations

from shopcart.discounts import bulk_unit_price
from shopcart.models import Cart, CartItem

# Flat sales-tax rate applied to the subtotal, expressed in basis points
# (825 = 8.25%). Kept as an int so the math stays in exact cents.
TAX_RATE_BPS = 825


def line_total(item: CartItem) -> int:
    """Price of a single cart line, in cents (after any bulk discount)."""
    unit_price = bulk_unit_price(item.product.price_cents, item.quantity)
    return unit_price * item.quantity


def subtotal(cart: Cart) -> int:
    """Sum of every line in the cart, in cents (before tax)."""
    return sum(line_total(item) for item in cart.items)


def tax(amount_cents: int) -> int:
    """Sales tax on ``amount_cents``, rounded to the nearest cent."""
    return (amount_cents * TAX_RATE_BPS + 5_000) // 10_000


def price_cart(cart: Cart) -> dict[str, int]:
    """Price the whole cart.

    Returns the money breakdown the checkout step turns into an order:
    ``subtotal``, ``tax`` on that subtotal, and the ``total`` the customer pays.
    """
    sub = subtotal(cart)
    tax_cents = tax(sub)
    return {
        "subtotal": sub,
        "tax": tax_cents,
        "total": sub + tax_cents,
    }
