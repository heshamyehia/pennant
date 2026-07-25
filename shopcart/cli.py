"""Command-line entry point: build a cart and check out from the terminal.

    python -m shopcart.cli checkout \
        --catalog examples/catalog.json \
        --item TSHIRT:2 --item MUG:1 \
        --pay card

The CLI is a thin adapter: it reads the catalog, fills a cart from the
``--item SKU:QTY`` arguments, calls :func:`checkout`, and prints the receipt. It
holds no pricing or payment logic of its own.
"""

from __future__ import annotations

import argparse
import sys

from shopcart.cart import add_item
from shopcart.catalog import Catalog
from shopcart.checkout import checkout
from shopcart.models import Cart, Order


def _money(cents: int) -> str:
    return f"${cents / 100:.2f}"


def _parse_item(spec: str) -> tuple[str, int]:
    """Parse a ``SKU:QTY`` argument (quantity defaults to 1)."""
    if ":" in spec:
        sku, qty = spec.split(":", 1)
        return sku, int(qty)
    return spec, 1


def _fill_cart(catalog: Catalog, item_specs: list[str]) -> Cart:
    cart = Cart()
    for spec in item_specs:
        sku, qty = _parse_item(spec)
        product = catalog.get_product(sku)
        if product is None:
            raise SystemExit(f"unknown product: {sku}")
        add_item(cart, product, qty)
    return cart


def _print_receipt(order: Order) -> None:
    for line in order.lines:
        print(f"  {line.quantity} x {line.name}  {_money(line.line_total_cents)}")
    print(f"  subtotal  {_money(order.subtotal_cents)}")
    print(f"  tax       {_money(order.tax_cents)}")
    print(f"  total     {_money(order.total_cents)}")
    print(f"  paid      {'yes' if order.paid else 'NO'}")


def cmd_checkout(args: argparse.Namespace) -> int:
    catalog = Catalog.from_file(args.catalog)
    cart = _fill_cart(catalog, args.item)
    order = checkout(cart, args.pay)
    _print_receipt(order)
    return 0 if order.paid else 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="shopcart")
    sub = parser.add_subparsers(dest="command", required=True)

    co = sub.add_parser("checkout", help="fill a cart and check out")
    co.add_argument("--catalog", required=True, help="path to a catalog JSON file")
    co.add_argument(
        "--item",
        action="append",
        default=[],
        required=True,
        help="an item to buy as SKU:QTY (repeatable)",
    )
    co.add_argument("--pay", default="card", help="payment method (card|paypal)")
    co.set_defaults(func=cmd_checkout)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
