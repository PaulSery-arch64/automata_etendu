"""ExtendedDFA : DFA de automata-lib enrichi par mixins."""

from __future__ import annotations

from typing import Dict, Set

from automata.fa.dfa import DFA

from automata_extensions.fa.base import ExtendedFA


class ExtendedDFA(ExtendedFA, DFA):
    """Automate fini déterministe étendu et immuable."""

    def _with_alphabet(self, new_symbols: Set[str]) -> "ExtendedDFA":
        symbols = set(self.input_symbols) | set(new_symbols)
        return ExtendedDFA(
            states=set(self.states),
            input_symbols=symbols,
            transitions={q: dict(m) for q, m in self.transitions.items()},
            initial_state=self.initial_state,
            final_states=set(self.final_states),
            allow_partial=self.allow_partial,
        )
