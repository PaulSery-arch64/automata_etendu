from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Set, Tuple


def reverse_word(word: str) -> str:
    return word[::-1]


def reverse_dfa(dfa: Any) -> Dict[str, Any]:
    """Construit la structure d'un NFA miroir (inversé) à partir d'un DFA."""
    alphabet = set(dfa.input_symbols)
    states = set(dfa.states)
    transitions: Dict[Any, Dict[str, Set[Any]]] = {s: {a: set() for a in alphabet} for s in states}
    for src, edges in dfa.transitions.items():
        for sym, dst in edges.items():
            transitions.setdefault(dst, {}).setdefault(sym, set()).add(src)
    return {
        "states": states,
        "input_symbols": alphabet,
        "transitions": transitions,
        "initial_states": set(dfa.final_states),
        "final_state": dfa.initial_state,
    }


def complete_dfa(dfa: Any, sink_state: str = "⊥") -> Any:
    """Complète un DFA partiel avec un état puits explicite si nécessaire."""
    from automata_extensions.fa.dfa import ExtendedDFA

    alphabet = set(dfa.input_symbols)
    states = set(dfa.states)
    transitions: Dict[Any, Dict[str, Any]] = {
        s: dict(dfa.transitions.get(s, {})) for s in states
    }
    needs_sink = False
    for s in states:
        for sym in alphabet:
            if sym not in transitions[s]:
                transitions[s][sym] = sink_state
                needs_sink = True

    if needs_sink:
        states.add(sink_state)
        transitions[sink_state] = {sym: sink_state for sym in alphabet}

    return ExtendedDFA(
        states=states,
        input_symbols=alphabet,
        transitions=transitions,
        initial_state=dfa.initial_state,
        final_states=set(dfa.final_states),
    )


def product_dfa(dfa_a: Any, dfa_b: Any, mode: str = "intersection") -> Any:
    """Produit cartésien de deux DFA (intersection, union ou difference)."""
    from automata_extensions.fa.dfa import ExtendedDFA

    if mode not in {"intersection", "union", "difference"}:
        raise ValueError(f"Mode de produit non supporté : {mode!r}")

    a_comp = complete_dfa(dfa_a, sink_state="⊥_A")
    b_comp = complete_dfa(dfa_b, sink_state="⊥_B")
    alphabet = set(a_comp.input_symbols) | set(b_comp.input_symbols)

    start = (a_comp.initial_state, b_comp.initial_state)
    states = {(sa, sb) for sa in a_comp.states for sb in b_comp.states}
    transitions: Dict[Tuple[Any, Any], Dict[str, Tuple[Any, Any]]] = {}
    for sa, sb in states:
        transitions[(sa, sb)] = {
            sym: (
                a_comp.transitions[sa][sym],
                b_comp.transitions[sb][sym],
            )
            for sym in alphabet
        }

    finals: Set[Tuple[Any, Any]] = set()
    for sa, sb in states:
        in_a = sa in a_comp.final_states
        in_b = sb in b_comp.final_states
        if mode == "intersection" and (in_a and in_b):
            finals.add((sa, sb))
        elif mode == "union" and (in_a or in_b):
            finals.add((sa, sb))
        elif mode == "difference" and (in_a and not in_b):
            finals.add((sa, sb))

    return ExtendedDFA(
        states=states,
        input_symbols=alphabet,
        transitions=transitions,
        initial_state=start,
        final_states=finals,
    )


@dataclass(frozen=True)
class BrzozowskiNode:
    kind: str  # "empty", "eps", "sym", "union", "concat", "star"
    value: Optional[str] = None
    children: Tuple["BrzozowskiNode", ...] = ()


def brzozowski_derivative(node: BrzozowskiNode, symbol: str) -> BrzozowskiNode:
    """Dérivée de Brzozowski D_a(E) sur un AST minimal."""
    if node.kind in {"empty", "eps"}:
        return BrzozowskiNode("empty")
    if node.kind == "sym":
        return BrzozowskiNode("eps") if node.value == symbol else BrzozowskiNode("empty")
    if node.kind == "union":
        left = brzozowski_derivative(node.children[0], symbol)
        right = brzozowski_derivative(node.children[1], symbol)
        return _simplify_union(left, right)
    if node.kind == "concat":
        u, v = node.children
        du = brzozowski_derivative(u, symbol)
        left = _simplify_concat(du, v)
        if _nullable(u):
            dv = brzozowski_derivative(v, symbol)
            return _simplify_union(left, dv)
        return left
    if node.kind == "star":
        (u,) = node.children
        return _simplify_concat(brzozowski_derivative(u, symbol), node)
    raise ValueError(f"Nœud inconnu : {node.kind!r}")


def _nullable(node: BrzozowskiNode) -> bool:
    if node.kind == "eps" or node.kind == "star":
        return True
    if node.kind == "empty" or node.kind == "sym":
        return False
    if node.kind == "union":
        return _nullable(node.children[0]) or _nullable(node.children[1])
    if node.kind == "concat":
        return _nullable(node.children[0]) and _nullable(node.children[1])
    return False


def _simplify_union(a: BrzozowskiNode, b: BrzozowskiNode) -> BrzozowskiNode:
    if a.kind == "empty":
        return b
    if b.kind == "empty":
        return a
    if a == b:
        return a
    return BrzozowskiNode("union", children=(a, b))


def _simplify_concat(a: BrzozowskiNode, b: BrzozowskiNode) -> BrzozowskiNode:
    if a.kind == "empty" or b.kind == "empty":
        return BrzozowskiNode("empty")
    if a.kind == "eps":
        return b
    if b.kind == "eps":
        return a
    return BrzozowskiNode("concat", children=(a, b))
