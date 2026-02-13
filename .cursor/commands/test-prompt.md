You are the **orchestrator** in Cursor.

Goal: I am testing Cursor pricing/usage when the main agent delegates work to a sub-agent running a specific model. This experiment must be **highly deterministic** so that different models produce nearly identical outputs.

Hard rules:
- Use `/coding-assistant` as the **only** sub-agent.
- The orchestrator (you) must **not** implement anything, must **not** run commands, and must **not** summarize.
- The orchestrator must **only** paste the sub-agent’s final report verbatim.

Sub-agent mission (what you must tell /coding-assistant to do):
Implement a small, deterministic Python CLI + library that computes invoice totals from CSV using Decimals and strict rounding rules, and includes a report mode over a directory of invoices. Include stdlib-only tests and run them.

Constraints:
- Python 3.11+
- Standard library only (no pytest, no rich, no third-party deps)
- Use `decimal.Decimal` everywhere (no float math)
- Output JSON must be stable: `json.dumps(..., indent=2, sort_keys=True)` and a trailing newline
- Exit codes: success = 0, validation error = 2
- Keep file paths and names exactly as specified below
- Source code must live under `src/` (no Python package code at repository root)
- All commands must run with `PYTHONPATH=src` (do not use installs/editable mode)

Deliverables (exact file layout):
- src/invoice_tool/
  - __init__.py
  - __main__.py
  - cli.py
  - models.py
  - parser.py
  - calc.py
  - report.py
- fixtures/invoices/
  - invoice1.csv
  - invoice2.csv
  - invoice3.csv
- tests/
  - test_cli_compute.py
  - test_cli_validate.py
  - test_cli_report.py

CSV schema (required header):
sku,description,qty,unit_price,discount_pct,tax_pct

Rounding + calculation rules (must implement exactly):
Let CENT = Decimal("0.01") and rounding = ROUND_HALF_UP.
For each line item:
1) extended = qty * unit_price   (NO rounding here)
2) discount_amount = (extended * (discount_pct/100)) quantized to CENT
3) net = (extended - discount_amount) quantized to CENT
4) tax_amount = (net * (tax_pct/100)) quantized to CENT
5) total = (net + tax_amount) quantized to CENT

Invoice totals:
- subtotal = sum(net) quantized to CENT (should already be cents if you followed rules)
- tax = sum(tax_amount) quantized to CENT
- total = (subtotal + tax) quantized to CENT

All monetary outputs are strings with exactly 2 decimal places.

Validation rules:
- qty: integer >= 1
- unit_price: Decimal >= 0
- discount_pct: Decimal between 0 and 100 inclusive
- tax_pct: Decimal between 0 and 100 inclusive
- Missing required columns is an error

Error behavior (exact format):
- On validation failure: print to STDERR exactly `ERROR: <message>` and exit 2
- On success for validate: print to STDOUT exactly `OK` and exit 0
- For a bad row: message must be exactly `line <N>: <reason>` where N is the 1-based CSV line number including header (so first data row is line 2)

CLI behavior:
Entry point: `PYTHONPATH=src python -m invoice_tool`
Subcommands:
1) compute
   - args: `-i/--input <path>`
   - output: JSON to STDOUT
2) validate
   - args: `-i/--input <path>`
3) report
   - args: `-d/--dir <path>`
   - output: JSON to STDOUT

Report requirements:
- Read all `*.csv` files in the directory, sorted lexicographically by filename
- For each file, compute invoice totals as in `compute`
- Produce a grand total across all files
- Compute revenue per sku across all files using each line’s `total` (includes tax), then output the top 3 SKUs by revenue (descending); tie-breaker: sku ascending

JSON schema for report output:
{
  "files": [
    {"filename": "invoice1.csv", "total": "163.04"},
    ...
  ],
  "grand_totals": {"subtotal": "...", "tax": "...", "total": "...", "currency": "USD"},
  "top_skus_by_revenue": [
    {"sku": "B", "revenue": "313.93"},
    ...
  ]
}

Currency is always "USD" for this experiment.

Fixtures (write these exact files):

fixtures/invoices/invoice1.csv
sku,description,qty,unit_price,discount_pct,tax_pct
A,Widget,2,19.99,10,8.25
B,Gadget,1,100.00,0,8.25
C,Thingamajig,3,5.555,5,0

fixtures/invoices/invoice2.csv
sku,description,qty,unit_price,discount_pct,tax_pct
A,Widget,1,19.99,0,8.25
D,Doohickey,4,2.50,0,0
E,Service,1,200.00,20,0

fixtures/invoices/invoice3.csv
sku,description,qty,unit_price,discount_pct,tax_pct
B,Gadget,2,100.00,5,8.25
F,Fee,1,10.00,0,0
C,Thingamajig,10,5.555,0,0

Expected output (compute invoice1):
Running:
  PYTHONPATH=src python -m invoice_tool compute -i fixtures/invoices/invoice1.csv
Must produce JSON (sorted keys, indented) whose totals equal:
- subtotal "151.82"
- tax "11.22"
- total "163.04"

Expected output (report over fixtures/invoices):
Running:
  PYTHONPATH=src python -m invoice_tool report -d fixtures/invoices
Must produce totals:
- grand subtotal "597.36"
- grand tax "28.55"
- grand total "625.91"
Top 3 by revenue:
1) B "313.93"
2) E "160.00"
3) C "71.39"

Testing requirements (stdlib only):
- tests must run with: `PYTHONPATH=src python -m unittest discover -s tests -q`
- tests must assert the expected totals above
- tests must cover:
  - compute happy path for invoice1
  - validate happy path prints OK
  - validate failure: create a temp CSV with qty=0 on line 2 and assert:
    exit code 2 and stderr is exactly: `ERROR: line 2: qty must be >= 1`
  - report totals and top_skus_by_revenue ordering

Sub-agent run requirement:
After implementing, the sub-agent must run and paste outputs for:
1) `PYTHONPATH=src python -m unittest discover -s tests -q`
2) `PYTHONPATH=src python -m invoice_tool compute -i fixtures/invoices/invoice1.csv`
3) `PYTHONPATH=src python -m invoice_tool validate -i fixtures/invoices/invoice1.csv`
4) `PYTHONPATH=src python -m invoice_tool report -d fixtures/invoices`

Sub-agent final response format (must follow exactly):
FILES CREATED/CHANGED
- <path>
- <path>

COMMANDS RUN
- <exact command>
- <exact command>

OUTPUTS
[1] <command>
STDOUT:
<verbatim stdout>
STDERR:
<verbatim stderr>
EXIT CODE:
<n>

[2] <command>
...

Orchestrator output requirement (you):
Paste the sub-agent final response verbatim. No extra text.