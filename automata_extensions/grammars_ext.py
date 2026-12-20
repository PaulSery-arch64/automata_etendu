from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple


def normalize_productions(productions: Dict[str, Iterable[Sequence[str]]], eps: str = "ε") -> Dict[str, Set[Tuple[str, ...]]]:
    out: Dict[str, Set[Tuple[str, ...]]] = {}
    for lhs, rhss in productions.items():
        bucket: Set[Tuple[str, ...]] = set()
        for rhs in rhss:
            tup = tuple(rhs)
            if len(tup) == 0:
                tup = (eps,)
            bucket.add(tup)
        out[lhs] = bucket
    return out


def is_cnf(
    non_terminals: Set[str],
    terminals: Set[str],
    start: str,
    productions: Dict[str, Iterable[Sequence[str]]],
    eps: str = "ε",
) -> bool:
    norm = normalize_productions(productions, eps=eps)
    for lhs, rhss in norm.items():
        if lhs not in non_terminals:
            return False
        for rhs in rhss:
            if rhs == (eps,):
                if lhs != start:
                    return False
            elif len(rhs) == 1:
                if rhs[0] not in terminals:
                    return False
            elif len(rhs) == 2:
                if rhs[0] not in non_terminals or rhs[1] not in non_terminals:
                    return False
            else:
                return False
    return True


def cyk_accepts(
    non_terminals: Set[str],
    terminals: Set[str],
    start: str,
    productions: Dict[str, Iterable[Sequence[str]]],
    word: str,
    eps: str = "ε",
) -> bool:
    norm = normalize_productions(productions, eps=eps)
    if word == "":
        return (eps,) in norm.get(start, set())

    n = len(word)
    table: List[List[Set[str]]] = [[set() for _ in range(n)] for _ in range(n)]

    for i, ch in enumerate(word):
        if ch not in terminals:
            return False
        for lhs, rhss in norm.items():
            if (ch,) in rhss:
                table[i][i].add(lhs)

    for span in range(2, n + 1):
        for i in range(n - span + 1):
            j = i + span - 1
            for k in range(i, j):
                left = table[i][k]
                right = table[k + 1][j]
                if not left or not right:
                    continue
                for lhs, rhss in norm.items():
                    for rhs in rhss:
                        if len(rhs) == 2 and rhs[0] in left and rhs[1] in right:
                            table[i][j].add(lhs)

    return start in table[0][n - 1]


def solve_arden_2vars(
    a11: str,
    a12: str,
    b1: str,
    a21: str,
    a22: str,
    b2: str,
    var1: str = "X1",
    var2: str = "X2",
) -> Dict[str, str]:
    """Résout un système linéaire à 2 équations d'Arden :
    X1 = a11·X1 + a12·X2 + b1
    X2 = a21·X1 + a22·X2 + b2
    """
    def star(expr: str) -> str:
        return f"({expr})*" if expr not in {"", "ε"} else "ε"

    def concat(left: str, right: str) -> str:
        if left == "∅" or right == "∅":
            return "∅"
        if left == "ε":
            return right
        if right == "ε":
            return left
        l = f"({left})" if ("+" in left or "∪" in left) else left
        r = f"({right})" if ("+" in right or "∪" in right) else right
        return f"{l}{r}"

    def union(left: str, right: str) -> str:
        if left == "∅":
            return right
        if right == "∅":
            return left
        return f"({left} ∪ {right})"

    # Élimination de X2 : X2 = a22* a21 X1 + a22* b2
    s22 = star(a22)
    c21 = concat(s22, a21)
    k2 = concat(s22, b2)

    # Substitution dans X1 : X1 = (a11 + a12 c21) X1 + (b1 + a12 k2)
    coeff1 = union(a11, concat(a12, c21))
    const1 = union(b1, concat(a12, k2))
    sol1 = concat(star(coeff1), const1)

    # Substitution arrière dans X2
    sol2 = union(k2, concat(c21, sol1))
    return {var1: sol1, var2: sol2}
