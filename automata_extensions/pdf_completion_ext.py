from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

try:
    from automata_extensions.conversions_ext import minimize_dfa
except ImportError:  # pragma: no cover
    minimize_dfa = None


def _epsilon_closure(nfa: Any, states: set) -> frozenset:
    stack = list(states)
    closure = set(states)
    while stack:
        cur = stack.pop()
        edges = nfa.transitions.get(cur, {})
        for eps_key in ("", "ε", None):
            for nxt in edges.get(eps_key, set()) or ():
                if nxt not in closure:
                    closure.add(nxt)
                    stack.append(nxt)
    return frozenset(closure)


def _determinize_nfa_fallback(nfa: Any) -> ExtendedDFA:
    start = _epsilon_closure(nfa, {nfa.initial_state})
    queue = [start]
    seen = {start}
    transitions: Dict[FrozenSet[Any], Dict[str, FrozenSet[Any]]] = {}
    symbols = [s for s in nfa.input_symbols if s not in ("", "ε", None)]

    while queue:
        cur = queue.pop(0)
        transitions[cur] = {}
        for sym in symbols:
            moved = set()
            for st in cur:
                moved.update(nfa.transitions.get(st, {}).get(sym, set()) or ())
            nxt = _epsilon_closure(nfa, moved)
            transitions[cur][sym] = nxt
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)

    finals = {st for st in seen if st & set(nfa.final_states)}
    return ExtendedDFA(
        states=set(seen),
        input_symbols=set(symbols),
        transitions=transitions,
        initial_state=start,
        final_states=finals,
        allow_partial=True,
    )
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA


@dataclass
class ParseTree:
    label: str
    children: List["ParseTree"] = field(default_factory=list)

    def to_text(self, indent: int = 0) -> str:
        prefix = "  " * indent
        lines = [f"{prefix}{self.label}"]
        for child in self.children:
            lines.append(child.to_text(indent + 1))
        return "\n".join(lines)


def find_distinguishing_word(dfa1: Any, dfa2: Any, max_steps: int = 10000) -> Optional[str]:
    """Retourne un mot minimal distinguant L(dfa1) et L(dfa2), ou None si équivalents."""
    alphabet = sorted(set(dfa1.input_symbols) | set(dfa2.input_symbols), key=str)
    start = (dfa1.initial_state, dfa2.initial_state)
    queue: deque[Tuple[Any, Any, str]] = deque([(start[0], start[1], "")])
    visited = {start}
    steps = 0

    def is_diff(s1: Any, s2: Any) -> bool:
        return (s1 in dfa1.final_states) != (s2 in dfa2.final_states)

    if is_diff(start[0], start[1]):
        return ""

    while queue and steps < max_steps:
        s1, s2, word = queue.popleft()
        steps += 1
        for sym in alphabet:
            n1 = dfa1.transitions.get(s1, {}).get(sym)
            n2 = dfa2.transitions.get(s2, {}).get(sym)
            if n1 is None or n2 is None:
                continue
            pair = (n1, n2)
            if pair in visited:
                continue
            nxt_word = word + str(sym)
            if is_diff(n1, n2):
                return nxt_word
            visited.add(pair)
            queue.append((n1, n2, nxt_word))
    return None


def reverse_dfa_to_nfa(dfa: Any) -> ExtendedNFA:
    """Renverse un DFA en NFA (nouvel état initial epsilon-lié aux états finaux)."""
    rev_transitions: Dict[Any, Dict[str, Any]] = {s: {} for s in dfa.states}
    for src, edges in dfa.transitions.items():
        for sym, dst in edges.items():
            rev_transitions.setdefault(dst, {}).setdefault(sym, set()).add(src)
    start_eps = set(dfa.final_states)
    nfa_transitions: Dict[Any, Dict[str, set]] = {
        s: {sym: set(dsts) for sym, dsts in edges.items()}
        for s, edges in rev_transitions.items()
    }
    init_state = "__rev_init__"
    while init_state in dfa.states:
        init_state += "_"
    nfa_transitions[init_state] = {"": start_eps} if start_eps else {}
    return ExtendedNFA(
        states=set(dfa.states) | {init_state},
        input_symbols=set(dfa.input_symbols),
        transitions=nfa_transitions,
        initial_state=init_state,
        final_states={dfa.initial_state},
    )


def brzozowski_dfa(dfa: Any) -> ExtendedDFA:
    """Algorithme de Brzozowski : reverse -> determinize -> reverse -> determinize -> minimize."""
    d1 = _determinize_nfa_fallback(reverse_dfa_to_nfa(dfa))
    d2 = _determinize_nfa_fallback(reverse_dfa_to_nfa(d1))
    return minimize_dfa(d2) if minimize_dfa is not None else d2
