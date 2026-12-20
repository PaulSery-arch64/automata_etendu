"""Wrapper étendu autour de DTM (automata-lib)."""

from __future__ import annotations

from typing import Iterable, List, Tuple

from automata.tm.dtm import DTM


class ExtendedDTM(DTM):
    """DTM avec helpers de trace bornée et validation par lots."""

    def accepts_all(self, words: Iterable[str]) -> bool:
        return all(self.accepts_input(w) for w in words)

    def trace_input(self, word: str, max_steps: int = 256) -> Tuple[List[object], bool]:
        steps: List[object] = []
        for idx, cfg in enumerate(self.read_input_stepwise(word)):
            steps.append(cfg)
            if idx >= max_steps:
                break
        accepted = bool(steps) and steps[-1].state in self.final_states
        return steps, accepted
