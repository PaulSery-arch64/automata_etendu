"""Monoïdes syntaxiques, partition de Myhill-Nerode, morphismes et apériodicité."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Callable, Dict, FrozenSet, List, Set, Tuple

from automata.fa.dfa import DFA


def myhill_nerode_partition(dfa: DFA) -> List[FrozenSet[str]]:
    """Partition des états accessibles selon l'équivalence de Myhill-Nerode."""
    minimized = dfa.minimize_hopcroft() if hasattr(dfa, "minimize_hopcroft") else dfa
    classes: Dict[str, Set[str]] = {q: set() for q in minimized.states}

    shortest_words: Dict[str, str] = {dfa.initial_state: ""}
    queue = deque([dfa.initial_state])
    while queue:
        u = queue.popleft()
        for sym in sorted(dfa.input_symbols):
            v = dfa.transitions[u][sym]
            if v not in shortest_words:
                shortest_words[v] = shortest_words[u] + sym
                queue.append(v)

    for q in sorted(shortest_words):
        word = shortest_words[q]
        rep = minimized.initial_state
        for sym in word:
            rep = minimized.transitions[rep][sym]
        classes.setdefault(rep, set()).add(q)

    return [frozenset(c) for c in classes.values() if c]


@dataclass(frozen=True)
class SyntacticMonoid:
    """Monoïde syntaxique d'un DFA (transformations sur l'ensemble d'états)."""

    dfa: DFA
    elements: Tuple[Tuple[Tuple[str, str], ...], ...]
    identity: Tuple[Tuple[str, str], ...]
    table: Dict[Tuple[Tuple[str, str], ...], Dict[Tuple[str, str], Tuple[str, str]]]

    @classmethod
    def from_dfa(cls, dfa: DFA) -> "SyntacticMonoid":
        states = sorted(dfa.states, key=str)
        symbols = sorted(dfa.input_symbols, key=str)
        identity = tuple((q, q) for q in states)

        def compose(
            f: Tuple[Tuple[str, str], ...], g: Tuple[Tuple[str, str], ...]
        ) -> Tuple[Tuple[str, str], ...]:
            map_g = dict(g)
            return tuple((q, map_g[target]) for q, target in f)

        seen: Set[Tuple[Tuple[str, str], ...]] = {identity}
        queue = deque([identity])
        gens = [tuple((q, dfa.transitions[q][s]) for q in states) for s in symbols]

        while queue:
            cur = queue.popleft()
            for g in gens:
                nxt = compose(cur, g)
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)

        ordered = sorted(seen)
        table: Dict[Tuple[Tuple[str, str], ...], Dict[Tuple[str, str], Tuple[str, str]]] = {}
        for a in ordered:
            table[a] = {}
            for b in ordered:
                table[a][b] = compose(a, b)

        return cls(dfa=dfa, elements=tuple(ordered), identity=identity, table=table)

    @property
    def order(self) -> int:
        return len(self.elements)

    def is_aperiodic(self, max_power: int = 32) -> bool:
        """Critère de Schützenberger / apériodicité (langage star-free)."""
        for elem in self.elements:
            cur = elem
            seen: List[Tuple[Tuple[str, str], ...]] = [cur]
            for _ in range(max_power):
                cur = self.table[cur][elem]
                if cur in seen:
                    cycle_len = len(seen) - seen.index(cur)
                    if cycle_len > 1:
                        return False
                    break
                seen.append(cur)
        return True

    def cayley_dict(self) -> Dict[int, Dict[int, int]]:
        idx = {e: i for i, e in enumerate(self.elements)}
        return {
            idx[a]: {idx[b]: idx[self.table[a][b]] for b in self.elements}
            for a in self.elements
        }


def is_morphism(
    op_a: Callable[[str, str], str],
    op_b: Callable[[str, str], str],
    domain: Iterable[str],
    mapping: Callable[[str], str],
) -> bool:
    """Vérifie φ(x · y) = φ(x) ∗ φ(y) sur un domaine fini."""
    items = list(domain)
    for x in items:
        for y in items:
            if mapping(op_a(x, y)) != op_b(mapping(x), mapping(y)):
                return False
    return True

TransitionMonoid = SyntacticMonoid
