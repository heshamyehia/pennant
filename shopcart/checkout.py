"""Checkout: turn a full cart into a paid order.

This is the step that ties everything together. It asks *pricing* what the cart
costs, asks *payment* to charge that amount, and only then builds the finished
*order*. Because every layer above (the CLI, and any future web API) goes through
this one function, ``checkout`` is the clearest single view of how a purchase
actually flows through the app.
"""

from __future__ import annotations

from shopcart.models import Cart, Order, OrderLine
from shopcart.payment import charge
from shopcart.pricing import line_total, price_cart


def _build_lines(cart: Cart) -> tuple[OrderLine, ...]:
    """Turn cart items into priced receipt lines."""
    return tuple(
        OrderLine(
            name=item.product.name,
            quantity=item.quantity,
            line_total_cents=line_total(item),
        )
        for item in cart.items
    )


def checkout(cart: Cart, payment_method: str) -> Order:
    """Price the cart, take payment, and return the finished order.

    Raises ``ValueError`` on an empty cart. If the payment is declined the order
    is still returned so the caller can see the breakdown, but ``paid`` is False.
    """
    if not cart.items:
        raise ValueError("cannot check out an empty cart")

    money = price_cart(cart)
    payment = charge(money["total"], payment_method)

    return Order(
        lines=_build_lines(cart),
        subtotal_cents=money["subtotal"],
        tax_cents=money["tax"],
        total_cents=money["total"],
        paid=payment.approved,
    )
