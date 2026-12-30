"""Compare single-currency order and settlement exports locally."""
import argparse
import csv
from collections import Counter
from html import escape
from pathlib import Path
import re
from string import Template


def read_export(path):
    totals = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, []) != ["order_id", "amount"]:
            raise ValueError(f"{path.name}: expected order_id,amount")
        for row in rows:
            if not row:
                continue
            if len(row) != 2 or not row[0].strip():
                raise ValueError(f"{path.name}:{rows.line_num}: invalid row")
            key, amount = (field.strip() for field in row)
            if not re.fullmatch(r"[0-9]{1,14}(?:\.[0-9]{1,2})?", amount):
                raise ValueError(f"{path.name}:{rows.line_num}: invalid amount")
            whole, _, fraction = amount.partition(".")
            totals[key] += int(whole) * 100 + int(fraction.ljust(2, "0"))
    return totals


def reconcile(orders, payments):
    for key in sorted(orders.keys() | payments.keys()):
        due, paid = orders.get(key), payments.get(key)
        delta = (paid or 0) - (due or 0)
        if due is None:
            status = "Unknown order"
        elif paid is None:
            status = "Missing payment"
        elif delta:
            status = "Underpaid" if delta < 0 else "Overpaid"
        else:
            status = "Matched"
        yield key, due, paid, delta, status


def money(cents):
    if cents is None:
        return "—"
    whole, part = divmod(abs(cents), 100)
    return f"{'-' if cents < 0 else ''}{whole:,}.{part:02d}"


def report(orders, payments):
    rows = list(reconcile(orders, payments))
    issues = sum(row[-1] != "Matched" for row in rows)
    body = []
    for key, due, paid, delta, status in sorted(rows, key=lambda row: row[-1] == "Matched"):
        kind = "ok" if status == "Matched" else "issue"
        body.append(
            f'<tr class="{kind}"><th scope="row">{escape(key)}</th>'
            f'<td>{money(due)}</td><td>{money(paid)}</td><td>{money(delta)}</td>'
            f'<td><span>{status}</span></td></tr>'
        )
    template = Path(__file__).with_name("report.html").read_text(encoding="utf-8")
    return Template(template).substitute(
        count=len(rows), issues=issues, matched=len(rows) - issues,
        due=money(sum(orders.values())), paid=money(sum(payments.values())),
        rows="\n".join(body)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("orders", type=Path)
    parser.add_argument("payments", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("results.html"))
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".html" or args.output.exists():
            raise ValueError("choose a new .html file for output")
        html = report(read_export(args.orders), read_export(args.payments))
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(html)
        print(args.output.resolve())
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
