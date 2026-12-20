"""Analyse structurelle et de langages pour les automates finis."""
from __future__ import annotations

import inspect
from collections import deque
from typing import AbstractSet, Any, FrozenSet, List, Set


class AnalyseMixin:
    """Mixin fournissant les algorithmes d'analyse génériques sur un automate fini."""

    def dfs_states(self, start_state: Any | None = None) -> List[Any]:
        """
        Parcourt les états atteignables en profondeur (DFS itératif) depuis `start_state`.

        Parameters
        ----------
        start_state : Any | None
            État de départ. Si `None`, utilise `self.initial_state`.

        Returns
        -------
        List[Any]
            Liste des états visités dans l'ordre du parcours DFS.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        origin = self.initial_state if start_state is None else start_state
        visited: Set[Any] = set()
        stack: List[Any] = [origin]
        order: List[Any] = []

        while stack:
            state = stack.pop()
            if state in visited:
                continue
            visited.add(state)
            order.append(state)

            # Empile les voisins de manière déterministe pour la lisibilité
            for symbol in sorted(self.input_symbols, key=str):
                targets = self._step_targets(state, symbol)
                for target in sorted(targets, key=str):
                    if target not in visited:
                        stack.append(target)

        return order

    def bfs_states(self, start_state: Any | None = None) -> List[Any]:
        """
        Parcourt les états atteignables en largeur (BFS) depuis `start_state`.

        Parameters
        ----------
        start_state : Any | None
            État de départ. Si `None`, utilise `self.initial_state`.

        Returns
        -------
        List[Any]
            Liste des états visités dans l'ordre du parcours BFS.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        origin = self.initial_state if start_state is None else start_state
        visited: Set[Any] = {origin}
        queue: deque[Any] = deque([origin])
        order: List[Any] = []

        while queue:
            state = queue.popleft()
            order.append(state)

            for symbol in sorted(self.input_symbols, key=str):
                targets = self._step_targets(state, symbol)
                for target in sorted(targets, key=str):
                    if target not in visited:
                        visited.add(target)
                        queue.append(target)

        return order

    def accessible_states(self) -> FrozenSet[Any]:
        """
        Calcule l'ensemble des états accessibles depuis l'état initial.

        Parameters
        ----------
        None

        Returns
        -------
        FrozenSet[Any]
            Ensemble immuable des états accessibles.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        return frozenset(self.bfs_states(self.initial_state))

    def is_accessible(self, state: Any) -> bool:
        """
        Indique si un état donné est accessible depuis l'état initial.

        Parameters
        ----------
        state : Any
            État à tester.

        Returns
        -------
        bool
            `True` si `state` est accessible, `False` sinon.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        return state in self.accessible_states()

    def coaccessible_states(self) -> FrozenSet[Any]:
        """
        Calcule l'ensemble des états coaccessibles (menant à au moins un état final).

        Parameters
        ----------
        None

        Returns
        -------
        FrozenSet[Any]
            Ensemble immuable des états coaccessibles.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        predecessors = self._build_reverse_graph()
        visited: Set[Any] = set(self.final_states)
        queue: deque[Any] = deque(self.final_states)

        while queue:
            current = queue.popleft()
            for pred in predecessors.get(current, ()):
                if pred not in visited:
                    visited.add(pred)
                    queue.append(pred)

        return frozenset(visited)

    def is_coaccessible(self, state: Any) -> bool:
        """
        Indique si un état donné peut atteindre au moins un état final.

        Parameters
        ----------
        state : Any
            État à tester.

        Returns
        -------
        bool
            `True` si `state` est coaccessible, `False` sinon.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        return state in self.coaccessible_states()

    def useful_states(self) -> FrozenSet[Any]:
        """
        Calcule l'ensemble des états utiles (à la fois accessibles et coaccessibles).

        Parameters
        ----------
        None

        Returns
        -------
        FrozenSet[Any]
            Intersection des états accessibles et coaccessibles.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        return self.accessible_states() & self.coaccessible_states()

    def is_trim(self) -> bool:
        """
        Teste si l'automate est émondé (tous ses états sont utiles).

        Parameters
        ----------
        None

        Returns
        -------
        bool
            `True` si tous les états de l'automate sont utiles, `False` sinon.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        return set(self.states) == set(self.useful_states())

    def trim(self):
        """
        Retourne un nouvel automate émondé restreint aux états utiles.

        Ne modifie jamais `self`.

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedFA
            Nouvel automate contenant uniquement les états utiles.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        kept: FrozenSet[Any] = self.useful_states()
        if not kept or self.initial_state not in kept:
            # Cas limite : aucun chemin de l'état initial vers un état final
            kept = frozenset({self.initial_state})

        filtered_transitions = self._filter_transitions(kept)
        filtered_finals = frozenset(q for q in self.final_states if q in kept)

        kwargs = {
            "states": kept,
            "input_symbols": set(self.input_symbols),
            "transitions": filtered_transitions,
            "initial_state": self.initial_state,
            "final_states": filtered_finals,
        }
        if "allow_partial" in inspect.signature(type(self).__init__).parameters:
            kwargs["allow_partial"] = True

        return type(self)(**kwargs)

    def is_empty(self) -> bool:
        """
        Décide si le langage reconnu par l'automate est vide.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            `True` si aucun état final n'est accessible, `False` sinon.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        return len(self.accessible_states() & set(self.final_states)) == 0

    def _step_targets(self, state: Any, symbol: Any) -> Set[Any]:
        """Retourne l'ensemble des états cibles directs depuis `state` pour `symbol`."""
        state_trans = self.transitions.get(state, {})
        if symbol not in state_trans:
            return set()
        raw_target = state_trans[symbol]
        if isinstance(raw_target, (set, frozenset)):
            return set(raw_target)
        return {raw_target}

    def _build_reverse_graph(self) -> dict[Any, Set[Any]]:
        """Construit le graphe inverse des prédécesseurs directs pour chaque état."""
        reverse: dict[Any, Set[Any]] = {state: set() for state in self.states}
        for src in self.states:
            for symbol in self.input_symbols:
                for dst in self._step_targets(src, symbol):
                    reverse.setdefault(dst, set()).add(src)
        return reverse

    def _filter_transitions(self, allowed_states: AbstractSet[Any]) -> dict[Any, Any]:
        """Filtre la table de transitions en conservant uniquement les états autorisés."""
        new_transitions: dict[Any, Any] = {}
        for src in allowed_states:
            state_trans = self.transitions.get(src, {})
            new_state_trans: dict[Any, Any] = {}
            for symbol, target in state_trans.items():
                if isinstance(target, (set, frozenset)):
                    kept_targets = {q for q in target if q in allowed_states}
                    new_state_trans[symbol] = kept_targets
                elif target in allowed_states:
                    new_state_trans[symbol] = target
            new_transitions[src] = new_state_trans
        return new_transitions
    
    def is_complete(self) -> bool:
        """
        Vérifie si chaque état possède au moins une transition pour chaque symbole.

        Returns
        -------
        bool
            `True` si l'automate est complet, `False` sinon.

        Complexity
        ----------
        O(|Q| * |Σ|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        for state in self.states:
            for symbol in self.input_symbols:
                if len(self._step_targets(state, symbol)) == 0:
                    return False
        return True

    def complete(self, sink_state: Any = "__sink__"):
        """
        Retourne un nouvel automate complet en ajoutant un état puits si nécessaire.

        Complexity
        ----------
        O(|Q| * |Σ|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        if self.is_complete():
            return type(self)(
                states=set(self.states),
                input_symbols=set(self.input_symbols),
                transitions=self._filter_transitions(self.states),
                initial_state=self.initial_state,
                final_states=set(self.final_states),
            )

        sink = sink_state
        while sink in self.states:
            sink = f"{sink}_"

        sample_sym = next(iter(self.input_symbols), None)
        sample_target = self.transitions.get(self.initial_state, {}).get(sample_sym)
        is_nfa_like = isinstance(sample_target, (set, frozenset))

        new_states = set(self.states) | {sink}
        new_transitions = self._filter_transitions(self.states)

        for state in self.states:
            new_transitions.setdefault(state, {})
            for symbol in self.input_symbols:
                if len(self._step_targets(state, symbol)) == 0:
                    new_transitions[state][symbol] = {sink} if is_nfa_like else sink

        new_transitions[sink] = {
            symbol: ({sink} if is_nfa_like else sink)
            for symbol in self.input_symbols
        }

        kwargs = {
            "states": new_states,
            "input_symbols": set(self.input_symbols),
            "transitions": new_transitions,
            "initial_state": self.initial_state,
            "final_states": set(self.final_states),
        }
        if "allow_partial" in inspect.signature(type(self).__init__).parameters:
            kwargs["allow_partial"] = False

        return type(self)(**kwargs)

    def complement(self):
        """
        Retourne le complément de l'automate (complétion préalable puis inversion des finaux).

        Complexity
        ----------
        O(|Q| * |Σ|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        completed = self.complete()
        new_finals = set(completed.states) - set(completed.final_states)
        kwargs = {
            "states": set(completed.states),
            "input_symbols": set(completed.input_symbols),
            "transitions": completed._filter_transitions(completed.states),
            "initial_state": completed.initial_state,
            "final_states": new_finals,
        }
        if "allow_partial" in inspect.signature(type(self).__init__).parameters:
            kwargs["allow_partial"] = False
        return type(self)(**kwargs)

    def strongly_connected_components(self) -> List[FrozenSet[Any]]:
        """
        Calcule les composantes fortement connexes (algorithme de Tarjan).

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Tarjan (1972), Depth-first search and linear graph algorithms.
        """
        index = 0
        indices: dict[Any, int] = {}
        lowlink: dict[Any, int] = {}
        stack: List[Any] = []
        on_stack: Set[Any] = set()
        sccs: List[FrozenSet[Any]] = []

        def strongconnect(state: Any) -> None:
            nonlocal index
            indices[state] = index
            lowlink[state] = index
            index += 1
            stack.append(state)
            on_stack.add(state)

            for symbol in sorted(self.input_symbols, key=str):
                for target in sorted(self._step_targets(state, symbol), key=str):
                    if target not in indices:
                        strongconnect(target)
                        lowlink[state] = min(lowlink[state], lowlink[target])
                    elif target in on_stack:
                        lowlink[state] = min(lowlink[state], indices[target])

            if lowlink[state] == indices[state]:
                component: Set[Any] = set()
                while True:
                    node = stack.pop()
                    on_stack.remove(node)
                    component.add(node)
                    if node == state:
                        break
                sccs.append(frozenset(component))

        for q in sorted(self.states, key=str):
            if q not in indices:
                strongconnect(q)

        return sccs

    def has_cycle(self, start_state: Any | None = None) -> bool:
        """
        Détecte l'existence d'un cycle dans le sous-graphe accessible depuis `start_state`.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Cormen et al., Introduction to Algorithms.
        """
        origin = self.initial_state if start_state is None else start_state
        reachable = set(self.dfs_states(origin))
        white, gray, black = 0, 1, 2
        color = {q: white for q in reachable}

        def dfs(u: Any) -> bool:
            color[u] = gray
            for symbol in sorted(self.input_symbols, key=str):
                for v in sorted(self._step_targets(u, symbol), key=str):
                    if v not in color:
                        continue
                    if color[v] == gray:
                        return True
                    if color[v] == white and dfs(v):
                        return True
            color[u] = black
            return False

        return dfs(origin) if origin in color else False

    def product(self, other, mode: str = "intersection"):
        """
        Produit cartésien paresseux de deux automates finis (DFA étendus).

        Parameters
        ----------
        other : ExtendedDFA
            Second automate à comparer/combiner.
        mode : str
            "intersection", "union" ou "difference".

        Returns
        -------
        ExtendedDFA
            Nouvel automate produit accessible depuis `(self.initial_state, other.initial_state)`.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Σ|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory.
        """
        from automata_extensions.fa.dfa import ExtendedDFA

        if set(self.input_symbols) != set(other.input_symbols):
            raise ValueError("Les deux automates doivent avoir le même alphabet input_symbols.")

        left = self.complete() if not self.is_complete() else self
        right = other.complete() if not other.is_complete() else other

        start = (left.initial_state, right.initial_state)
        visited: Set[tuple[Any, Any]] = {start}
        queue: deque[tuple[Any, Any]] = deque([start])
        transitions: dict[tuple[Any, Any], dict[Any, tuple[Any, Any]]] = {}

        while queue:
            q1, q2 = queue.popleft()
            transitions[(q1, q2)] = {}
            for sym in sorted(left.input_symbols, key=str):
                t1 = next(iter(left._step_targets(q1, sym)))
                t2 = next(iter(right._step_targets(q2, sym)))
                pair = (t1, t2)
                transitions[(q1, q2)][sym] = pair
                if pair not in visited:
                    visited.add(pair)
                    queue.append(pair)

        finals: Set[tuple[Any, Any]] = set()
        for q1, q2 in visited:
            f1 = q1 in left.final_states
            f2 = q2 in right.final_states
            if mode == "intersection" and (f1 and f2):
                finals.add((q1, q2))
            elif mode == "union" and (f1 or f2):
                finals.add((q1, q2))
            elif mode == "difference" and (f1 and not f2):
                finals.add((q1, q2))

        if mode not in {"intersection", "union", "difference"}:
            raise ValueError(f"Mode inconnu : {mode}")

        return ExtendedDFA(
            states=visited,
            input_symbols=set(left.input_symbols),
            transitions=transitions,
            initial_state=start,
            final_states=finals,
        )

    def intersection(self, other):
        """Retourne l'automate reconnaissant L(self) ∩ L(other)."""
        return self.product(other, mode="intersection")

    def language_subset(self, other) -> bool:
        """
        Teste si L(self) ⊆ L(other), i.e. L(self) ∩ ¬L(other) = ∅.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Σ|)
        """
        if set(self.input_symbols) != set(other.input_symbols):
            raise ValueError("Les deux automates doivent avoir le même alphabet input_symbols.")
        other_comp = other.complement()
        inter = self.product(other_comp, mode="intersection")
        return inter.is_empty()

    def is_equivalent(self, other) -> bool:
        """
        Teste l'équivalence de langages : L(self) == L(other).

        Complexity
        ----------
        O(|Q1| * |Q2| * |Σ|)
        """
        return self.language_subset(other) and other.language_subset(self)

    def minimize_hopcroft(self):
        """
        Minimise un DFA étendu par partitionnement de Moore/Hopcroft (version pédagogique).

        Returns
        -------
        ExtendedDFA
            DFA minimal équivalent (états renommés en chaînes `P0`, `P1`, ...).

        Complexity
        ----------
        O(|Σ| * |Q|^2) pour la boucle de raffinement pédagogique.
        """
        from automata_extensions.fa.dfa import ExtendedDFA

        dfa = self.complete() if not self.is_complete() else self
        reach = set(dfa.accessible_states())
        finals = reach & set(dfa.final_states)
        non_finals = reach - finals

        partitions: List[Set[Any]] = [p for p in (finals, non_finals) if p]

        def block_of(state: Any) -> int:
            for idx, block in enumerate(partitions):
                if state in block:
                    return idx
            raise KeyError(state)

        changed = True
        while changed:
            changed = False
            new_partitions: List[Set[Any]] = []
            for block in partitions:
                signatures: dict[tuple[int, ...], Set[Any]] = {}
                for q in sorted(block, key=str):
                    sig = tuple(
                        block_of(next(iter(dfa._step_targets(q, sym))))
                        for sym in sorted(dfa.input_symbols, key=str)
                    )
                    signatures.setdefault(sig, set()).add(q)
                if len(signatures) > 1:
                    changed = True
                new_partitions.extend(signatures.values())
            partitions = new_partitions

        names = {f"P{i}": block for i, block in enumerate(partitions)}
        state_to_name = {q: name for name, block in names.items() for q in block}

        new_transitions: dict[str, dict[Any, str]] = {}
        for name, block in names.items():
            rep = next(iter(block))
            new_transitions[name] = {
                sym: state_to_name[next(iter(dfa._step_targets(rep, sym)))]
                for sym in dfa.input_symbols
            }

        return ExtendedDFA(
            states=set(names.keys()),
            input_symbols=set(dfa.input_symbols),
            transitions=new_transitions,
            initial_state=state_to_name[dfa.initial_state],
            final_states={name for name, block in names.items() if block & finals},
        )