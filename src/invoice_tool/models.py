from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ParsedRow:
    sku: str
    description: str
    qty: int
    unit_price: Decimal
    discount_pct: Decimal
    tax_pct: Decimal


@dataclass(frozen=True)
class LineTotals:
    net: Decimal
    tax_amount: Decimal
    total: Decimal


@dataclass(frozen=True)
class InvoiceTotals:
    subtotal: Decimal
    tax: Decimal
    total: Decimal
