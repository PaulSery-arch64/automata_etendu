from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple


@dataclass(frozen=True)
class QuotientResult:
    classes: Tuple[Tuple[Any, ...], ...]
    transitions: Dict[int, Dict[str, int]]
    initial: int
    finals: Set[int]


def cayley_multiply(cayley: Dict[int, Dict[int, int]], x: int, y: int) -> int:
    return cayley[x][y]


def is_monoid_morphism_on_cayley(
    cayley_a: Dict[int, Dict[int, int]],
    cayley_b: Dict[int, Dict[int, int]],
    phi: Dict[int, int],
) -> bool:
    elems = list(cayley_a.keys())
    for x in elems:
        if x not in phi or phi[x] not in cayley_b:
            return False
        for y in elems:
            lhs = phi[cayley_a[x][y]]
            rhs = cayley_b[phi[x]][phi[y]]
            if lhs != rhs:
                return False
    return True


def is_aperiodic_cayley(cayley: Dict[int, Dict[int, int]], max_power: Optional[int] = None) -> bool:
    elems = list(cayley.keys())
    limit = max_power if max_power is not None else max(1, len(elems))
    for x in elems:
        cur = x
        powers: List[int] = [cur]
        for _ in range(limit):
            cur = cayley[cur][x]
            powers.append(cur)
        if not any(powers[k] == powers[k + 1] for k in range(len(powers) - 1)):
            return False
    return True


def quotient_dfa_by_partition(dfa: Any, partition: Sequence[Iterable[Any]]) -> QuotientResult:
    state_to_cid: Dict[Any, int] = {}
    classes: List[Tuple[Any, ...]] = []
    for cid, block in enumerate(partition):
        tup = tuple(sorted(block, key=str))
        classes.append(tup)
        for s in tup:
            state_to_cid[s] = cid

    alphabet = sorted(dfa.input_symbols, key=str)
    transitions: Dict[int, Dict[str, int]] = {}
    for cid, tup in enumerate(classes):
        rep = tup[0]
        transitions[cid] = {
            sym: state_to_cid[dfa.transitions[rep][sym]]
            for sym in alphabet
        }

    return QuotientResult(
        classes=tuple(classes),
        transitions=transitions,
        initial=state_to_cid[dfa.initial_state],
        finals={state_to_cid[s] for s in dfa.final_states if s in state_to_cid},
    )
