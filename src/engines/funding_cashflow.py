"""Signed linear perpetual funding cash flow; no profitability claim."""
from decimal import Decimal


def funding_cashflow(signed_notional: Decimal, rate: Decimal) -> Decimal:
    if any(not isinstance(x, Decimal) or not x.is_finite() for x in (signed_notional, rate)):
        raise ValueError('finite Decimal inputs required')
    return -signed_notional * rate
