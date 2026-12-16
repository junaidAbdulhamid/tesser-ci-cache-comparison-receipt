import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from receipt import receipt, pairs

DEMO = json.loads(Path(__file__).with_name("demo.json").read_text())

class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.data = copy.deepcopy(DEMO)

    def test_divergence(self):
        self.assertEqual(receipt(self.data)["status"], "DIVERGENCE")

    def test_drift_precedes_outcome(self):
        self.data["clean"].update(fixture="catalog-r4", suite="homepage")
        out = receipt(self.data)
        self.assertEqual(out["status"], "INCOMPARABLE")
        self.assertEqual(out["mismatched_fields"], ["fixture", "suite"])

    def test_incomplete(self):
        self.data["clean"]["result"] = "incomplete"
        self.assertEqual(receipt(self.data)["status"], "INCOMPLETE")

    def test_both_pass(self):
        self.data["cached"]["result"] = "pass"
        self.assertEqual(receipt(self.data)["status"], "BOTH_PASS")

    def test_both_fail(self):
        self.data["clean"]["result"] = "fail"
        self.assertEqual(receipt(self.data)["status"], "BOTH_FAIL")

    def test_wrong_type(self):
        self.data["clean"]["commit"] = True
        with self.assertRaises(ValueError):
            receipt(self.data)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            json.loads('{"commit":"a","commit":"b"}', object_pairs_hook=pairs)

    def test_cli(self):
        base = Path(__file__).parent
        p = subprocess.run([sys.executable, str(base/"receipt.py"),
                            str(base/"demo.json")], capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(json.loads(p.stdout)["status"], "DIVERGENCE")

if __name__ == "__main__":
    unittest.main()
