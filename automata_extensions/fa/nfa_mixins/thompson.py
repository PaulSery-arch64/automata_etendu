"""Construction NFA depuis une expression régulière."""

from __future__ import annotations


class ThompsonMixin:
    @classmethod
    def from_regex(cls, expr: str):
        from automata_extensions.regex.parser import parse_regex
        from automata_extensions.fa.nfa import ExtendedNFA

        ast = parse_regex(expr)
        nfa, start, finals = ast.to_nfa()
        return ExtendedNFA(
            states=set(nfa.states),
            input_symbols=set(nfa.input_symbols),
            transitions={q: {s: set(t) for s, t in m.items()} for q, m in nfa.transitions.items()},
            initial_state=start,
            final_states=set(finals),
        )
