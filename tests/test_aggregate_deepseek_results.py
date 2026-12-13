import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).parents[1] / "scripts" / "aggregate-deepseek-results.py"
SPEC = importlib.util.spec_from_file_location("aggregate_deepseek_results", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AggregateResultsTests(unittest.TestCase):
    def test_latest_summary_uses_newest_timestamped_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for stamp, count in (("20261213T010000Z", 1), ("20261213T020000Z", 2)):
                run = root / f"CVE_2025_0802-deepseek-{stamp}"
                run.mkdir()
                (run / "summary.json").write_text(
                    json.dumps({"candidate_entries": count}), encoding="utf-8"
                )
            path, summary = MODULE.latest_summary(root, "CVE_2025_0802")
            self.assertEqual(path.parent.name, "CVE_2025_0802-deepseek-20261213T020000Z")
            self.assertEqual(summary["candidate_entries"], 2)


if __name__ == "__main__":
    unittest.main()
