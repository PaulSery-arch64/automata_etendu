"""AST immuable pour expressions régulières, dérivées de Brzozowski et Thompson."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Set, Tuple

from automata_extensions.fa.nfa import ExtendedNFA


class RegexNode:
    def nullable(self) -> bool:
        raise NotImplementedError

    def derivative(self, symbol: str) -> "RegexNode":
        raise NotImplementedError

    def simplify(self) -> "RegexNode":
        return self

    def alphabet(self) -> Set[str]:
        raise NotImplementedError

    def to_nfa(self) -> Tuple[ExtendedNFA, str, Set[str]]:
        raise NotImplementedError

    def to_dfa(self):
        nfa, start, finals = self.to_nfa()
        nfa_fixed = ExtendedNFA(
            states=set(nfa.states),
            input_symbols=set(nfa.input_symbols),
            transitions={q: {s: set(t) for s, t in m.items()} for q, m in nfa.transitions.items()},
            initial_state=start,
            final_states=set(finals),
        )
        return nfa_fixed.determinize()


@dataclass(frozen=True)
class Empty(RegexNode):
    def nullable(self) -> bool:
        return False

    def derivative(self, symbol: str) -> RegexNode:
        return self

    def alphabet(self) -> Set[str]:
        return set()

    def to_nfa(self) -> Tuple[ExtendedNFA, str, Set[str]]:
        nfa = ExtendedNFA(
            states={"q0"},
            input_symbols=set(),
            transitions={"q0": {}},
            initial_state="q0",
            final_states=set(),
        )
        return nfa, "q0", set()

    def __str__(self) -> str:
        return "∅"


@dataclass(frozen=True)
class Epsilon(RegexNode):
    def nullable(self) -> bool:
        return True

    def derivative(self, symbol: str) -> RegexNode:
        return Empty()

    def alphabet(self) -> Set[str]:
        return set()

    def to_nfa(self) -> Tuple[ExtendedNFA, str, Set[str]]:
        nfa = ExtendedNFA(
            states={"q0"},
            input_symbols=set(),
            transitions={"q0": {}},
            initial_state="q0",
            final_states={"q0"},
        )
        return nfa, "q0", {"q0"}

    def __str__(self) -> str:
        return "ε"


@dataclass(frozen=True)
class Symbol(RegexNode):
    char: str

    def nullable(self) -> bool:
        return False

    def derivative(self, symbol: str) -> RegexNode:
        return Epsilon() if self.char == symbol else Empty()

    def alphabet(self) -> Set[str]:
        return {self.char}

    def to_nfa(self) -> Tuple[ExtendedNFA, str, Set[str]]:
        nfa = ExtendedNFA(
            states={"q0", "q1"},
            input_symbols={self.char},
            transitions={"q0": {self.char: {"q1"}}, "q1": {}},
            initial_state="q0",
            final_states={"q1"},
        )
        return nfa, "q0", {"q1"}

    def __str__(self) -> str:
        return self.char


@dataclass(frozen=True)
class Union(RegexNode):
    left: RegexNode
    right: RegexNode

    def nullable(self) -> bool:
        return self.left.nullable() or self.right.nullable()

    def derivative(self, symbol: str) -> RegexNode:
        return Union(self.left.derivative(symbol), self.right.derivative(symbol)).simplify()

    def simplify(self) -> RegexNode:
        l = self.left.simplify()
        r = self.right.simplify()
        if isinstance(l, Empty):
            return r
        if isinstance(r, Empty):
            return l
        if l == r:
            return l
        return Union(l, r)

    def alphabet(self) -> Set[str]:
        return self.left.alphabet() | self.right.alphabet()

    def to_nfa(self) -> Tuple[ExtendedNFA, str, Set[str]]:
        n1, s1, f1 = self.left.to_nfa()
        n2, s2, f2 = self.right.to_nfa()
        states = {f"L_{q}" for q in n1.states} | {f"R_{q}" for q in n2.states} | {"U_start", "U_end"}
        symbols = set(n1.input_symbols) | set(n2.input_symbols)
        trans = {"U_start": {"": {f"L_{s1}", f"R_{s2}"}}, "U_end": {}}
        for q in n1.states:
            trans[f"L_{q}"] = {s: {f"L_{t}" for t in ts} for s, ts in n1.transitions.get(q, {}).items()}
            if q in f1:
                trans[f"L_{q}"].setdefault("", set()).add("U_end")
        for q in n2.states:
            trans[f"R_{q}"] = {s: {f"R_{t}" for t in ts} for s, ts in n2.transitions.get(q, {}).items()}
            if q in f2:
                trans[f"R_{q}"].setdefault("", set()).add("U_end")
        nfa = ExtendedNFA(
            states=states,
            input_symbols=symbols,
            transitions=trans,
            initial_state="U_start",
            final_states={"U_end"},
        )
        return nfa, "U_start", {"U_end"}

    def __str__(self) -> str:
        return f"({self.left}|{self.right})"


@dataclass(frozen=True)
class Concat(RegexNode):
    left: RegexNode
    right: RegexNode

    def nullable(self) -> bool:
        return self.left.nullable() and self.right.nullable()

    def derivative(self, symbol: str) -> RegexNode:
        first = Concat(self.left.derivative(symbol), self.right)
        if self.left.nullable():
            return Union(first, self.right.derivative(symbol)).simplify()
        return first.simplify()

    def simplify(self) -> RegexNode:
        l = self.left.simplify()
        r = self.right.simplify()
        if isinstance(l, Empty) or isinstance(r, Empty):
            return Empty()
        if isinstance(l, Epsilon):
            return r
        if isinstance(r, Epsilon):
            return l
        return Concat(l, r)

    def alphabet(self) -> Set[str]:
        return self.left.alphabet() | self.right.alphabet()

    def to_nfa(self) -> Tuple[ExtendedNFA, str, Set[str]]:
        n1, s1, f1 = self.left.to_nfa()
        n2, s2, f2 = self.right.to_nfa()
        states = {f"L_{q}" for q in n1.states} | {f"R_{q}" for q in n2.states}
        symbols = set(n1.input_symbols) | set(n2.input_symbols)
        trans = {}
        for q in n1.states:
            trans[f"L_{q}"] = {s: {f"L_{t}" for t in ts} for s, ts in n1.transitions.get(q, {}).items()}
            if q in f1:
                trans[f"L_{q}"].setdefault("", set()).add(f"R_{s2}")
        for q in n2.states:
            trans[f"R_{q}"] = {s: {f"R_{t}" for t in ts} for s, ts in n2.transitions.get(q, {}).items()}
        finals = {f"R_{q}" for q in f2}
        nfa = ExtendedNFA(
            states=states,
            input_symbols=symbols,
            transitions=trans,
            initial_state=f"L_{s1}",
            final_states=finals,
        )
        return nfa, f"L_{s1}", finals

    def __str__(self) -> str:
        return f"({self.left}{self.right})"


@dataclass(frozen=True)
class Star(RegexNode):
    child: RegexNode

    def nullable(self) -> bool:
        return True

    def derivative(self, symbol: str) -> RegexNode:
        return Concat(self.child.derivative(symbol), self).simplify()

    def simplify(self) -> RegexNode:
        c = self.child.simplify()
        if isinstance(c, (Empty, Epsilon)):
            return Epsilon()
        if isinstance(c, Star):
            return c
        return Star(c)

    def alphabet(self) -> Set[str]:
        return self.child.alphabet()

    def to_nfa(self) -> Tuple[ExtendedNFA, str, Set[str]]:
        n, s, f = self.child.to_nfa()
        states = {f"S_{q}" for q in n.states} | {"K_start", "K_end"}
        trans = {"K_start": {"": {f"S_{s}", "K_end"}}, "K_end": {}}
        for q in n.states:
            trans[f"S_{q}"] = {sym: {f"S_{t}" for t in ts} for sym, ts in n.transitions.get(q, {}).items()}
            if q in f:
                trans[f"S_{q}"].setdefault("", set()).update({f"S_{s}", "K_end"})
        nfa = ExtendedNFA(
            states=states,
            input_symbols=set(n.input_symbols),
            transitions=trans,
            initial_state="K_start",
            final_states={"K_end"},
        )
        return nfa, "K_start", {"K_end"}

    def __str__(self) -> str:
        return f"({self.child})*"
