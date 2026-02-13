from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable

from .models import InvoiceTotals, LineTotals, ParsedRow

CENT = Decimal("0.01")
HUNDRED = Decimal("100")


def _quantize(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def quantize(value: Decimal) -> Decimal:
    return _quantize(value)


def format_money(value: Decimal) -> str:
    quantized = _quantize(value)
    return format(quantized, "0.2f")


def compute_line_totals(row: ParsedRow) -> LineTotals:
    extended = Decimal(row.qty) * row.unit_price
    discount_amount = _quantize(extended * row.discount_pct / HUNDRED)
    net = _quantize(extended - discount_amount)
    tax_amount = _quantize(net * row.tax_pct / HUNDRED)
    total = _quantize(net + tax_amount)
    return LineTotals(net=net, tax_amount=tax_amount, total=total)


def compute_invoice_totals(rows: Iterable[ParsedRow]) -> InvoiceTotals:
    subtotal = Decimal("0")
    tax_total = Decimal("0")
    for row in rows:
        line_totals = compute_line_totals(row)
        subtotal += line_totals.net
        tax_total += line_totals.tax_amount
    total = subtotal + tax_total
    return InvoiceTotals(
        subtotal=_quantize(subtotal),
        tax=_quantize(tax_total),
        total=_quantize(total),
    )
