"""Tests for bulk (quantity-break) pricing."""

from shopcart.cart import add_item
from shopcart.checkout import checkout
from shopcart.discounts import BULK_QUANTITY, bulk_unit_price
from shopcart.models import Cart, Product
from shopcart.pricing import line_total

TSHIRT = Product(sku="TSHIRT", name="Cotton T-Shirt", price_cents=1999)


def test_no_discount_below_threshold():
    assert bulk_unit_price(1999, BULK_QUANTITY - 1) == 1999


def test_bulk_discount_at_threshold():
    # 10% off 1999 = 199.9 -> 200; unit price becomes 1799
    assert bulk_unit_price(1999, BULK_QUANTITY) == 1799


def test_line_total_applies_bulk_price():
    # 3 shirts at the discounted 1799 each = 5397
    assert line_total(_item(TSHIRT, 3)) == 5397
    # 2 shirts stay at full price = 3998
    assert line_total(_item(TSHIRT, 2)) == 3998


def test_checkout_reflects_bulk_discount():
    cart = Cart()
    add_item(cart, TSHIRT, 3)
    order = checkout(cart, "card")
    assert order.subtotal_cents == 5397
    assert order.paid is True


def _item(product: Product, quantity: int):
    from shopcart.models import CartItem

    return CartItem(product=product, quantity=quantity)
