import tempfile
import unittest
from pathlib import Path
from reconcile import HERE, reconcile


class ReconciliationTests(unittest.TestCase):
    def test_balanced_totals_hide_three_discrepancies(self):
        report = reconcile(HERE / "data/source.csv", HERE / "data/target.csv")
        self.assertEqual(report["source_rows"], report["target_rows"])
        self.assertEqual(report["source_cents"], report["target_cents"])
        self.assertEqual([(r["transaction_id"], r["issue"]) for r in report["discrepancies"]],
                         [("TX-102", "duplicate_in_target"), ("TX-103", "missing_in_target"),
                          ("TX-104", "account_changed")])

    def test_matching_extract(self):
        source = HERE / "data/source.csv"
        self.assertEqual(reconcile(source, source)["discrepancies"], [])

    def test_new_key_and_changed_amount(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "target.csv"
            target.write_text("transaction_id,account,amount_cents\nTX-101,A-01,1251\nX,A-02,1\n")
            report = reconcile(HERE / "data/source.csv", target)
            issues = {(r["transaction_id"], r["issue"]) for r in report["discrepancies"]}
            self.assertIn(("TX-101", "amount_changed"), issues)
            self.assertIn(("X", "unexpected_in_target"), issues)

    def test_whitespace_only_fields_are_incomplete(self):
        with tempfile.TemporaryDirectory() as temp:
            snapshot = Path(temp) / "snapshot.csv"
            for row in ("   ,A,100", "X,\t,100", "X,A,   "):
                with self.subTest(row=row):
                    snapshot.write_text(f"transaction_id,account,amount_cents\n{row}\n")
                    with self.assertRaisesRegex(ValueError, "snapshot.csv:2: incomplete transaction"):
                        reconcile(snapshot, snapshot)
