"""Demo: log a prompt containing a fake email and a fake API key.

Run after installing the package (`pip install .`), or directly from a
checkout — the src/ fallback below makes the latter work too.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from safe_prompt_logger import SafePromptLogger  # noqa: E402

FAKE_PROMPT = (
    "Please email the summary to jane.doe@example.com and use the "
    "API key sk-fake1234567890abcdef for the test call."
)


def main() -> None:
    logger = SafePromptLogger(budget=500)
    entry = logger.log_prompt(FAKE_PROMPT)
    print(json.dumps(entry, indent=2))
    assert "jane.doe@example.com" not in json.dumps(entry)
    assert "sk-fake1234567890abcdef" not in json.dumps(entry)
    print("\nVerified: neither the fake email nor the fake API key is in the log entry.")


if __name__ == "__main__":
    main()
