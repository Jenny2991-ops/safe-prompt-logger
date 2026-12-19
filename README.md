# safe-prompt-logger

Log LLM prompts without logging the personal data and secrets inside them.

`safe-prompt-logger` takes prompt text, redacts personal data and secrets,
estimates the token count, checks it against a configurable token budget,
and produces (and optionally appends) a JSON log entry containing **only**
the redacted text, the token estimate, the budget status, and a timestamp.
The raw prompt is never written to the log.

## Built on

This is a dependent project, not a copy. It is built on two open-source
libraries by **Sai Prasad Veluru ([@saiprasadveluru139](https://github.com/saiprasadveluru139))**,
and all credit for the redaction and token-budgeting work belongs to him:

- **[prompt-redactor](https://github.com/saiprasadveluru139/prompt-redactor)** —
  reversible redaction for prompts, logs, and test fixtures: personal data and
  secrets are replaced with stable typed placeholders. MIT licensed.
- **[token-budget-guard](https://github.com/saiprasadveluru139/token-budget-guard)** —
  token estimation and hard/soft budget enforcement for model calls.
  MIT licensed.

If this project is useful to you, please star and support those upstream
projects first.

## Install

Requires Python 3.11+. The upstream libraries are not on PyPI yet, so they
are installed directly from GitHub (declared as direct-URL dependencies in
`pyproject.toml`):

```bash
git clone https://github.com/Jenny2991-ops/safe-prompt-logger.git
cd safe-prompt-logger
python -m venv .venv
source .venv/bin/activate
pip install .
```

## Use

Command line:

```bash
safe-prompt-logger log \
  --text "Email jane.doe@example.com with key sk-fake1234567890abcdef" \
  --budget 500 \
  --out log.jsonl
```

Output (the email and key never appear):

```json
{
  "timestamp": "2026-12-19T17:00:00+00:00",
  "redacted_text": "Email EMAIL_ADDRESS_1 with key API_KEY_1",
  "replacements": [
    {"placeholder": "EMAIL_ADDRESS_1", "kind": "email_address"},
    {"placeholder": "API_KEY_1", "kind": "openai_style_api_key"}
  ],
  "token_estimate": 10,
  "budget": 500,
  "budget_status": "within_budget",
  "remaining_tokens": 490,
  "soft_cap_reached": false
}
```

Or run the built-in demo with a fake email and fake API key:

```bash
safe-prompt-logger demo
python examples/demo.py
```

Library:

```python
from safe_prompt_logger import SafePromptLogger

logger = SafePromptLogger(budget=500)
entry = logger.log_prompt(
    "Email jane.doe@example.com with key sk-fake1234567890abcdef",
    out_path="log.jsonl",
)
print(entry["redacted_text"])   # Email EMAIL_ADDRESS_1 with key API_KEY_1
print(entry["budget_status"])   # within_budget
```

One `SafePromptLogger` instance keeps one in-memory budget, so repeated
calls draw down the same budget. `budget_status` is `"within_budget"` or
`"over_budget"`.

## How it works

1. `prompt_redactor.PromptRedactor().redact_text(text)` replaces personal
   data and secrets with typed placeholders. The placeholder vault (which
   could restore the originals) is never stored or logged.
2. `token_budget_guard.estimate_token_count(redacted_text)` estimates the
   token count of the redacted text.
3. `token_budget_guard.TokenBudgetGuard` with a `BudgetPolicy` reserves and
   settles that estimate against the configured budget, or reports
   `over_budget` when the hard cap would be exceeded.
4. Only the redacted entry is printed and, with `--out`, appended as JSONL.

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE). The upstream dependencies are also MIT
licensed by Sai Prasad Veluru; see their repositories for their license
terms.
