from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .calc import compute_invoice_totals, format_money
from .parser import ValidationError, parse_invoice
from .report import generate_report


def _print_error(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(2)


def _print_json(data: object) -> None:
    print(json.dumps(data, indent=2, sort_keys=True))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="invoice_tool")
    subparsers = parser.add_subparsers(dest="command", required=True)
    compute_parser = subparsers.add_parser("compute")
    compute_parser.add_argument("-i", "--input", required=True, type=Path)
    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("-i", "--input", required=True, type=Path)
    report_parser = subparsers.add_parser("report")
    report_parser.add_argument("-d", "--dir", required=True, type=Path)
    args = parser.parse_args(argv)

    if args.command == "compute":
        try:
            rows = parse_invoice(args.input)
        except ValidationError as exc:
            _print_error(str(exc))
        totals = compute_invoice_totals(rows)
        _print_json(
            {
                "subtotal": format_money(totals.subtotal),
                "tax": format_money(totals.tax),
                "total": format_money(totals.total),
            }
        )
    elif args.command == "validate":
        try:
            parse_invoice(args.input)
        except ValidationError as exc:
            _print_error(str(exc))
        print("OK")
    elif args.command == "report":
        try:
            report_data = generate_report(args.dir)
        except ValidationError as exc:
            _print_error(str(exc))
        _print_json(report_data)
