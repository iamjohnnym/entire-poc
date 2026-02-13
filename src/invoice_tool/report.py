from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from .calc import compute_invoice_totals, compute_line_totals, format_money, quantize
from .parser import parse_invoice


def generate_report(directory: Path | str) -> dict[str, object]:
    directory = Path(directory)
    csv_files = sorted(
        (path for path in directory.iterdir() if path.is_file() and path.suffix.lower() == ".csv"),
        key=lambda path: path.name,
    )
    files: list[dict[str, str]] = []
    grand_subtotal = Decimal("0")
    grand_tax = Decimal("0")
    sku_revenue: dict[str, Decimal] = {}
    for path in csv_files:
        rows = parse_invoice(path)
        totals = compute_invoice_totals(rows)
        files.append({"filename": path.name, "total": format_money(totals.total)})
        grand_subtotal += totals.subtotal
        grand_tax += totals.tax
        for row in rows:
            line_totals = compute_line_totals(row)
            sku_revenue[row.sku] = sku_revenue.get(row.sku, Decimal("0")) + line_totals.total
    grand_subtotal = quantize(grand_subtotal)
    grand_tax = quantize(grand_tax)
    grand_total = quantize(grand_subtotal + grand_tax)
    top_skus = sorted(sku_revenue.items(), key=lambda item: (-item[1], item[0]))[:3]
    return {
        "files": files,
        "grand_totals": {
            "currency": "USD",
            "subtotal": format_money(grand_subtotal),
            "tax": format_money(grand_tax),
            "total": format_money(grand_total),
        },
        "top_skus_by_revenue": [
            {"sku": sku, "revenue": format_money(amount)} for sku, amount in top_skus
        ],
    }
