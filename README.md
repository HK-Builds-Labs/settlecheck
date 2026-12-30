# Settlecheck

Reconcile two CSV exports offline. Open **demo.html** in a browser to explore 13 synthetic IDs, including four discrepancies. Search by ID or select **Needs review**. No server, network requests or runtime dependencies beyond Python 3.10+.

## Run

From the repository directory:

    python settlecheck.py examples/orders.csv examples/payments.csv -o results.html
    python -m unittest -v

Open results.html. Choose a fresh output name each time. The report embeds order IDs and totals. Keep real inputs and reports in private/ and out of version control.

## Input contract

Both files use UTF-8, comma separators and this exact header:

    order_id,amount
    SC-203,300.00
    SC-203,120

Use one currency across both exports. Amounts must be nonnegative with up to 14 integer digits and two decimal places. IDs are case sensitive, trimmed and preserve leading zeros. Each row contributes to its ID's total on that side. Duplicate exports can inflate totals.

## How to read the report

SC-203 matches a 420 order through two payments. SC-202 is short 20, SC-205 lacks a payment, SC-211 has an extra 48 and SC-219 has no order. The net difference is −49. Offsetting discrepancies make the net alone a poor review tool.

Python aggregates integer cents to avoid floating-point rounding. Membership checks distinguish zero from an absent entry. Sorting the union of IDs keeps results deterministic. For n rows and k distinct IDs, processing costs O(n + k log k) time and O(k) memory excluding text lengths.

## Scope

Designed for small exports. The browser renders every row. No refunds, fees, currency conversion, transaction deduplication or bank connections. Review the original records before acting on discrepancies.

Implementation and synthetic fixtures created with OpenAI Codex. See [Persian walkthrough](GUIDE-FA.md).
