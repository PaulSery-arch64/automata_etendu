"""Analyse de graphes, propriétés et relations sur les automates finis."""

from __future__ import annotations

from collections import deque
from typing import Dict, FrozenSet, Iterable, List, Optional, Set, Tuple

from automata.fa.dfa import DFA


class AnalyseMixin:
    """Mixin pur (sans __init__) fournissant les algorithmes d'analyse FA."""

    def _transition_targets(self, state: str, symbol: str) -> Set[str]:
        transitions = getattr(self, "transitions", {})
        if state not in transitions:
            return set()
        mapping = transitions[state]
        if symbol not in mapping:
            return set()
        target = mapping[symbol]
        if isinstance(target, (set, frozenset)):
            return set(target)
        return {target}

    def _all_successors(self, state: str) -> Set[str]:
        result: Set[str] = set()
        transitions = getattr(self, "transitions", {})
        if state not in transitions:
            return result
        for sym, target in transitions[state].items():
            if sym == "":
                continue
            if isinstance(target, (set, frozenset)):
                result.update(target)
            else:
                result.add(target)
        return result

    def predecessors(self, state: str) -> FrozenSet[str]:
        """Retourne l'ensemble des prédécesseurs directs d'un état."""
        states: Set[str] = set(getattr(self, "states", set()))
        preds = {q for q in states if state in self._all_successors(q)}
        return frozenset(preds)

    def dfs_states(self, start: Optional[str] = None, *, recursive: bool = False) -> List[str]:
        """Parcours DFS (itératif ou récursif) depuis start (défaut: initial_state)."""
        root = getattr(self, "initial_state", None) if start is None else start
        visited: Set[str] = set()
        order: List[str] = []

        if recursive:
            def _visit(q: str) -> None:
                if q in visited:
                    return
                visited.add(q)
                order.append(q)
                for nxt in sorted(self._all_successors(q)):
                    _visit(nxt)

            _visit(root)
            return order

        stack: List[str] = [root]
        while stack:
            q = stack.pop()
            if q in visited:
                continue
            visited.add(q)
            order.append(q)
            for nxt in sorted(self._all_successors(q), reverse=True):
                if nxt not in visited:
                    stack.append(nxt)
        return order

    def bfs_states(self, start: Optional[str] = None) -> List[str]:
        """Parcours BFS depuis start (défaut: initial_state)."""
        root = getattr(self, "initial_state", None) if start is None else start
        visited: Set[str] = {root}
        order: List[str] = []
        queue: deque[str] = deque([root])
        while queue:
            q = queue.popleft()
            order.append(q)
            for nxt in sorted(self._all_successors(q)):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        return order

    def reachable_from(self, state: str) -> FrozenSet[str]:
        """Ensemble des états atteignables depuis un état donné."""
        return frozenset(self.bfs_states(state))

    def accessible_states(self) -> FrozenSet[str]:
        """États accessibles depuis l'état initial. Complexité : O(|Q| + |E|)."""
        return frozenset(self.bfs_states(getattr(self, "initial_state", None)))

    def is_accessible(self, state: str) -> bool:
        return state in self.accessible_states()

    def coaccessible_states(self) -> FrozenSet[str]:
        """États coaccessibles (pouvant atteindre au moins un état final)."""
        finals: Set[str] = set(getattr(self, "final_states", set()))
        rev_adj: Dict[str, Set[str]] = {q: set() for q in getattr(self, "states", set())}
        for q in rev_adj:
            for nxt in self._all_successors(q):
                rev_adj.setdefault(nxt, set()).add(q)

        visited: Set[str] = set(finals)
        queue: deque[str] = deque(finals)
        while queue:
            q = queue.popleft()
            for pred in rev_adj.get(q, set()):
                if pred not in visited:
                    visited.add(pred)
                    queue.append(pred)
        return frozenset(visited)

    def is_coaccessible(self, state: str) -> bool:
        return state in self.coaccessible_states()

    def useful_states(self) -> FrozenSet[str]:
        return self.accessible_states() & self.coaccessible_states()

    def is_trim(self) -> bool:
        return set(getattr(self, "states", set())) == set(self.useful_states())

    def strongly_connected_components(self) -> List[FrozenSet[str]]:
        """Composantes fortement connexes (algorithme de Tarjan)."""
        index_counter = 0
        indices: Dict[str, int] = {}
        lowlink: Dict[str, int] = {}
        stack: List[str] = []
        on_stack: Set[str] = set()
        sccs: List[FrozenSet[str]] = []

        def strongconnect(node: str) -> None:
            nonlocal index_counter
            indices[node] = index_counter
            lowlink[node] = index_counter
            index_counter += 1
            stack.append(node)
            on_stack.add(node)

            for succ in sorted(self._all_successors(node)):
                if succ not in indices:
                    strongconnect(succ)
                    lowlink[node] = min(lowlink[node], lowlink[succ])
                elif succ in on_stack:
                    lowlink[node] = min(lowlink[node], indices[succ])

            if lowlink[node] == indices[node]:
                comp: Set[str] = set()
                while True:
                    w = stack.pop()
                    on_stack.remove(w)
                    comp.add(w)
                    if w == node:
                        break
                sccs.append(frozenset(comp))

        for q in sorted(getattr(self, "states", set())):
            if q not in indices:
                strongconnect(q)
        return sccs

    def has_cycle(self, start: Optional[str] = None) -> bool:
        """Détecte un cycle dans le sous-graphe accessible depuis start."""
        root = getattr(self, "initial_state", None) if start is None else start
        state_color: Dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

        def dfs(q: str) -> bool:
            state_color[q] = 1
            for nxt in sorted(self._all_successors(q)):
                color = state_color.get(nxt, 0)
                if color == 1:
                    return True
                if color == 0 and dfs(nxt):
                    return True
            state_color[q] = 2
            return False

        return dfs(root)

    def is_empty(self) -> bool:
        finals = set(getattr(self, "final_states", set()))
        return len(self.accessible_states() & finals) == 0

    def is_finite(self) -> bool:
        """Décide si le langage reconnu est fini (absence de cycle utile)."""
        useful = self.useful_states()
        if not useful:
            return True
        for q in useful:
            if q in self._all_successors(q):
                return False
        sccs = self.strongly_connected_components()
        for comp in sccs:
            useful_comp = comp & useful
            if len(useful_comp) > 1:
                return False
        return True

    def is_complete(self) -> bool:
        symbols = set(getattr(self, "input_symbols", set()))
        transitions = getattr(self, "transitions", {})
        for q in getattr(self, "states", set()):
            mapping = transitions.get(q, {})
            for sym in symbols:
                targets = mapping.get(sym)
                if targets is None:
                    return False
                if isinstance(targets, (set, frozenset)) and len(targets) == 0:
                    return False
        return True

    def is_deterministic(self) -> bool:
        transitions = getattr(self, "transitions", {})
        symbols = set(getattr(self, "input_symbols", set()))
        for q in getattr(self, "states", set()):
            mapping = transitions.get(q, {})
            if "" in mapping and mapping[""]:
                return False
            for sym in symbols:
                targets = mapping.get(sym)
                if isinstance(targets, (set, frozenset)) and len(targets) > 1:
                    return False
        return True

    def is_prefix_closed(self) -> bool:
        """Vérifie si tous les états utiles sont accepteurs."""
        finals = set(getattr(self, "final_states", set()))
        return self.useful_states().issubset(finals)

    def _as_dfa(self) -> DFA:
        if isinstance(self, DFA):
            return self
        if hasattr(self, "determinize"):
            return self.determinize()
        raise TypeError("Conversion en DFA non disponible pour cet automate.")

    def is_universal(self) -> bool:
        dfa = self._as_dfa().complete()
        comp = dfa.complement()
        return comp.is_empty()

    def language_subset(self, other: "AnalyseMixin") -> bool:
        """Teste L(self) ⊆ L(other) via L(self) ∩ compl(L(other)) = ∅."""
        dfa_self = self._as_dfa().complete()
        dfa_other = other._as_dfa().complete()
        inter = dfa_self.intersection(dfa_other.complement())
        return inter.is_empty()

    def language_equals(self, other: "AnalyseMixin") -> bool:
        return self.language_subset(other) and other.language_subset(self)

    def is_equivalent(self, other: "AnalyseMixin") -> bool:
        return self.language_equals(other)

    def language_disjoint(self, other: "AnalyseMixin") -> bool:
        dfa_self = self._as_dfa().complete()
        dfa_other = other._as_dfa().complete()
        return dfa_self.intersection(dfa_other).is_empty()

    def counterexample(self, other: "AnalyseMixin") -> Optional[str]:
        """Retourne un mot dans (L1 Δ L2) si les langages diffèrent, sinon None."""
        dfa1 = self._as_dfa().complete()
        dfa2 = other._as_dfa().complete()
        symbols = sorted(set(dfa1.input_symbols) | set(dfa2.input_symbols))

        start = (dfa1.initial_state, dfa2.initial_state)
        queue: deque[Tuple[Tuple[str, str], str]] = deque([(start, "")])
        visited = {start}

        def accepts_pair(pair: Tuple[str, str]) -> bool:
            a = pair[0] in dfa1.final_states
            b = pair[1] in dfa2.final_states
            return a != b

        if accepts_pair(start):
            return ""

        while queue:
            (q1, q2), word = queue.popleft()
            for sym in symbols:
                n1 = dfa1.transitions.get(q1, {}).get(sym)
                n2 = dfa2.transitions.get(q2, {}).get(sym)
                if n1 is None or n2 is None:
                    continue
                nxt_word = word + sym
                pair = (n1, n2)
                if accepts_pair(pair):
                    return nxt_word
                if pair not in visited:
                    visited.add(pair)
                    queue.append((pair, nxt_word))
        return None

    def is_isomorphic(self, other: "AnalyseMixin") -> bool:
        """Teste l'isomorphisme de graphes/DFA modulo renommage des états."""
        dfa1 = self._as_dfa()
        dfa2 = other._as_dfa()
        if set(dfa1.input_symbols) != set(dfa2.input_symbols):
            return False
        if len(dfa1.states) != len(dfa2.states) or len(dfa1.final_states) != len(dfa2.final_states):
            return False

        mapping: Dict[str, str] = {dfa1.initial_state: dfa2.initial_state}
        used: Set[str] = {dfa2.initial_state}
        queue: deque[str] = deque([dfa1.initial_state])

        while queue:
            q1 = queue.popleft()
            q2 = mapping[q1]
            if (q1 in dfa1.final_states) != (q2 in dfa2.final_states):
                return False
            for sym in dfa1.input_symbols:
                t1 = dfa1.transitions.get(q1, {}).get(sym)
                t2 = dfa2.transitions.get(q2, {}).get(sym)
                if (t1 is None) != (t2 is None):
                    return False
                if t1 is None or t2 is None:
                    continue
                if t1 in mapping:
                    if mapping[t1] != t2:
                        return False
                else:
                    if t2 in used:
                        return False
                    mapping[t1] = t2
                    used.add(t2)
                    queue.append(t1)
        return len(mapping) == len(dfa1.states)
