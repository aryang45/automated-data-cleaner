"""A list of cleaning steps that can be applied to a DataFrame in order."""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from src.cleaners import OPS
from src.logger import get_logger

log = get_logger(__name__)


@dataclass
class PipelineStep:
    op: str
    params: dict
    description: str


@dataclass
class Pipeline:
    steps: list[PipelineStep] = field(default_factory=list)

    def add(self, op: str, params: dict, description: str) -> None:
        log.info("Pipeline.add[%d]: %s | %s", len(self.steps) + 1, op, description)
        self.steps.append(PipelineStep(op=op, params=params, description=description))

    def remove(self, index: int) -> None:
        if 0 <= index < len(self.steps):
            removed = self.steps[index]
            log.info("Pipeline.remove[%d]: %s", index + 1, removed.description)
            del self.steps[index]

    def clear(self) -> None:
        log.info("Pipeline.clear: removing %d steps", len(self.steps))
        self.steps.clear()

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        log.debug("Pipeline.apply: replaying %d steps on shape %s", len(self.steps), df.shape)
        result = df.copy()
        for i, step in enumerate(self.steps):
            try:
                result = OPS[step.op](result, **step.params)
            except Exception:
                log.exception("Pipeline.apply: step %d (%s) failed", i + 1, step.op)
                raise
        log.debug("Pipeline.apply: done, final shape %s", result.shape)
        return result
