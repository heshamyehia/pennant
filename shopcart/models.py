"""The data the whole app passes around.

These are plain, frozen dataclasses — a Product you can buy, a line in the cart,
the cart itself, and the finished Order. Everything is priced in **integer
cents** so there are never rounding surprises from floating-point money.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Product:
    """Something in the catalog that a customer can buy."""

    sku: str
    name: str
    price_cents: int


@dataclass(frozen=True)
class CartItem:
    """One product in the cart, together with how many were added."""

    product: Product
    quantity: int


@dataclass
class Cart:
    """A customer's basket: an ordered list of items they intend to buy."""

    items: list[CartItem] = field(default_factory=list)


@dataclass(frozen=True)
class OrderLine:
    """A priced line on the final receipt (name, quantity, and line total)."""

    name: str
    quantity: int
    line_total_cents: int


@dataclass(frozen=True)
class Order:
    """A completed purchase — the receipt.

    Every money field is in cents. ``total_cents`` is what the customer actually
    paid: subtotal + tax.
    """

    lines: tuple[OrderLine, ...]
    subtotal_cents: int
    tax_cents: int
    total_cents: int
    paid: bool
