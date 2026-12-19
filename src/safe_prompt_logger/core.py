"""Core logging logic for safe-prompt-logger.

A prompt is redacted first, token-estimated second, and only the redacted
text is ever written to a log entry. The raw prompt and the redaction vault
(which could restore the originals) are never stored by this package.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from prompt_redactor import PromptRedactor
from token_budget_guard import (
    BudgetExceededError,
    BudgetPolicy,
    BudgetScope,
    TokenBudgetGuard,
    estimate_token_count,
)


class SafePromptLogger:
    """Redact a prompt, check it against a token budget, and log it safely.

    One logger instance keeps one in-memory budget (via token-budget-guard),
    so repeated calls draw down the same budget. Create a new instance for a
    fresh budget.

    Args:
        budget: Hard token budget for this logger instance.
        model_name: Model name recorded with each budget reservation.
        feature_name: Budget scope label recorded with each reservation.
    """

    def __init__(
        self,
        budget: int = 500,
        model_name: str = "demo-model",
        feature_name: str = "safe-prompt-logger",
    ) -> None:
        if budget <= 0:
            raise ValueError("budget must be a positive number of tokens")
        self.budget = budget
        self.model_name = model_name
        self._redactor = PromptRedactor()
        self._guard = TokenBudgetGuard(
            BudgetPolicy(token_budget_for_the_period=budget)
        )
        self._scope = BudgetScope(feature_name=feature_name)

    def log_prompt(
        self, text: str, out_path: str | Path | None = None
    ) -> dict[str, Any]:
        """Build a JSON-safe log entry for *text*, optionally appending it.

        The entry contains only the redacted text, the kinds of values that
        were replaced (never the values themselves), a token estimate, the
        budget status, and a UTC timestamp.

        If ``out_path`` is given, the entry is appended to that file as one
        JSON line (JSONL), creating parent directories as needed.
        """
        result = self._redactor.redact_text(text)
        redacted_text = result.redacted_text
        token_estimate = estimate_token_count(redacted_text)

        # token-budget-guard requires a positive output-token allowance on
        # every reservation; use the minimum (1) because this logger only
        # accounts for the prompt itself, then settle at the prompt estimate.
        try:
            reservation = self._guard.reserve_for_prompt_text(
                self._scope,
                self.model_name,
                redacted_text,
                maximum_output_tokens=1,
            )
        except BudgetExceededError:
            budget_status = "over_budget"
        else:
            self._guard.settle(reservation, token_estimate)
            budget_status = "within_budget"

        status = self._guard.get_budget_status(self._scope)
        entry: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "redacted_text": redacted_text,
            "replacements": [
                {"placeholder": placeholder, "kind": kind}
                for placeholder, kind in result.replacements
            ],
            "token_estimate": token_estimate,
            "budget": self.budget,
            "budget_status": budget_status,
            "remaining_tokens": status.remaining_token_count,
            "soft_cap_reached": status.soft_cap_reached,
        }

        if out_path is not None:
            path = Path(out_path)
            if path.parent != Path(""):
                path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry) + "\n")

        return entry


def log_prompt(
    text: str,
    budget: int = 500,
    out_path: str | Path | None = None,
) -> dict[str, Any]:
    """Log one prompt with a fresh budget. See :class:`SafePromptLogger`."""
    return SafePromptLogger(budget=budget).log_prompt(text, out_path=out_path)
