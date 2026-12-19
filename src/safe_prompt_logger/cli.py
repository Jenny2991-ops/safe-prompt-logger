"""Command-line interface for safe-prompt-logger."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from .core import SafePromptLogger

DEMO_TEXT = (
    "Please email the summary to jane.doe@example.com and use the "
    "API key sk-fake1234567890abcdef for the test call."
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="safe-prompt-logger",
        description=(
            "Redact personal data and secrets from a prompt, check a token "
            "budget, and write a JSON log entry containing only redacted text."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    log_parser = subparsers.add_parser("log", help="Log one prompt safely")
    log_parser.add_argument("--text", required=True, help="Prompt text to log")
    log_parser.add_argument(
        "--budget", type=int, default=500, help="Token budget (default: 500)"
    )
    log_parser.add_argument(
        "--out",
        default=None,
        help="Append the JSON entry to this .jsonl file",
    )

    demo_parser = subparsers.add_parser(
        "demo", help="Run a demo with a fake email and fake API key"
    )
    demo_parser.add_argument(
        "--budget", type=int, default=500, help="Token budget (default: 500)"
    )
    demo_parser.add_argument(
        "--out",
        default=None,
        help="Append the JSON entry to this .jsonl file",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    text = DEMO_TEXT if args.command == "demo" else args.text
    entry = SafePromptLogger(budget=args.budget).log_prompt(text, out_path=args.out)
    print(json.dumps(entry, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
