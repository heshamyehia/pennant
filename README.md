# shopcart

A small, dependency-free **shopping-cart and checkout engine** in Python.

`shopcart` does the everyday job of an online store's back end: put products in a
cart, work out what they cost (with tax), take payment, and hand back a receipt.
It's deliberately split into small layers so the path a purchase takes through
the code is easy to follow.

```
cli ─▶ checkout ─┬─▶ pricing ─▶ models
                 ├─▶ payment
                 └─▶ (cart, catalog build the cart it's given)
```

## Install

```bash
pip install -e ".[dev]"
```

## Use it from the CLI

```bash
python -m shopcart.cli checkout \
    --catalog examples/catalog.json \
    --item TSHIRT:2 --item MUG:1 \
    --pay card
#   2 x Cotton T-Shirt  $39.98
#   1 x Ceramic Mug  $12.50
#   subtotal  $52.48
#   tax       $4.33
#   total     $56.81
#   paid      yes
```

## Use it as a library

```python
from shopcart import Catalog, Cart, add_item, checkout

catalog = Catalog.from_file("examples/catalog.json")

cart = Cart()
add_item(cart, catalog.get_product("TSHIRT"), 2)
add_item(cart, catalog.get_product("MUG"), 1)

order = checkout(cart, payment_method="card")
print(order.total_cents, order.paid)   # 5681 True
```

## How checkout works

1. **Price the cart** — sum every line, then add sales tax (`pricing.py`).
2. **Take payment** — charge the total through the payment gateway (`payment.py`).
3. **Build the order** — return a receipt with the line items, the money
   breakdown, and whether payment was approved (`checkout.py`).

All money is handled in **integer cents**, so there are no floating-point
rounding surprises.

### Bulk pricing

Buy **3 or more** of the same item and each unit is **10% off** that line
(`discounts.py`). Two shirts cost full price; three get the discount:

```bash
python -m shopcart.cli checkout --catalog examples/catalog.json --item TSHIRT:3
#   3 x Cotton T-Shirt  $53.97   # 10% off each unit
#   subtotal  $53.97
```

## Layout

| Module | Responsibility |
|---|---|
| `shopcart/models.py` | Frozen dataclasses: `Product`, `CartItem`, `Cart`, `Order` |
| `shopcart/catalog.py` | Look products up by SKU (loads from JSON) |
| `shopcart/cart.py` | Add / remove items in the cart |
| `shopcart/pricing.py` | Line totals, subtotal, and tax |
| `shopcart/payment.py` | Charge the customer (simulated gateway) |
| `shopcart/checkout.py` | Tie it together: price → pay → order |
| `shopcart/cli.py` | `python -m shopcart.cli checkout …` |

## Test

```bash
pytest
```

## License

MIT
