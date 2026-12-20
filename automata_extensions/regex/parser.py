"""Parseur simple d'expressions régulières vers l'AST."""

from __future__ import annotations

from typing import List

from automata_extensions.regex.ast import Concat, Empty, Epsilon, RegexNode, Star, Symbol, Union


def parse_regex(expr: str) -> RegexNode:
    if not expr:
        return Epsilon()
    tokens = list(expr.replace(" ", ""))
    pos = 0

    def parse_union() -> RegexNode:
        node = parse_concat()
        while pos < len(tokens) and tokens[pos] == "|":
            consume("|")
            node = Union(node, parse_concat()).simplify()
        return node

    def parse_concat() -> RegexNode:
        parts: List[RegexNode] = []
        while pos < len(tokens) and tokens[pos] not in ("|", ")"):
            parts.append(parse_star())
        if not parts:
            return Epsilon()
        node = parts[0]
        for p in parts[1:]:
            node = Concat(node, p).simplify()
        return node

    def parse_star() -> RegexNode:
        node = parse_atom()
        while pos < len(tokens) and tokens[pos] == "*":
            consume("*")
            node = Star(node).simplify()
        return node

    def parse_atom() -> RegexNode:
        nonlocal pos
        ch = tokens[pos]
        if ch == "(":
            consume("(")
            inner = parse_union()
            consume(")")
            return inner
        pos += 1
        if ch in ("ε", "eps"):
            return Epsilon()
        if ch in ("∅", "empty"):
            return Empty()
        return Symbol(ch)

    def consume(expected: str) -> None:
        nonlocal pos
        if pos >= len(tokens) or tokens[pos] != expected:
            raise ValueError(f"Attendu '{expected}' à la position {pos} dans '{expr}'")
        pos += 1

    result = parse_union()
    if pos != len(tokens):
        raise ValueError(f"Caractère inattendu '{tokens[pos]}' dans '{expr}'")
    return result
