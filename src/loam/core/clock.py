from __future__ import annotations

from datetime import UTC, datetime


class Clock:
    """Injectable clock for deterministic timestamps."""

    def now(self) -> datetime:
        return datetime.now(UTC)

    def timestamp(self) -> str:
        return self.now().strftime("%Y-%m-%dT%H:%M:%SZ")

    def date(self) -> str:
        return self.now().strftime("%Y-%m-%d")

    def compact(self) -> str:
        return self.now().strftime("%Y%m%d-%H%M%S") + "Z"


class FixedClock(Clock):
    def __init__(self, moment: datetime) -> None:
        self._moment = moment

    def now(self) -> datetime:
        return self._moment
