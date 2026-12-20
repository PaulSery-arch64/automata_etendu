"""Extraction du plus grand sous-automate préfixe-clos."""

from __future__ import annotations

from typing import Dict, Set


class PrefixMixin:
    def largest_prefix_closed_subautomaton(self):
        from automata_extensions.fa.dfa import ExtendedDFA

        dfa = self.complete()
        finals: Set[str] = set(dfa.final_states)
        changed = True
        while changed:
            changed = False
            valid_states: Set[str] = set()
            for q in dfa.states:
                if q not in finals:
                    continue
                if all(dfa.transitions[q][s] in finals for s in dfa.input_symbols):
                    valid_states.add(q)
            if dfa.initial_state not in valid_states and dfa.initial_state in finals:
                valid_states.add(dfa.initial_state)
            if valid_states != finals:
                finals = valid_states
                changed = True

        if not finals:
            finals = {dfa.initial_state} if dfa.initial_state in dfa.final_states else set()

        new_trans: Dict[str, Dict[str, str]] = {q: dict(m) for q, m in dfa.transitions.items()}
        return ExtendedDFA(
            states=set(dfa.states),
            input_symbols=set(dfa.input_symbols),
            transitions=new_trans,
            initial_state=dfa.initial_state,
            final_states=finals,
            allow_partial=False,
        )
