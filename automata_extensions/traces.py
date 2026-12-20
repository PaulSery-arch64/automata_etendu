"""Traces d'exécution détaillées pour DFA et NFA."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Set

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


@dataclass(frozen=True)
class ExecutionTrace:
    word: str
    steps: List[Set[str]]
    accepted: bool


def trace_dfa(dfa: DFA, word: str) -> ExecutionTrace:
    cur = dfa.initial_state
    steps: List[Set[str]] = [{cur}]
    for sym in word:
        cur = dfa.transitions[cur][sym]
        steps.append({cur})
    return ExecutionTrace(word=word, steps=steps, accepted=cur in dfa.final_states)


def trace_nfa(nfa: NFA, word: str) -> ExecutionTrace:
    closure = getattr(nfa, "epsilon_closure", None)
    cur_set = set(closure({nfa.initial_state})) if callable(closure) else {nfa.initial_state}
    steps: List[Set[str]] = [set(cur_set)]
    for sym in word:
        nxt: Set[str] = set()
        for q in cur_set:
            nxt.update(nfa.transitions.get(q, {}).get(sym, set()))
        cur_set = set(closure(nxt)) if callable(closure) else nxt
        steps.append(set(cur_set))
    return ExecutionTrace(word=word, steps=steps, accepted=bool(cur_set & set(nfa.final_states)))
