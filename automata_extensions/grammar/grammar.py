"""Utilitaires de grammaires formelles : nullable, unitaires, CNF, CYK et affichage."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, FrozenSet, Iterable, List, Sequence, Set, Tuple

Production = Tuple[str, ...]


@dataclass
class ContextFreeGrammar:
    """Grammaire hors-contexte (CFG) sous forme de dictionnaire de productions."""

    start: str
    non_terminals: Set[str]
    terminals: Set[str]
    productions: Dict[str, Set[Production]]
    epsilon: str = "ε"

    def nullable_non_terminals(self) -> Set[str]:
        nullable: Set[str] = set()
        changed = True
        while changed:
            changed = False
            for lhs, rhss in self.productions.items():
                if lhs in nullable:
                    continue
                for rhs in rhss:
                    if len(rhs) == 0 or rhs == (self.epsilon,) or all(sym in nullable for sym in rhs):
                        nullable.add(lhs)
                        changed = True
                        break
        return nullable

    def remove_epsilon_productions(self) -> "ContextFreeGrammar":
        nullable = self.nullable_non_terminals()
        new_prods: Dict[str, Set[Production]] = {nt: set() for nt in self.non_terminals}

        for lhs, rhss in self.productions.items():
            for rhs in rhss:
                if rhs == (self.epsilon,) or len(rhs) == 0:
                    continue
                # Génère toutes les variantes en supprimant un sous-ensemble des non-terminaux annulables
                indices = [i for i, sym in enumerate(rhs) if sym in nullable]
                subsets: List[Set[int]] = [set()]
                for idx in indices:
                    subsets = subsets + [s | {idx} for s in subsets]
                for drop in subsets:
                    filtered = tuple(sym for i, sym in enumerate(rhs) if i not in drop)
                    if filtered:
                        new_prods[lhs].add(filtered)

        start = self.start
        new_nts = set(self.non_terminals)
        if self.start in nullable:
            new_start = f"{self.start}_0"
            while new_start in new_nts:
                new_start += "_"
            new_nts.add(new_start)
            new_prods[new_start] = set(new_prods.get(self.start, set())) | {(self.epsilon,)}
            start = new_start

        return ContextFreeGrammar(
            start=start,
            non_terminals=new_nts,
            terminals=set(self.terminals),
            productions=new_prods,
            epsilon=self.epsilon,
        )

    def remove_unit_productions(self) -> "ContextFreeGrammar":
        new_prods: Dict[str, Set[Production]] = {nt: set() for nt in self.non_terminals}
        for lhs in self.non_terminals:
            closure = {lhs}
            changed = True
            while changed:
                changed = False
                for nt in list(closure):
                    for rhs in self.productions.get(nt, set()):
                        if len(rhs) == 1 and rhs[0] in self.non_terminals and rhs[0] not in closure:
                            closure.add(rhs[0])
                            changed = True
            for nt in closure:
                for rhs in self.productions.get(nt, set()):
                    if not (len(rhs) == 1 and rhs[0] in self.non_terminals):
                        new_prods[lhs].add(rhs)
        return ContextFreeGrammar(
            start=self.start,
            non_terminals=set(self.non_terminals),
            terminals=set(self.terminals),
            productions=new_prods,
            epsilon=self.epsilon,
        )

    def to_cnf(self) -> "ContextFreeGrammar":
        """Convertit la grammaire en forme normale de Chomsky (CNF)."""
        cfg = self.remove_epsilon_productions().remove_unit_productions()
        nts = set(cfg.non_terminals)
        prods: Dict[str, Set[Production]] = {nt: set() for nt in nts}
        term_vars: Dict[str, str] = {}

        def term_var(sym: str) -> str:
            if sym not in term_vars:
                name = f"T_{sym}"
                while name in nts:
                    name += "_"
                nts.add(name)
                prods[name] = {(sym,)}
                term_vars[sym] = name
            return term_vars[sym]

        fresh_idx = 0

        def fresh_nt() -> str:
            nonlocal fresh_idx
            while True:
                name = f"C_{fresh_idx}"
                fresh_idx += 1
                if name not in nts:
                    nts.add(name)
                    prods[name] = set()
                    return name

        for lhs, rhss in cfg.productions.items():
            for rhs in rhss:
                if rhs == (cfg.epsilon,) and lhs == cfg.start:
                    prods[lhs].add(rhs)
                    continue
                if len(rhs) == 1 and rhs[0] in cfg.terminals:
                    prods[lhs].add(rhs)
                    continue
                mapped = [sym if sym in nts else term_var(sym) for sym in rhs]
                if len(mapped) == 2:
                    prods[lhs].add((mapped[0], mapped[1]))
                elif len(mapped) > 2:
                    cur_lhs = lhs
                    for i in range(len(mapped) - 2):
                        nxt = fresh_nt()
                        prods[cur_lhs].add((mapped[i], nxt))
                        cur_lhs = nxt
                    prods[cur_lhs].add((mapped[-2], mapped[-1]))

        return ContextFreeGrammar(
            start=cfg.start,
            non_terminals=nts,
            terminals=set(cfg.terminals),
            productions=prods,
            epsilon=cfg.epsilon,
        )

    def cyk_accepts(self, word: Sequence[str]) -> bool:
        """Teste l'appartenance d'un mot via l'algorithme CYK (sur CNF)."""
        cnf = self.to_cnf()
        n = len(word)
        if n == 0:
            return (cnf.epsilon,) in cnf.productions.get(cnf.start, set())

        table: List[List[Set[str]]] = [[set() for _ in range(n)] for _ in range(n)]
        for i, sym in enumerate(word):
            for lhs, rhss in cnf.productions.items():
                if (sym,) in rhss:
                    table[0][i].add(lhs)

        for span in range(2, n + 1):
            for start in range(n - span + 1):
                for split in range(1, span):
                    left_cell = table[split - 1][start]
                    right_cell = table[span - split - 1][start + split]
                    if not left_cell or not right_cell:
                        continue
                    for lhs, rhss in cnf.productions.items():
                        for rhs in rhss:
                            if len(rhs) == 2 and rhs[0] in left_cell and rhs[1] in right_cell:
                                table[span - 1][start].add(lhs)

        return cnf.start in table[n - 1][0]


    def is_right_linear(self) -> bool:
        for lhs, rhss in self.productions.items():
            if lhs not in self.non_terminals:
                return False
            for rhs in rhss:
                if not rhs or rhs == (self.epsilon,):
                    continue
                if len(rhs) == 1 and rhs[0] in self.terminals:
                    continue
                if len(rhs) == 2 and rhs[0] in self.terminals and rhs[1] in self.non_terminals:
                    continue
                return False
        return True

    def is_cnf(self) -> bool:
        for lhs, rhss in self.productions.items():
            if lhs not in self.non_terminals:
                return False
            for rhs in rhss:
                if rhs == (self.epsilon,) and lhs == self.start:
                    continue
                if len(rhs) == 1 and rhs[0] in self.terminals:
                    continue
                if len(rhs) == 2 and rhs[0] in self.non_terminals and rhs[1] in self.non_terminals:
                    continue
                return False
        return True

    def format_productions(self) -> str:
        lines: List[str] = []
        for lhs in sorted(self.non_terminals):
            rhss = sorted(
                (" ".join(r) if r else self.epsilon for r in self.productions.get(lhs, set()))
            )
            if rhss:
                lines.append(f"{lhs} -> {' | '.join(rhss)}")
        return "\n".join(lines)



@dataclass(frozen=True)
class DerivationTree:
    """Arbre de dérivation minimal pour une grammaire formelle."""

    symbol: str
    children: Tuple["DerivationTree | str", ...] = ()

    def yield_symbols(self) -> Tuple[str, ...]:
        if not self.children:
            return (self.symbol,)
        out: List[str] = []
        for child in self.children:
            if isinstance(child, DerivationTree):
                out.extend(child.yield_symbols())
            else:
                out.append(child)
        return tuple(out)


Grammar = ContextFreeGrammar


@dataclass(frozen=True)
class GrammarNode:
    label: str
    children: Tuple["GrammarNode | str", ...] = ()
    def __init__(self, label: str, children=()) -> None:
        object.__setattr__(self, 'label', label)
        object.__setattr__(self, 'children', tuple(children))


RegularGrammar = ContextFreeGrammar

def _tree_leaves(self) -> list[str]:
    out: list[str] = []

    def _walk(node) -> None:
        if isinstance(node, str):
            out.append(node)
            return
        if hasattr(node, "symbol") and hasattr(node, "children"):
            if node.children:
                for ch in node.children:
                    _walk(ch)
                return
            node = node.symbol
            if isinstance(node, str):
                out.append(node)
                return
        children = getattr(node, "children", None)
        if children:
            for ch in children:
                _walk(ch)
            return
        label = getattr(node, "label", node)
        out.append(str(label))

    _walk(self)
    return out
DerivationTree.leaves = _tree_leaves
