"""Minimisation et classes d'équivalence DFA."""

from __future__ import annotations

from typing import FrozenSet, List


class HopcroftMixin:
    def minimize(self):
        return self.minimize_hopcroft()

    def is_minimal(self) -> bool:
        acc = self.accessible_states()
        minimized = self.minimize_hopcroft()
        return len(acc) == len(minimized.states)

    def equivalence_classes(self) -> List[FrozenSet[str]]:
        from automata_extensions.algebra.monoid import myhill_nerode_partition
        return myhill_nerode_partition(self)
