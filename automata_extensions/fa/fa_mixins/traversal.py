"""Parcours et accessibilité (niveau FA)."""

from __future__ import annotations

from collections import deque
from typing import FrozenSet, List, Optional


class TraversalMixin:
    def dfs(self, start: Optional[str] = None, *, recursive: bool = False) -> List[str]:
        return self.dfs_states(start, recursive=recursive)

    def bfs(self, start: Optional[str] = None) -> List[str]:
        return self.bfs_states(start)

    def reachable_components(self) -> List[FrozenSet[str]]:
        acc = set(self.accessible_states())
        return [c for c in self.strongly_connected_components() if c & acc]

    def shortest_word_to_accept(self, max_len: int = 12) -> Optional[str]:
        initial = getattr(self, "initial_state")
        finals = set(getattr(self, "final_states"))
        if initial in finals:
            return ""
        queue = deque([(initial, "")])
        visited = {initial}
        while queue:
            q, word = queue.popleft()
            if len(word) >= max_len:
                continue
            for sym in sorted(getattr(self, "input_symbols")):
                for nxt in sorted(self._transition_targets(q, sym)):
                    nxt_word = word + sym
                    if nxt in finals:
                        return nxt_word
                    if nxt not in visited:
                        visited.add(nxt)
                        queue.append((nxt, nxt_word))
        return None
