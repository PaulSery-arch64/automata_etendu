"""Monoïdes de transition, monoïdes syntaxiques, Myhill-Nerode et morphismes."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Dict, FrozenSet, List, Set, Tuple

from automata.fa.dfa import DFA


def myhill_nerode_partition(dfa: DFA) -> List[FrozenSet[str]]:
    """Partition stable des états accessibles selon l'équivalence de Myhill-Nerode."""
    minimized = dfa.minimize_hopcroft() if hasattr(dfa, "minimize_hopcroft") else dfa
    classes: Dict[str, Set[str]] = {q: set() for q in minimized.states}
    for q in dfa.states:
        cur = dfa.initial_state
        visited = {cur: ""}
        queue = deque([cur])
        while queue:
            u = queue.popleft()
            for sym in sorted(dfa.input_symbols):
                v = dfa.transitions[u][sym]
                if v not in visited:
                    visited[v] = visited[u] + sym
                    queue.append(v)
        word = visited.get(q, "")
        rep = minimized.initial_state
        for sym in word:
            rep = minimized.transitions[rep][sym]
        classes.setdefault(rep, set()).add(q)
    return [frozenset(s) for s in classes.values() if s]


@dataclass(frozen=True)
class TransitionMonoid:
    states: FrozenSet[str]
    alphabet: FrozenSet[str]
    elements: FrozenSet[Tuple[Tuple[str, str], ...]]

    @classmethod
    def from_dfa(cls, dfa: DFA) -> "TransitionMonoid":
        states = sorted(dfa.states)
        identity = tuple((q, q) for q in states)
        elements: Set[Tuple[Tuple[str, str], ...]] = {identity}
        queue: deque[Tuple[Tuple[str, str], ...]] = deque([identity])

        def apply(fn: Tuple[Tuple[str, str], ...], sym: str) -> Tuple[Tuple[str, str], ...]:
            mapping = dict(fn)
            return tuple((q, dfa.transitions[mapping[q]][sym]) for q in states)

        while queue:
            cur = queue.popleft()
            for sym in sorted(dfa.input_symbols):
                nxt = apply(cur, sym)
                if nxt not in elements:
                    elements.add(nxt)
                    queue.append(nxt)

        return cls(
            states=frozenset(states),
            alphabet=frozenset(dfa.input_symbols),
            elements=frozenset(elements),
        )

    def compose(
        self,
        first: Tuple[Tuple[str, str], ...],
        second: Tuple[Tuple[str, str], ...],
    ) -> Tuple[Tuple[str, str], ...]:
        map_second = dict(second)
        return tuple((q, map_second[tgt]) for q, tgt in first)

    def is_aperiodic(self, max_power: int = 16) -> bool:
        for el in self.elements:
            cur = el
            found = False
            for n in range(1, max_power + 1):
                nxt = self.compose(cur, el)
                if nxt == cur:
                    found = True
                    break
                cur = nxt
            if not found:
                return False
        return True


@dataclass(frozen=True)
class SyntacticMonoid(TransitionMonoid):
    """Monoïde syntaxique calculé sur le DFA minimal."""

    @classmethod
    def from_dfa(cls, dfa: DFA) -> "SyntacticMonoid":
        min_dfa = dfa.minimize_hopcroft() if hasattr(dfa, "minimize_hopcroft") else dfa
        base = TransitionMonoid.from_dfa(min_dfa)
        return cls(
            states=base.states,
            alphabet=base.alphabet,
            elements=base.elements,
        )


def is_morphism(dfa_src: DFA, dfa_dst: DFA, state_map: Dict[str, str]) -> bool:
    """Vérifie si state_map préserve transitions, état initial et acceptation."""
    if state_map.get(dfa_src.initial_state) != dfa_dst.initial_state:
        return False
    for q in dfa_src.states:
        if q not in state_map:
            return False
        mapped_q = state_map[q]
        if (q in dfa_src.final_states) != (mapped_q in dfa_dst.final_states):
            return False
        for sym in dfa_src.input_symbols:
            t_src = dfa_src.transitions[q][sym]
            t_dst = dfa_dst.transitions[mapped_q][sym]
            if state_map.get(t_src) != t_dst:
                return False
    return True
