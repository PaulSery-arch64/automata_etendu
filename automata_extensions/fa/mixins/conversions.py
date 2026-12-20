"""Conversions et transformations pour les automates finis."""

from __future__ import annotations

from typing import Any, Dict, Set


class ConversionsMixin:
    """Mixin dédié aux conversions et transformations d'automates finis."""

    def reverse(self):
        """
        Retourne l'automate miroir (NFA étendu) : transitions inversées,
        nouvel état initial relié aux anciens états finaux via transitions vides/epsilon.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        from automata_extensions.fa.nfa import ExtendedNFA

        new_initial = "__rev_init__"
        while new_initial in self.states:
            new_initial = f"{new_initial}_"

        states: Set[Any] = set(self.states) | {new_initial}
        transitions: Dict[Any, Dict[str, Set[Any]]] = {
            q: {sym: set() for sym in self.input_symbols} for q in states
        }
        transitions[new_initial][""] = set(self.final_states)

        for src in self.states:
            src_trans = self.transitions.get(src, {})
            for sym in self.input_symbols:
                raw = src_trans.get(sym)
                targets = set(raw) if isinstance(raw, (set, frozenset)) else ({raw} if raw is not None else set())
                for dst in targets:
                    transitions.setdefault(dst, {}).setdefault(sym, set()).add(src)

        return ExtendedNFA(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=new_initial,
            final_states={self.initial_state},
        )