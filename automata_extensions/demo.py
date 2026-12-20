"""Point d'entrée CLI pour la démonstration INF352."""

from __future__ import annotations

from automata_extensions.algebra import SyntacticMonoid
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA
from automata_extensions.grammar.grammar import ContextFreeGrammar
from automata_extensions.traces import trace_dfa


def main() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"0", "1"},
        transitions={
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )
    steps, ok = trace_dfa(dfa, "0101")
    monoid = SyntacticMonoid.from_dfa(dfa)
    nfa = ExtendedNFA.from_regex("(0|1)*1")
    cfg = ContextFreeGrammar(
        start="S",
        non_terminals={"S"},
        terminals={"a", "b"},
        productions={"S": {("a", "S", "b"), ("ε",)}},
    )
    print(f"DFA trace '0101': ok={ok}, steps={len(steps)}")
    print(f"SyntacticMonoid order={monoid.order}, aperiodic={monoid.is_aperiodic()}")
    print(f"NFA from_regex('(0|1)*1') accepts '101': {nfa.accepts_input('101')}")
    print(f"CFG CYK 'aabb': {cfg.cyk_accepts(['a', 'a', 'b', 'b'])}")


if __name__ == "__main__":
    main()
