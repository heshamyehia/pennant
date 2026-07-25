"""Operations on the cart itself: putting things in and taking them out.

These functions are the only place the cart's item list is modified, so the
rules ("adding the same product twice just bumps the quantity") live in exactly
one spot.
"""

from __future__ import annotations

from shopcart.models import Cart, CartItem, Product


def add_item(cart: Cart, product: Product, quantity: int = 1) -> None:
    """Add ``quantity`` of ``product`` to the cart.

    If the product is already in the cart, its quantity is increased instead of
    adding a duplicate line.
    """
    if quantity <= 0:
        raise ValueError("quantity must be positive")

    for index, item in enumerate(cart.items):
        if item.product.sku == product.sku:
            cart.items[index] = CartItem(product, item.quantity + quantity)
            return

    cart.items.append(CartItem(product, quantity))


def remove_item(cart: Cart, sku: str) -> None:
    """Remove the line for ``sku`` from the cart entirely, if present."""
    cart.items = [item for item in cart.items if item.product.sku != sku]


def item_count(cart: Cart) -> int:
    """Total number of physical units in the cart."""
    return sum(item.quantity for item in cart.items)
