from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RetryPolicy:
    attempts: int = 3
    delay_seconds: float = 0.01

    def should_retry(self, attempt: int) -> bool:
        return attempt < self.attempts

