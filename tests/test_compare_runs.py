import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "evaluation" / "compare_runs.py"


class CompareRunsTests(unittest.TestCase):
    def test_csv_for_a_single_session_or_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / "one,model"
            metrics = session / "metrics"
            metrics.mkdir(parents=True)
            for i, value in enumerate([10, 20]):
                report = metrics / f"run_{i}_analysis.json"
                report.write_text(json.dumps({"profitability": {"final_balance": value}}))

            for source, count, mean in ((session, "2", "15.0000"), (report, "1", "20.0000")):
                with self.subTest(source=source):
                    output = subprocess.check_output([sys.executable, SCRIPT, source, "--csv"], text=True)
                    rows = list(csv.DictReader(io.StringIO(output)))
                    self.assertEqual(len(rows), 1)
                    self.assertEqual(rows[0]["session"], source.name)
                    self.assertEqual(rows[0]["n_runs"], count)
                    self.assertEqual(rows[0]["final_balance_mean"], mean)
