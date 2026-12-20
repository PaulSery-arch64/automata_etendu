from __future__ import annotations
from typing import NamedTuple

class TraceResult(NamedTuple):
    steps: list
    accepted: bool

class TraceResult(NamedTuple):
    steps: list
    accepted: bool


"""Traces d'exécution pas-à-pas pour DFA et NFA."""


from dataclasses import dataclass
from typing import Any, List, Set, Tuple

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


@dataclass(frozen=True)
class TraceStep:
    step: int
    symbol: str | None
    states: Tuple[Any, ...]


def trace_dfa(dfa: DFA, word: str) -> TraceResult:
    current = dfa.initial_state
    steps = [TraceStep(step=0, symbol=None, states=(current,))]
    for idx, sym in enumerate(word, start=1):
        if sym not in dfa.input_symbols:
            return TraceResult(steps, False)
        current = dfa.transitions[current][sym]
        steps.append(TraceStep(step=idx, symbol=sym, states=(current,)))
    return TraceResult(steps, current in dfa.final_states)


def trace_nfa(nfa: NFA, word: str) -> TraceResult:
    closures = nfa._get_lambda_closures()
    current: Set[Any] = set(closures.get(nfa.initial_state, {nfa.initial_state}))
    steps = [TraceStep(step=0, symbol=None, states=tuple(sorted(current, key=str)))]
    for idx, sym in enumerate(word, start=1):
        nxt: Set[Any] = set()
        for q in current:
            targets = nfa.transitions.get(q, {}).get(sym, set())
            for t in targets:
                nxt.update(closures.get(t, {t}))
        current = nxt
        steps.append(TraceStep(step=idx, symbol=sym, states=tuple(sorted(current, key=str))))
    accepted = bool(current & set(nfa.final_states))
    return TraceResult(steps, accepted)

ExecutionTrace = TraceStep
