"""Parseur d'expressions régulières (|, concaténation implicite, *, +, ?, {m,n}, échappement)."""

from __future__ import annotations

from typing import List, Optional

from automata_extensions.regex.ast import (
    ConcatNode,
    EmptyNode,
    EpsilonNode,
    RegexNode,
    StarNode,
    SymbolNode,
    UnionNode,
    repeat_node,
)


class RegexParseError(ValueError):
    """Erreur de syntaxe dans une expression régulière."""


class _Parser:
    def __init__(self, expr: str) -> None:
        self.expr = expr
        self.pos = 0

    def peek(self) -> Optional[str]:
        return self.expr[self.pos] if self.pos < len(self.expr) else None

    def consume(self) -> Optional[str]:
        ch = self.peek()
        if ch is not None:
            self.pos += 1
        return ch

    def parse(self) -> RegexNode:
        if self.expr == "":
            return EpsilonNode()
        node = self._union()
        if self.pos != len(self.expr):
            raise RegexParseError(f"Caractère inattendu à la position {self.pos}: {self.expr[self.pos]!r}")
        return node

    def _union(self) -> RegexNode:
        node = self._concat()
        while self.peek() == "|":
            self.consume()
            right = self._concat()
            node = UnionNode(node, right)
        return node

    def _concat(self) -> RegexNode:
        items: List[RegexNode] = []
        while (ch := self.peek()) is not None and ch not in ")|":
            items.append(self._quantified())
        if not items:
            return EpsilonNode()
        acc = items[0]
        for item in items[1:]:
            acc = ConcatNode(acc, item)
        return acc

    def _quantified(self) -> RegexNode:
        node = self._atom()
        while (ch := self.peek()) is not None and ch in "*+?{":
            if ch == "*":
                self.consume()
                node = StarNode(node)
            elif ch == "+":
                self.consume()
                node = ConcatNode(node, StarNode(node))
            elif ch == "?":
                self.consume()
                node = UnionNode(EpsilonNode(), node)
            elif ch == "{":
                node = self._parse_bounds(node)
        return node

    def _parse_bounds(self, node: RegexNode) -> RegexNode:
        self.consume()  # '{'
        start_pos = self.pos
        while (ch := self.peek()) is not None and ch.isdigit():
            self.consume()
        if self.pos == start_pos:
            raise RegexParseError(f"Borne inférieure manquante à la position {start_pos}")
        min_val = int(self.expr[start_pos : self.pos])
        max_val: Optional[int] = min_val

        if self.peek() == ",":
            self.consume()
            if self.peek() == "}":
                max_val = None
            else:
                hi_start = self.pos
                while (ch := self.peek()) is not None and ch.isdigit():
                    self.consume()
                if self.pos == hi_start:
                    raise RegexParseError(f"Borne supérieure manquante à la position {hi_start}")
                max_val = int(self.expr[hi_start : self.pos])

        if self.consume() != "}":
            raise RegexParseError(f"Accolade fermante manquante après {start_pos}")
        return repeat_node(node, min_val, max_val)

    def _atom(self) -> RegexNode:
        ch = self.peek()
        if ch is None:
            raise RegexParseError("Fin d'expression inattendue")
        if ch == "(":
            self.consume()
            inner = self._union()
            if self.consume() != ")":
                raise RegexParseError("Parenthèse fermante manquante")
            return inner
        if ch == chr(92):
            self.consume()
            esc = self.consume()
            if esc is None:
                raise RegexParseError("Échappement incomplet en fin d'expression")
            if esc == "e":
                return EpsilonNode()
            return SymbolNode(esc)
        if ch in {"ε", "ɛ"}:
            self.consume()
            return EpsilonNode()
        if ch in {"∅", "Ø"}:
            self.consume()
            return EmptyNode()
        if ch in "*+?{}":
            raise RegexParseError(f"Quantificateur sans opérande à la position {self.pos}: {ch!r}")
        self.consume()
        return SymbolNode(ch)


def parse_regex(expr: str) -> RegexNode:
    """Parse une expression régulière en AST."""
    return _Parser(expr).parse()
