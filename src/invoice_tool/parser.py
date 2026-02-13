from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .models import ParsedRow

REQUIRED_COLUMNS = [
    "sku",
    "description",
    "qty",
    "unit_price",
    "discount_pct",
    "tax_pct",
]


class ValidationError(Exception):
    pass


def _strip_value(value: str | None) -> str:
    if value is None:
        return ""
    return value.strip()


def _parse_qty(raw: str, line_no: int) -> int:
    if raw == "":
        raise ValidationError(f"line {line_no}: qty is required")
    try:
        qty = int(raw)
    except ValueError:
        raise ValidationError(f"line {line_no}: qty must be an integer")
    if qty < 1:
        raise ValidationError(f"line {line_no}: qty must be >= 1")
    return qty


def _parse_decimal(raw: str, line_no: int, field: str, min_value: Decimal | None = None, max_value: Decimal | None = None) -> Decimal:
    if raw == "":
        raise ValidationError(f"line {line_no}: {field} is required")
    try:
        value = Decimal(raw)
    except InvalidOperation:
        raise ValidationError(f"line {line_no}: {field} must be a Decimal")
    if min_value is not None and value < min_value:
        raise ValidationError(f"line {line_no}: {field} must be >= {min_value}")
    if max_value is not None and value > max_value:
        raise ValidationError(f"line {line_no}: {field} must be <= {max_value}")
    return value


def parse_invoice(path: Path | str) -> list[ParsedRow]:
    path = Path(path)
    with path.open(newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        if reader.fieldnames is None:
            raise ValidationError("line 1: missing header")
        header = [name for name in reader.fieldnames if name is not None]
        missing = [column for column in REQUIRED_COLUMNS if column not in header]
        if missing:
            raise ValidationError(f"line 1: missing column {missing[0]}")
        rows: list[ParsedRow] = []
        for row in reader:
            line_no = reader.line_num
            sku = _strip_value(row.get("sku"))
            description = _strip_value(row.get("description"))
            qty = _parse_qty(_strip_value(row.get("qty")), line_no)
            unit_price = _parse_decimal(_strip_value(row.get("unit_price")), line_no, "unit_price", min_value=Decimal("0"))
            discount_pct = _parse_decimal(_strip_value(row.get("discount_pct")), line_no, "discount_pct", min_value=Decimal("0"), max_value=Decimal("100"))
            tax_pct = _parse_decimal(_strip_value(row.get("tax_pct")), line_no, "tax_pct", min_value=Decimal("0"), max_value=Decimal("100"))
            rows.append(
                ParsedRow(
                    sku=sku,
                    description=description,
                    qty=qty,
                    unit_price=unit_price,
                    discount_pct=discount_pct,
                    tax_pct=tax_pct,
                )
            )
    return rows
