from __future__ import annotations

from collections import deque
from typing import Any, Deque, Dict, FrozenSet, List, Optional, Set, Tuple


def minimize_dfa(dfa: Any) -> Any:
    """Reconstruit un ExtendedDFA minimal équivalent par partition de Hopcroft."""
    from automata_extensions.dfa_algorithms_ext import hopcroft_partition
    from automata_extensions.fa.dfa import ExtendedDFA

    blocks = hopcroft_partition(dfa)
    state_to_id: Dict[Any, str] = {}
    for idx, block in enumerate(blocks):
        name = f"M{idx}"
        for s in block:
            state_to_id[s] = name

    alphabet = set(dfa.input_symbols)
    states = {f"M{idx}" for idx in range(len(blocks))}
    transitions: Dict[str, Dict[str, str]] = {}
    for idx, block in enumerate(blocks):
        rep = next(iter(sorted(block, key=str)))
        transitions[f"M{idx}"] = {
            sym: state_to_id[dfa.transitions[rep][sym]]
            for sym in alphabet
            if sym in dfa.transitions.get(rep, {})
        }

    initial = state_to_id[dfa.initial_state]
    finals = {state_to_id[s] for s in dfa.final_states if s in state_to_id}
    return ExtendedDFA(
        states=states,
        input_symbols=alphabet,
        transitions=transitions,
        initial_state=initial,
        final_states=finals,
    )


def nfa_to_dfa_subset(nfa: Any) -> Any:
    """Construction des sous-ensembles (avec clôture ε/λ si présente) -> ExtendedDFA."""
    from automata_extensions.fa.dfa import ExtendedDFA

    alphabet = set(nfa.input_symbols)
    closures: Dict[Any, Set[Any]] = {}
    if hasattr(nfa, "_get_lambda_closures"):
        raw = nfa._get_lambda_closures()
        closures = {k: set(v) for k, v in raw.items()}

    def eps_closure(states: Set[Any]) -> FrozenSet[Any]:
        acc: Set[Any] = set(states)
        stack: List[Any] = list(states)
        while stack:
            cur = stack.pop()
            for nxt in closures.get(cur, ()):
                if nxt not in acc:
                    acc.add(nxt)
                    stack.append(nxt)
            for eps_key in ("", "ε", "λ"):
                for nxt in nfa.transitions.get(cur, {}).get(eps_key, ()):
                    if nxt not in acc:
                        acc.add(nxt)
                        stack.append(nxt)
        return frozenset(acc)

    def fmt(subset: FrozenSet[Any]) -> str:
        if not subset:
            return "∅"
        return "{" + ",".join(sorted(map(str, subset))) + "}"

    start_set = eps_closure({nfa.initial_state})
    queue: Deque[FrozenSet[Any]] = deque([start_set])
    visited: Set[FrozenSet[Any]] = {start_set}
    dfa_states: Set[str] = set()
    dfa_transitions: Dict[str, Dict[str, str]] = {}
    dfa_finals: Set[str] = set()

    while queue:
        cur = queue.popleft()
        cur_name = fmt(cur)
        dfa_states.add(cur_name)
        if cur & set(nfa.final_states):
            dfa_finals.add(cur_name)
        dfa_transitions[cur_name] = {}
        for sym in sorted(alphabet, key=str):
            moved: Set[Any] = set()
            for s in cur:
                moved.update(nfa.transitions.get(s, {}).get(sym, ()))
            nxt_set = eps_closure(moved)
            nxt_name = fmt(nxt_set)
            dfa_transitions[cur_name][sym] = nxt_name
            if nxt_set not in visited:
                visited.add(nxt_set)
                queue.append(nxt_set)

    return ExtendedDFA(
        states=dfa_states,
        input_symbols=alphabet,
        transitions=dfa_transitions,
        initial_state=fmt(start_set),
        final_states=dfa_finals,
    )


def has_cycle_dfa(dfa: Any) -> bool:
    """Détecte si le sous-graphe accessible du DFA contient au moins un cycle."""
    from automata_extensions.properties import reachable_states

    reach = reachable_states(dfa)
    state_color: Dict[Any, int] = {s: 0 for s in reach}

    def dfs(u: Any) -> bool:
        state_color[u] = 1
        for _, v in sorted(dfa.transitions.get(u, {}).items(), key=lambda kv: str(kv[0])):
            if v not in reach:
                continue
            if state_color[v] == 1:
                return True
            if state_color[v] == 0 and dfs(v):
                return True
        state_color[u] = 2
        return False

    return dfs(dfa.initial_state)
