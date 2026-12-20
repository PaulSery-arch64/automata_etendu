from __future__ import annotations

from collections import deque
from typing import Any, Deque, Dict, List, Set, Tuple


def coaccessible_states(dfa: Any) -> Set[Any]:
    alphabet = sorted(dfa.input_symbols, key=str)
    rev: Dict[Any, List[Any]] = {s: [] for s in dfa.states}
    for src, edges in dfa.transitions.items():
        for sym in alphabet:
            if sym in edges:
                rev.setdefault(edges[sym], []).append(src)

    seen: Set[Any] = set(dfa.final_states)
    q: Deque[Any] = deque(seen)
    while q:
        cur = q.popleft()
        for prev in rev.get(cur, ()):
            if prev not in seen:
                seen.add(prev)
                q.append(prev)
    return seen


def trim_states(dfa: Any) -> Set[Any]:
    from automata_extensions.properties import reachable_states

    return reachable_states(dfa) & coaccessible_states(dfa)


def is_complete_dfa(dfa: Any) -> bool:
    alphabet = set(dfa.input_symbols)
    for s in dfa.states:
        edges = dfa.transitions.get(s, {})
        if not alphabet.issubset(edges.keys()):
            return False
    return True


def scc_count_dfa(dfa: Any) -> int:
    """Tarjan SCC sur le graphe des transitions du DFA."""
    index = 0
    indices: Dict[Any, int] = {}
    lowlink: Dict[Any, int] = {}
    stack: List[Any] = []
    on_stack: Set[Any] = set()
    count = 0

    def strongconnect(v: Any) -> None:
        nonlocal index, count
        indices[v] = index
        lowlink[v] = index
        index += 1
        stack.append(v)
        on_stack.add(v)

        for _, w in sorted(dfa.transitions.get(v, {}).items(), key=lambda kv: str(kv[0])):
            if w not in indices:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], indices[w])

        if lowlink[v] == indices[v]:
            count += 1
            while True:
                w = stack.pop()
                on_stack.remove(w)
                if w == v:
                    break

    for s in sorted(dfa.states, key=str):
        if s not in indices:
            strongconnect(s)
    return count


def enumerate_accepted_words(dfa: Any, max_length: int = 4, limit: int = 50) -> List[str]:
    alphabet = sorted(dfa.input_symbols, key=str)
    out: List[str] = []
    q: Deque[Tuple[Any, str]] = deque([(dfa.initial_state, "")])
    while q and len(out) < limit:
        state, word = q.popleft()
        if state in dfa.final_states:
            out.append(word)
        if len(word) >= max_length:
            continue
        for sym in alphabet:
            nxt = dfa.transitions.get(state, {}).get(sym)
            if nxt is not None:
                q.append((nxt, word + sym))
    return out
