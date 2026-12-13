import importlib.util
from pathlib import Path
import unittest


SCRIPT = Path(__file__).parents[1] / "scripts" / "summarize-checker-results.py"
SPEC = importlib.util.spec_from_file_location("summarize_checker_results", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SummarySanitizationTests(unittest.TestCase):
    def test_shareable_fields_keep_names_but_drop_values_and_query(self) -> None:
        self.assertEqual(MODULE.parameter_names("['user_id', 'f']"), ["f", "user_id"])
        self.assertEqual(
            MODULE.parameter_names("['user_id', 'bad name', 7]"),
            ["user_id", "[redacted]"],
        )
        self.assertEqual(
            MODULE.sanitized_path(
                "http://user:secret@localhost:8088/lms/classes/Users.php?f=save&id=42#x"
            ),
            "/lms/classes/Users.php",
        )

    def test_sql_summary_emits_only_command_and_table(self) -> None:
        evidence = "UPDATE users SET password='secret' WHERE id=42"
        self.assertEqual(
            MODULE.sql_command_tables(evidence),
            [{"command": "UPDATE", "table": "users"}],
        )


if __name__ == "__main__":
    unittest.main()

