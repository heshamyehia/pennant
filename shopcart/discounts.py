"""Bulk pricing: buy more of the same item, pay less per unit.

One tiny rule lives here so pricing stays about arithmetic and this stays about
policy: once you buy a whole case of something, each unit is a little cheaper.
"""

from __future__ import annotations

# Buy this many of the same item (or more) and each unit gets the discount.
BULK_QUANTITY = 3
BULK_PERCENT_OFF = 10


def bulk_unit_price(unit_price_cents: int, quantity: int) -> int:
    """The per-unit price after any bulk discount, in cents.

    At ``BULK_QUANTITY`` or more, each unit is ``BULK_PERCENT_OFF`` percent
    cheaper (rounded to the nearest cent); below that, the price is unchanged.
    """
    if quantity < BULK_QUANTITY:
        return unit_price_cents
    discount = (unit_price_cents * BULK_PERCENT_OFF + 50) // 100
    return unit_price_cents - discount
