"""End-to-end tests for the cart -> pricing -> checkout flow."""

import pytest

from shopcart.cart import add_item, item_count, remove_item
from shopcart.catalog import Catalog
from shopcart.checkout import checkout
from shopcart.models import Cart, Product
from shopcart.pricing import subtotal, tax

TSHIRT = Product(sku="TSHIRT", name="Cotton T-Shirt", price_cents=1999)
MUG = Product(sku="MUG", name="Ceramic Mug", price_cents=1250)


def _catalog() -> Catalog:
    return Catalog({"TSHIRT": TSHIRT, "MUG": MUG})


def test_adding_same_product_bumps_quantity():
    cart = Cart()
    add_item(cart, TSHIRT, 1)
    add_item(cart, TSHIRT, 2)
    assert len(cart.items) == 1
    assert item_count(cart) == 3


def test_remove_item():
    cart = Cart()
    add_item(cart, TSHIRT)
    add_item(cart, MUG)
    remove_item(cart, "TSHIRT")
    assert [i.product.sku for i in cart.items] == ["MUG"]


def test_subtotal_and_tax():
    cart = Cart()
    add_item(cart, TSHIRT, 2)  # 3998
    add_item(cart, MUG, 1)  # 1250
    assert subtotal(cart) == 5248
    assert tax(5248) == 433  # 8.25% of 5248, rounded


def test_catalog_lookup():
    assert _catalog().get_product("MUG") == MUG
    assert _catalog().get_product("NOPE") is None


def test_checkout_produces_paid_order():
    cart = Cart()
    add_item(cart, TSHIRT, 2)
    add_item(cart, MUG, 1)
    order = checkout(cart, "card")
    assert order.paid is True
    assert order.subtotal_cents == 5248
    assert order.total_cents == 5248 + order.tax_cents
    assert len(order.lines) == 2


def test_checkout_declines_unknown_method():
    cart = Cart()
    add_item(cart, TSHIRT)
    order = checkout(cart, "bitcoin")
    assert order.paid is False


def test_checkout_empty_cart_raises():
    with pytest.raises(ValueError):
        checkout(Cart(), "card")
