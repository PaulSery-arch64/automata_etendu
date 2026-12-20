"""AST expressions régulières et construction NFA de Thompson."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Set, Tuple

from automata.fa.nfa import NFA


class RegexNode:
    """Nœud abstrait d'expression régulière."""

    def alphabet(self) -> Set[str]:
        raise NotImplementedError

    def to_nfa(self) -> Tuple[NFA, str, Set[str]]:
        raise NotImplementedError

    def pretty(self) -> str:
        raise NotImplementedError


@dataclass(frozen=True)
class EmptyNode(RegexNode):
    """Langage vide ∅."""

    def alphabet(self) -> Set[str]:
        return set()

    def pretty(self) -> str:
        return "∅"

    def to_nfa(self) -> Tuple[NFA, str, Set[str]]:
        s, f = "q0", "q1"
        nfa = NFA(
            states={s, f},
            input_symbols=set(),
            transitions={s: {}, f: {}},
            initial_state=s,
            final_states={f},
        )
        return nfa, s, {f}


@dataclass(frozen=True)
class EpsilonNode(RegexNode):
    """Mot vide ε."""

    def alphabet(self) -> Set[str]:
        return set()

    def pretty(self) -> str:
        return "ε"

    def to_nfa(self) -> Tuple[NFA, str, Set[str]]:
        s, f = "q0", "q1"
        nfa = NFA(
            states={s, f},
            input_symbols=set(),
            transitions={s: {"": {f}}, f: {}},
            initial_state=s,
            final_states={f},
        )
        return nfa, s, {f}


@dataclass(frozen=True)
class SymbolNode(RegexNode):
    """Symbole terminal unique."""

    symbol: str

    def alphabet(self) -> Set[str]:
        return {self.symbol}

    def pretty(self) -> str:
        return self.symbol

    def to_nfa(self) -> Tuple[NFA, str, Set[str]]:
        s, f = "q0", "q1"
        nfa = NFA(
            states={s, f},
            input_symbols={self.symbol},
            transitions={s: {self.symbol: {f}}, f: {}},
            initial_state=s,
            final_states={f},
        )
        return nfa, s, {f}


def _merge_nfas(
    parts: List[Tuple[NFA, str, Set[str]]],
) -> Tuple[List[Dict[str, Dict[str, Set[str]]]], Set[str], List[Tuple[str, Set[str]]]]:
    transitions: Dict[str, Dict[str, Set[str]]] = {}
    states: Set[str] = set()
    remapped: List[Tuple[str, Set[str]]] = []
    counter = 0

    for nfa, start, finals in parts:
        mapping = {q: f"s{counter + i}" for i, q in enumerate(sorted(nfa.states, key=str))}
        counter += len(mapping)
        for old_q, new_q in mapping.items():
            states.add(new_q)
            transitions.setdefault(new_q, {})
            for sym, targets in nfa.transitions.get(old_q, {}).items():
                dest = transitions[new_q].setdefault(sym, set())
                for t in targets:
                    dest.add(mapping[t])
        remapped.append((mapping[start], {mapping[f] for f in finals}))

    return [transitions], states, remapped


@dataclass(frozen=True)
class ConcatNode(RegexNode):
    """Concaténation gauche · droite."""

    left: RegexNode
    right: RegexNode

    def alphabet(self) -> Set[str]:
        return self.left.alphabet() | self.right.alphabet()

    def pretty(self) -> str:
        return f"({self.left.pretty()}{self.right.pretty()})"

    def to_nfa(self) -> Tuple[NFA, str, Set[str]]:
        left_nfa, l_start, l_finals = self.left.to_nfa()
        right_nfa, r_start, r_finals = self.right.to_nfa()
        buckets, states, [(ns, nf), (ms, mf)] = _merge_nfas(
            [(left_nfa, l_start, l_finals), (right_nfa, r_start, r_finals)]
        )
        transitions = buckets[0]
        for f in nf:
            transitions.setdefault(f, {}).setdefault("", set()).add(ms)
        alphabet = self.alphabet()
        nfa = NFA(
            states=states,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=ns,
            final_states=mf,
        )
        return nfa, ns, mf


@dataclass(frozen=True)
class UnionNode(RegexNode):
    """Union gauche | droite."""

    left: RegexNode
    right: RegexNode

    def alphabet(self) -> Set[str]:
        return self.left.alphabet() | self.right.alphabet()

    def pretty(self) -> str:
        return f"({self.left.pretty()}|{self.right.pretty()})"

    def to_nfa(self) -> Tuple[NFA, str, Set[str]]:
        left_nfa, l_start, l_finals = self.left.to_nfa()
        right_nfa, r_start, r_finals = self.right.to_nfa()
        buckets, states, [(ns, nf), (ms, mf)] = _merge_nfas(
            [(left_nfa, l_start, l_finals), (right_nfa, r_start, r_finals)]
        )
        transitions = buckets[0]
        start, accept = "q_start", "q_accept"
        states.update({start, accept})
        transitions[start] = {"": {ns, ms}}
        for f in nf | mf:
            transitions.setdefault(f, {}).setdefault("", set()).add(accept)
        nfa = NFA(
            states=states,
            input_symbols=self.alphabet(),
            transitions=transitions,
            initial_state=start,
            final_states={accept},
        )
        return nfa, start, {accept}


@dataclass(frozen=True)
class StarNode(RegexNode):
    """Étoile de Kleene e*."""

    child: RegexNode

    def alphabet(self) -> Set[str]:
        return self.child.alphabet()

    def pretty(self) -> str:
        return f"({self.child.pretty()})*"

    def to_nfa(self) -> Tuple[NFA, str, Set[str]]:
        child_nfa, c_start, c_finals = self.child.to_nfa()
        buckets, states, [(ns, nf)] = _merge_nfas([(child_nfa, c_start, c_finals)])
        transitions = buckets[0]
        start, accept = "q_start", "q_accept"
        states.update({start, accept})
        transitions[start] = {"": {ns, accept}}
        for f in nf:
            transitions.setdefault(f, {}).setdefault("", set()).update({ns, accept})
        nfa = NFA(
            states=states,
            input_symbols=self.alphabet(),
            transitions=transitions,
            initial_state=start,
            final_states={accept},
        )
        return nfa, start, {accept}


def repeat_node(node: RegexNode, min_count: int, max_count: Optional[int] = None) -> RegexNode:
    """Développe une borne {m}, {m,} ou {m,n} en AST."""
    if min_count < 0:
        raise ValueError("min_count doit être positif ou nul")
    if max_count is not None and max_count < min_count:
        raise ValueError("max_count doit être >= min_count")

    def concat_many(count: int) -> RegexNode:
        if count == 0:
            return EpsilonNode()
        acc: RegexNode = node
        for _ in range(count - 1):
            acc = ConcatNode(acc, node)
        return acc

    base = concat_many(min_count)
    if max_count is None:
        return ConcatNode(base, StarNode(node))
    acc = base
    cur: RegexNode = EpsilonNode()
    for _ in range(max_count - min_count):
        cur = ConcatNode(EpsilonNode(), UnionNode(EpsilonNode(), ConcatNode(node, cur)))
        # plus simple et exact : (ε | a(ε | a(...)))
    # Construction explicite par union des longueurs [min_count, max_count]
    variants: List[RegexNode] = [concat_many(k) for k in range(min_count, max_count + 1)]
    out = variants[0]
    for v in variants[1:]:
        out = UnionNode(out, v)
    return out


EmptySet = EmptyNode
Epsilon = EpsilonNode
Symbol = SymbolNode
Concat = ConcatNode
Union = UnionNode
Star = StarNode

Empty = EmptyNode


def _node_to_dfa(node: RegexNode):
    raw = node.to_nfa()
    nfa = raw[0] if isinstance(raw, tuple) else raw
    if hasattr(nfa, "determinize"):
        return nfa.determinize()
    from automata_extensions.fa.dfa import ExtendedDFA
    from automata.fa.dfa import DFA
    dfa = DFA.from_nfa(nfa)
    return ExtendedDFA(
        states=dfa.states,
        input_symbols=dfa.input_symbols,
        transitions=dfa.transitions,
        initial_state=dfa.initial_state,
        final_states=dfa.final_states,
    )
RegexNode.to_dfa = _node_to_dfa

EmptyNode.to_dfa = _node_to_dfa

EpsilonNode.to_dfa = _node_to_dfa

SymbolNode.to_dfa = _node_to_dfa

ConcatNode.to_dfa = _node_to_dfa

UnionNode.to_dfa = _node_to_dfa

StarNode.to_dfa = _node_to_dfa
