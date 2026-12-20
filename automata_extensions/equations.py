"""Équations de langages et lemme d'Arden."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from automata_extensions.regex.ast import Concat, Empty, RegexNode, Star, Union


@dataclass(frozen=True)
class ArdenEquation:
    variable: str
    coeff_self: RegexNode  # A in X = A.X + B
    constant: RegexNode    # B in X = A.X + B

    def solve(self) -> RegexNode:
        if self.coeff_self.nullable():
            raise ValueError("Lemme d'Arden inapplicable : A contient ε.")
        return Concat(Star(self.coeff_self), self.constant).simplify()


def solve_arden(variable: str, coeff_self: RegexNode, constant: RegexNode) -> RegexNode:
    return ArdenEquation(variable, coeff_self, constant).solve()


def solve_linear_system(equations: Dict[str, ArdenEquation]) -> Dict[str, RegexNode]:
    return {name: eq.solve() for name, eq in equations.items()}
