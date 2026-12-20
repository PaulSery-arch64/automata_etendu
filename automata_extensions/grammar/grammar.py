"""Grammaires formelles, grammaires régulières, CFG et arbres de dérivation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple


@dataclass
class GrammarNode:
    symbol: str
    children: List["GrammarNode"] = field(default_factory=list)

    def yield_word(self, epsilon_symbol: str = "ε") -> str:
        if not self.children:
            return "" if self.symbol == epsilon_symbol else self.symbol
        return "".join(c.yield_word(epsilon_symbol) for c in self.children)


@dataclass
class DerivationTree:
    root: GrammarNode

    def leaves(self) -> List[str]:
        result: List[str] = []

        def walk(node: GrammarNode) -> None:
            if not node.children:
                result.append(node.symbol)
            else:
                for ch in node.children:
                    walk(ch)

        walk(self.root)
        return result


@dataclass
class Grammar:
    non_terminals: Set[str]
    terminals: Set[str]
    start: str
    productions: Dict[str, Set[Tuple[str, ...]]]

    def derive_step(
        self,
        sentential: Tuple[str, ...],
        non_terminal: str,
        prod: Tuple[str, ...],
    ) -> Tuple[str, ...]:
        if non_terminal not in sentential:
            raise ValueError(f"{non_terminal} absent de la forme sententielle {sentential}")
        idx = sentential.index(non_terminal)
        rhs = () if prod == ("ε",) else prod
        return sentential[:idx] + rhs + sentential[idx + 1 :]

    def nullable_non_terminals(self) -> Set[str]:
        nullable: Set[str] = set()
        changed = True
        while changed:
            changed = False
            for lhs, rhss in self.productions.items():
                if lhs in nullable:
                    continue
                for rhs in rhss:
                    if rhs == ("ε",) or all(sym in nullable for sym in rhs):
                        nullable.add(lhs)
                        changed = True
                        break
        return nullable


class RegularGrammar(Grammar):
    """Grammaire linéaire droite."""

    def is_right_linear(self) -> bool:
        for lhs, rhss in self.productions.items():
            if lhs not in self.non_terminals:
                return False
            for rhs in rhss:
                if rhs == ("ε",):
                    continue
                if len(rhs) == 1 and rhs[0] in self.terminals:
                    continue
                if len(rhs) == 2 and rhs[0] in self.terminals and rhs[1] in self.non_terminals:
                    continue
                return False
        return True


class ContextFreeGrammar(Grammar):
    """Grammaire algébrique (CFG)."""

    def is_cfg(self) -> bool:
        return all(lhs in self.non_terminals for lhs in self.productions)

    def is_cnf(self) -> bool:
        """Vérifie la forme normale de Chomsky (hors règle S -> ε)."""
        for lhs, rhss in self.productions.items():
            if lhs not in self.non_terminals:
                return False
            for rhs in rhss:
                if rhs == ("ε",) and lhs == self.start:
                    continue
                if len(rhs) == 1 and rhs[0] in self.terminals:
                    continue
                if len(rhs) == 2 and rhs[0] in self.non_terminals and rhs[1] in self.non_terminals:
                    continue
                return False
        return True
