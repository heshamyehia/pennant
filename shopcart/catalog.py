"""The product catalog — where we look products up by their SKU.

This is the "database" layer, kept deliberately tiny: it loads products from a
JSON file into memory and hands them out by SKU. Nothing else in the app reads
the raw JSON; it always goes through here.
"""

from __future__ import annotations

import json
from pathlib import Path

from shopcart.models import Product


def _parse_product(raw: dict) -> Product:
    return Product(
        sku=raw["sku"],
        name=raw["name"],
        price_cents=int(raw["price_cents"]),
    )


class Catalog:
    """An in-memory catalog indexed by SKU."""

    def __init__(self, products: dict[str, Product]):
        self._products = products

    def get_product(self, sku: str) -> Product | None:
        """Return the product with this SKU, or ``None`` if we don't sell it."""
        return self._products.get(sku)

    def all_skus(self) -> list[str]:
        return sorted(self._products)

    @classmethod
    def from_file(cls, path: str | Path) -> "Catalog":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        products = {p["sku"]: _parse_product(p) for p in raw["products"]}
        return cls(products)
