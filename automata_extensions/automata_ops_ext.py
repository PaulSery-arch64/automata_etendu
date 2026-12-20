from __future__ import annotations

from typing import Any, Dict, Set

from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.regex_ops_ext import complete_dfa, product_dfa


def complement_dfa(dfa: Any, sink_state: str = "⊥") -> ExtendedDFA:
    """Retourne le complément d'un DFA (en le complétant si nécessaire)."""
    comp = complete_dfa(dfa, sink_state=sink_state)
    new_finals: Set[Any] = set(comp.states) - set(comp.final_states)
    return ExtendedDFA(
        states=set(comp.states),
        input_symbols=set(comp.input_symbols),
        transitions={s: dict(edges) for s, edges in comp.transitions.items()},
        initial_state=comp.initial_state,
        final_states=new_finals,
    )


def union_dfa(dfa_a: Any, dfa_b: Any) -> ExtendedDFA:
    return product_dfa(dfa_a, dfa_b, mode="union")


def intersection_dfa(dfa_a: Any, dfa_b: Any) -> ExtendedDFA:
    return product_dfa(dfa_a, dfa_b, mode="intersection")


def difference_dfa(dfa_a: Any, dfa_b: Any) -> ExtendedDFA:
    return product_dfa(dfa_a, dfa_b, mode="difference")


def summarize_automaton(automaton: Any) -> Dict[str, Any]:
    """Résumé léger (utile pour CLI, logs ou rapports de TP)."""
    states = getattr(automaton, "states", ())
    alphabet = getattr(automaton, "input_symbols", ())
    finals = getattr(automaton, "final_states", ())
    return {
        "type": type(automaton).__name__,
        "num_states": len(states),
        "alphabet_size": len(alphabet),
        "num_finals": len(finals),
    }
