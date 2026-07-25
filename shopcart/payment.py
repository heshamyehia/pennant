"""Taking the customer's money.

A real shop would call Stripe or PayPal here. For this project the gateway is
simulated but behaves like the real thing: it validates the charge and returns a
deterministic yes/no, so the rest of the app can be written (and tested) exactly
as it would be against a live provider.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PaymentResult:
    """The outcome of a charge attempt."""

    approved: bool
    amount_cents: int
    detail: str


def charge(amount_cents: int, method: str) -> PaymentResult:
    """Attempt to charge ``amount_cents`` to ``method``.

    Rejects nonsensical charges (nothing to pay, or an unknown method) and
    otherwise approves — standing in for a real gateway call.
    """
    if amount_cents <= 0:
        return PaymentResult(False, amount_cents, "nothing to charge")
    if method not in {"card", "paypal"}:
        return PaymentResult(False, amount_cents, f"unsupported method: {method}")
    return PaymentResult(True, amount_cents, "approved")
