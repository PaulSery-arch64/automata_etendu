"""Résolution élémentaire d'équations de langages (lemme d'Arden)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple


@dataclass(frozen=True)
class ArdenEquation:
    """Équation de la forme L = A · L ∪ B."""

    variable: str
    coeff: str
    constant: str

    def solve_regex(self) -> str:
        """Retourne l'expression régulière A* B."""
        a = self.coeff if self.coeff in {"ε", ""} or len(self.coeff) == 1 else f"({self.coeff})"
        b = self.constant
        return f"({a})*({b})" if a != "ε" else b


def solve_arden_system(equations: List[ArdenEquation]) -> Dict[str, str]:
    """Résout un système d'équations d'Arden par substitution arrière."""
    remaining = list(equations)
    solutions: Dict[str, str] = {}
    guard = 0
    while remaining and guard < 100:
        guard += 1
        progressed = False
        for eq in list(remaining):
            if eq.coeff == eq.variable:
                solutions[eq.variable] = eq.constant
                remaining.remove(eq)
                progressed = True
        if not progressed:
            eq = remaining.pop(0)
            solutions[eq.variable] = eq.solve_regex()
            for idx, other in enumerate(remaining):
                if other.coeff == eq.variable:
                    remaining[idx] = ArdenEquation(
                        variable=other.variable,
                        coeff=solutions[eq.variable],
                        constant=other.constant,
                    )
    return solutions

def _regex_arg_to_str(value: object) -> str:
    if isinstance(value, str):
        return value
    symbol = getattr(value, "symbol", None)
    if isinstance(symbol, str):
        return symbol
    return str(value)


def solve_arden(coeff: object, constant: object, variable: str = "L") -> str:
    """Résout une équation d'Arden unique L = A·L ∪ B -> A*B."""
    var_str = _regex_arg_to_str(variable)
    coeff_str = _regex_arg_to_str(coeff)
    const_str = _regex_arg_to_str(constant)
    return ArdenEquation(variable=var_str, coeff=coeff_str, constant=const_str).solve_regex()


def solve_linear_system(equations: List[ArdenEquation]) -> Dict[str, str]:
    """Alias compatible pour la résolution d'un système linéaire d'équations de langages."""
    return solve_arden_system(equations)
