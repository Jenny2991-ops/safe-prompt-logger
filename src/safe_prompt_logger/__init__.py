"""Privacy-safe prompt logging built on prompt-redactor and token-budget-guard.

Both dependencies are by Sai Prasad Veluru (saiprasadveluru139):
https://github.com/saiprasadveluru139/prompt-redactor
https://github.com/saiprasadveluru139/token-budget-guard
"""

from .core import SafePromptLogger, log_prompt

__all__ = ["SafePromptLogger", "log_prompt"]
__version__ = "0.1.0"
