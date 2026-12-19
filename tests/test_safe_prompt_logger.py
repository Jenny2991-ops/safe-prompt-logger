import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from safe_prompt_logger import SafePromptLogger, log_prompt  # noqa: E402
from safe_prompt_logger.cli import main as cli_main  # noqa: E402

FAKE_EMAIL = "jane.doe@example.com"
FAKE_KEY = "sk-fake1234567890abcdef"
PROMPT = f"Email {FAKE_EMAIL} and use key {FAKE_KEY} for the test call."


class SafePromptLoggerTests(unittest.TestCase):
    def test_redaction_removes_email_and_secret(self):
        entry = log_prompt(PROMPT, budget=500)
        serialized = json.dumps(entry)
        self.assertNotIn(FAKE_EMAIL, serialized)
        self.assertNotIn(FAKE_KEY, serialized)
        self.assertIn("EMAIL_ADDRESS_1", entry["redacted_text"])
        kinds = {item["kind"] for item in entry["replacements"]}
        self.assertIn("email_address", kinds)

    def test_budget_status_within_budget(self):
        entry = log_prompt("hello world", budget=500)
        self.assertEqual(entry["budget_status"], "within_budget")
        self.assertGreater(entry["token_estimate"], 0)
        self.assertLess(entry["remaining_tokens"], 500)
        self.assertIn("timestamp", entry)

    def test_budget_status_over_budget(self):
        entry = log_prompt("word " * 100, budget=5)
        self.assertEqual(entry["budget_status"], "over_budget")

    def test_budget_draws_down_across_calls(self):
        logger = SafePromptLogger(budget=500)
        first = logger.log_prompt("hello world, this is the first prompt")
        second = logger.log_prompt("hello world, this is the second prompt")
        self.assertLess(second["remaining_tokens"], first["remaining_tokens"])

    def test_jsonl_file_contains_no_raw_secret(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "logs" / "log.jsonl"
            log_prompt(PROMPT, budget=500, out_path=out)
            contents = out.read_text(encoding="utf-8")
            self.assertNotIn(FAKE_EMAIL, contents)
            self.assertNotIn(FAKE_KEY, contents)
            parsed = json.loads(contents.strip())
            self.assertEqual(parsed["budget_status"], "within_budget")

    def test_cli_log_writes_redacted_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "log.jsonl"
            exit_code = cli_main(
                ["log", "--text", PROMPT, "--budget", "500", "--out", str(out)]
            )
            self.assertEqual(exit_code, 0)
            contents = out.read_text(encoding="utf-8")
            self.assertNotIn(FAKE_EMAIL, contents)
            self.assertNotIn(FAKE_KEY, contents)

    def test_invalid_budget_rejected(self):
        with self.assertRaises(ValueError):
            SafePromptLogger(budget=0)


if __name__ == "__main__":
    unittest.main()
