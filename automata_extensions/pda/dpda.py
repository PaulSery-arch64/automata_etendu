"""Wrapper étendu autour de DPDA (automata-lib)."""

from __future__ import annotations

from typing import Iterable, List, Tuple

from automata.pda.dpda import DPDA


class ExtendedDPDA(DPDA):
    """DPDA avec helpers de trace et validation par lots."""

    def accepts_all(self, words: Iterable[str]) -> bool:
        return all(self.accepts_input(w) for w in words)

    def trace_input(self, word: str) -> Tuple[List[object], bool]:
        steps = list(self.read_input_stepwise(word))
        accepted = bool(steps) and steps[-1].state in self.final_states
        return steps, accepted
