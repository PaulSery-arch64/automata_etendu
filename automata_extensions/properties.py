from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any, Callable, Deque, Dict, List, Optional, Set, Tuple


@dataclass(frozen=True)
class PumpingWitness:
    word: str
    pump_length: int
    reason: str


def _step_dfa(dfa: Any, state: Any, symbol: str) -> Any:
    return dfa.transitions[state][symbol]


def reachable_states(dfa: Any) -> Set[Any]:
    seen: Set[Any] = {dfa.initial_state}
    q: Deque[Any] = deque([dfa.initial_state])
    alphabet = sorted(dfa.input_symbols, key=str)
    while q:
        s = q.popleft()
        for sym in alphabet:
            nxt = _step_dfa(dfa, s, sym)
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return seen


def is_empty_dfa(dfa: Any) -> bool:
    return reachable_states(dfa).isdisjoint(dfa.final_states)


def is_finite_dfa(dfa: Any) -> bool:
    reach = reachable_states(dfa)
    live: Set[Any] = set(dfa.final_states) & reach
    alphabet = sorted(dfa.input_symbols, key=str)

    rev: Dict[Any, List[Any]] = {s: [] for s in reach}
    for s in reach:
        for sym in alphabet:
            t = _step_dfa(dfa, s, sym)
            if t in rev:
                rev[t].append(s)

    rq: Deque[Any] = deque(live)
    while rq:
        cur = rq.popleft()
        for prev in rev.get(cur, ()):
            if prev not in live:
                live.add(prev)
                rq.append(prev)

    if dfa.initial_state not in live:
        return True

    color: Dict[Any, int] = {s: 0 for s in live}

    def dfs(u: Any) -> bool:
        color[u] = 1
        for sym in alphabet:
            v = _step_dfa(dfa, u, sym)
            if v not in live:
                continue
            if color[v] == 1:
                return True
            if color[v] == 0 and dfs(v):
                return True
        color[u] = 2
        return False

    return not dfs(dfa.initial_state)


def find_equivalence_counterexample(dfa_a: Any, dfa_b: Any) -> Optional[str]:
    alphabet = sorted(set(dfa_a.input_symbols) | set(dfa_b.input_symbols), key=str)
    start = (dfa_a.initial_state, dfa_b.initial_state)
    queue: Deque[Tuple[Any, Any, str]] = deque([(start[0], start[1], "")])
    visited: Set[Tuple[Any, Any]] = {start}

    while queue:
        sa, sb, word = queue.popleft()
        if (sa in dfa_a.final_states) != (sb in dfa_b.final_states):
            return word
        for sym in alphabet:
            na = dfa_a.transitions.get(sa, {}).get(sym)
            nb = dfa_b.transitions.get(sb, {}).get(sym)
            if na is None or nb is None:
                continue
            pair = (na, nb)
            if pair not in visited:
                visited.add(pair)
                queue.append((na, nb, word + sym))
    return None


def are_equivalent_dfa(dfa_a: Any, dfa_b: Any) -> bool:
    return find_equivalence_counterexample(dfa_a, dfa_b) is None


def is_included_dfa(dfa_a: Any, dfa_b: Any) -> Optional[str]:
    alphabet = sorted(set(dfa_a.input_symbols) | set(dfa_b.input_symbols), key=str)
    start = (dfa_a.initial_state, dfa_b.initial_state)
    queue: Deque[Tuple[Any, Any, str]] = deque([(start[0], start[1], "")])
    visited: Set[Tuple[Any, Any]] = {start}

    while queue:
        sa, sb, word = queue.popleft()
        if (sa in dfa_a.final_states) and (sb not in dfa_b.final_states):
            return word
        for sym in alphabet:
            na = dfa_a.transitions.get(sa, {}).get(sym)
            nb = dfa_b.transitions.get(sb, {}).get(sym)
            if na is None or nb is None:
                continue
            pair = (na, nb)
            if pair not in visited:
                visited.add(pair)
                queue.append((na, nb, word + sym))
    return None


def pumping_check_dfa(
    dfa: Any,
    oracle: Callable[[str], bool],
    max_k: int = 3,
) -> Optional[PumpingWitness]:
    p = len(reachable_states(dfa))
    alphabet = sorted(dfa.input_symbols, key=str)
    queue: Deque[Tuple[Any, str]] = deque([(dfa.initial_state, "")])
    visited: Set[Any] = {dfa.initial_state}
    candidates: List[str] = []

    while queue and len(candidates) < 32:
        s, w = queue.popleft()
        if s in dfa.final_states and len(w) >= p:
            candidates.append(w)
        if len(w) > p + 4:
            continue
        for sym in alphabet:
            nxt = _step_dfa(dfa, s, sym)
            if nxt not in visited or len(w) < p:
                visited.add(nxt)
                queue.append((nxt, w + sym))

    for w in candidates:
        for i in range(len(w)):
            for j in range(i + 1, min(len(w), p) + 1):
                x, y, z = w[:i], w[i:j], w[j:]
                for k in range(max_k + 1):
                    candidate = x + (y * k) + z
                    if not oracle(candidate):
                        return PumpingWitness(
                            word=w,
                            pump_length=p,
                            reason=f"oracle rejected x·y^{k}·z = {candidate!r} (split=({x!r},{y!r},{z!r}))",
                        )
    return None
