"""Énumération de mots acceptés."""

from __future__ import annotations

from collections import deque
from typing import List


class EnumerationMixin:
    def enumerate_words(self, max_count: int = 20, max_length: int = 8) -> List[str]:
        initial = getattr(self, "initial_state")
        finals = set(getattr(self, "final_states"))
        symbols = sorted(getattr(self, "input_symbols"))
        accepted: List[str] = []
        if initial in finals:
            accepted.append("")
        queue = deque([(initial, "")])
        while queue and len(accepted) < max_count:
            state, word = queue.popleft()
            if len(word) >= max_length:
                continue
            for sym in symbols:
                for nxt in sorted(self._transition_targets(state, sym)):
                    nxt_word = word + sym
                    if nxt in finals and nxt_word not in accepted:
                        accepted.append(nxt_word)
                        if len(accepted) >= max_count:
                            break
                    queue.append((nxt, nxt_word))
        return accepted
