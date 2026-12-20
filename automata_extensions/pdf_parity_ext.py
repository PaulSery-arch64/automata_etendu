from __future__ import annotations
from typing import Any, Dict, FrozenSet, List, Set, Tuple
from automata_extensions.analysis_ext import coaccessible_states
from automata_extensions.automata_ops_ext import complement_dfa
from automata_extensions.dfa_algorithms_ext import hopcroft_partition
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.properties import is_empty_dfa, reachable_states

def is_universal_dfa(dfa: Any) -> bool:
    return is_empty_dfa(complement_dfa(dfa))

def is_infinite_dfa(dfa: Any) -> bool:
    useful = reachable_states(dfa) & coaccessible_states(dfa)
    if not useful:
        return False
    color: Dict[Any, int] = {s: 0 for s in useful}
    def dfs(u: Any) -> bool:
        color[u] = 1
        for _, v in sorted(dfa.transitions.get(u, {}).items(), key=lambda kv: str(kv[0])):
            if v not in useful:
                continue
            if color[v] == 1 or (color[v] == 0 and dfs(v)):
                return True
        color[u] = 2
        return False
    start = dfa.initial_state if dfa.initial_state in useful else next(iter(useful))
    return dfs(start)

def prefix_closed_subautomaton(dfa: Any) -> ExtendedDFA:
    useful = reachable_states(dfa) & coaccessible_states(dfa)
    states = set(useful) if useful else {dfa.initial_state}
    transitions = {
        s: {sym: dst for sym, dst in dfa.transitions.get(s, {}).items() if dst in states}
        for s in states
    }
    finals = {s for s in dfa.final_states if s in states}
    return ExtendedDFA(
        states=states, input_symbols=set(dfa.input_symbols),
        transitions=transitions, initial_state=dfa.initial_state,
        final_states=finals, allow_partial=True,
    )

def shuffle_words(u: str, v: str, limit: int = 256) -> List[str]:
    results: Set[str] = set()
    def bt(i: int, j: int, acc: List[str]) -> None:
        if len(results) >= limit:
            return
        if i == len(u) and j == len(v):
            results.add("".join(acc))
            return
        if i < len(u):
            acc.append(u[i]); bt(i + 1, j, acc); acc.pop()
        if j < len(v):
            acc.append(v[j]); bt(i, j + 1, acc); acc.pop()
    bt(0, 0, [])
    return sorted(results)

def myhill_nerode_classes(dfa: Any) -> List[FrozenSet[Any]]:
    return hopcroft_partition(dfa)

def dfa_to_regular_grammar(dfa: Any) -> Dict[str, List[Tuple[str, ...]]]:
    prods: Dict[str, List[Tuple[str, ...]]] = {str(s): [] for s in dfa.states}
    for src, edges in sorted(dfa.transitions.items(), key=lambda kv: str(kv[0])):
        nt = str(src)
        for sym, dst in sorted(edges.items(), key=lambda kv: str(kv[0])):
            prods[nt].append((str(sym), str(dst)))
        if src in dfa.final_states:
            prods[nt].append(("ε",))
    return prods
