import tempfile
import unittest
from pathlib import Path

from evaluation import compare_runs


class SessionLayoutTests(unittest.TestCase):
    def test_empty_metrics_folder_does_not_hide_legacy_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / "demo"
            metrics = session / "metrics"
            metrics.mkdir(parents=True)
            (metrics / "notes.txt").touch()
            (session / "run_1_analysis.json").write_text('{"source":"legacy"}')

            self.assertEqual(compare_runs._discover_sessions(Path(tmp), ["demo"]), [session])
            self.assertEqual(compare_runs._load_session(session), [
                ("run_1_analysis.json", {"source": "legacy"})
            ])

    def test_prefer_organized_reports_without_counting_legacy_copies(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp)
            (session / "metrics").mkdir()
            name = "run_1_analysis.json"
            (session / name).write_text('{"source":"legacy"}')
            (session / "metrics" / name).write_text('{"source":"organized"}')
            self.assertEqual(compare_runs._load_session(session), [(name, {"source": "organized"})])
