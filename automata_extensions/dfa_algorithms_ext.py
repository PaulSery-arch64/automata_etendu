from __future__ import annotations

from collections import deque
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Set, Tuple


def residual_language_words(dfa: Any, state: Any, max_length: int = 3) -> List[str]:
    """Énumère les mots courts acceptés à partir d'un état donné (résidu u^{-1}L)."""
    alphabet = sorted(dfa.input_symbols, key=str)
    out: List[str] = []
    q: deque[Tuple[Any, str]] = deque([(state, "")])
    while q:
        cur, word = q.popleft()
        if cur in dfa.final_states:
            out.append(word)
        if len(word) >= max_length:
            continue
        for sym in alphabet:
            nxt = dfa.transitions.get(cur, {}).get(sym)
            if nxt is not None:
                q.append((nxt, word + sym))
    return out


def hopcroft_partition(dfa: Any) -> List[FrozenSet[Any]]:
    """Partition minimale par raffinement de Moore/Hopcroft sur les états accessibles."""
    from automata_extensions.properties import reachable_states

    reach = reachable_states(dfa)
    alphabet = sorted(dfa.input_symbols, key=str)

    finals = frozenset(s for s in dfa.final_states if s in reach)
    non_finals = frozenset(s for s in reach if s not in finals)
    partition: List[FrozenSet[Any]] = [p for p in (finals, non_finals) if p]

    changed = True
    while changed:
        changed = False
        state_to_block: Dict[Any, int] = {}
        for idx, block in enumerate(partition):
            for s in block:
                state_to_block[s] = idx

        next_partition: List[FrozenSet[Any]] = []
        for block in partition:
            if len(block) <= 1:
                next_partition.append(block)
                continue
            groups: Dict[Tuple[int, ...], List[Any]] = {}
            for s in block:
                sig = tuple(state_to_block.get(dfa.transitions.get(s, {}).get(sym), -1) for sym in alphabet)
                groups.setdefault(sig, []).append(s)
            if len(groups) > 1:
                changed = True
            for members in groups.values():
                next_partition.append(frozenset(members))
        partition = next_partition

    return sorted(partition, key=lambda b: sorted(map(str, b)))


def are_isomorphic_dfa(dfa_a: Any, dfa_b: Any) -> bool:
    """Teste l'isomorphisme structurel via parcours BFS couplé sur les états accessibles."""
    if set(dfa_a.input_symbols) != set(dfa_b.input_symbols):
        return False
    alphabet = sorted(dfa_a.input_symbols, key=str)

    a_to_b: Dict[Any, Any] = {dfa_a.initial_state: dfa_b.initial_state}
    b_to_a: Dict[Any, Any] = {dfa_b.initial_state: dfa_a.initial_state}
    q: deque[Tuple[Any, Any]] = deque([(dfa_a.initial_state, dfa_b.initial_state)])

    while q:
        sa, sb = q.popleft()
        if (sa in dfa_a.final_states) != (sb in dfa_b.final_states):
            return False
        for sym in alphabet:
            na = dfa_a.transitions.get(sa, {}).get(sym)
            nb = dfa_b.transitions.get(sb, {}).get(sym)
            if (na is None) != (nb is None):
                return False
            if na is None:
                continue
            if na in a_to_b:
                if a_to_b[na] != nb:
                    return False
            else:
                if nb in b_to_a:
                    return False
                a_to_b[na] = nb
                b_to_a[nb] = na
                q.append((na, nb))

    from automata_extensions.properties import reachable_states

    return set(a_to_b.keys()) == reachable_states(dfa_a) and set(b_to_a.keys()) == reachable_states(dfa_b)


def dfa_trace_to_html(dfa: Any, word: str, title: str = "DFA Trace") -> str:
    """Génère un rapport HTML autonome (sans dépendance externe) pour visualiser la trace."""
    cur = dfa.initial_state
    rows = [f"<tr><td>0</td><td>ε</td><td>{cur}</td></tr>"]
    for step, sym in enumerate(word, start=1):
        cur = dfa.transitions.get(cur, {}).get(sym, "⊥")
        rows.append(f"<tr><td>{step}</td><td>{sym}</td><td>{cur}</td></tr>")
    accepted = cur in dfa.final_states
    badge = "ACCEPTED" if accepted else "REJECTED"
    body = "\n".join(rows)
    return (
        f"<!doctype html><html><head><meta charset='utf-8'><title>{title}</title></head>"
        f"<body><h2>{title} — {badge}</h2>"
        f"<table border='1' cellpadding='6'><tr><th>Step</th><th>Symbol</th><th>State</th></tr>"
        f"{body}</table></body></html>"
    )
