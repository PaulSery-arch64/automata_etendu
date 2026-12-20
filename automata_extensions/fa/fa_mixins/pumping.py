"""Aides pédagogiques autour du lemme de pompage."""

from __future__ import annotations

from typing import Optional, Tuple


class PumpingMixin:
    def pumping_length_bound(self) -> int:
        return len(getattr(self, "states"))

    def candidate_decomposition(self, word: str) -> Optional[Tuple[str, str, str]]:
        p = self.pumping_length_bound()
        if len(word) < p:
            return None
        return word[:1], word[1 : max(2, p)], word[max(2, p) :]
