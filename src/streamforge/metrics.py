from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PipelineMetrics:
    received: int = 0
    processed: int = 0
    failed: int = 0
    retried: int = 0

