import tempfile
import unittest
from pathlib import Path

from settlecheck import money, read_export, reconcile, report


class SettlementTests(unittest.TestCase):
    def parse(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            path.write_text(text, encoding="utf-8-sig")
            return read_export(path)

    def test_split_payment(self):
        paid = self.parse('order_id,amount\n"01,a",0.10\n"01,a",0.2')
        self.assertEqual(paid, {"01,a": 30})

    def test_bad_values(self):
        for value in ["-3", "1.235", "nan", "", "2e3", "1,23"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.parse("order_id,amount\nA," + value)

    def test_headers(self):
        with self.assertRaises(ValueError):
            self.parse("amount,order_id\n1,A")

    def test_missing_id(self):
        with self.assertRaises(ValueError):
            self.parse("order_id,amount\n ,12")

    def test_states(self):
        rows = list(reconcile(dict(a=30,b=0,c=20,d=40), dict(a=30,c=10,d=55,e=0)))
        self.assertEqual([(r[3], r[4]) for r in rows], [
            (0,"Matched"), (0,"Missing payment"), (-10,"Underpaid"),
            (15,"Overpaid"), (0,"Unknown order")])

    def test_escaping(self):
        self.assertIn("&lt;script&gt;", report({"<script>": 1}, {}))

    def test_format(self):
        self.assertEqual(money(-1), "-0.01")

    def test_example(self):
        folder = Path(__file__).parent / "examples"
        orders, paid = [read_export(folder / f"{name}.csv") for name in ("orders", "payments")]
        self.assertEqual(sum(paid.values()) - sum(orders.values()), -4900)
        self.assertEqual(sum(r[-1] != "Matched" for r in reconcile(orders, paid)), 4)
