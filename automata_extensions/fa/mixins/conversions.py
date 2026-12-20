"""Conversions, opérations ensemblistes et minimisation sur les automates."""

from __future__ import annotations

from collections import deque
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


class ConversionsMixin:
    """Mixin pur (sans __init__) pour transformations retournant de nouveaux automates."""

    def sub_automaton(self, states: Iterable[str] if False else Set[str], *, allow_partial: bool = True):
        """Extrait le sous-automate induit sur un sous-ensemble d'états."""
        sub_states = set(states)
        if not sub_states:
            raise ValueError("L'ensemble d'états induit ne peut pas être vide.")
        initial = getattr(self, "initial_state")
        if initial not in sub_states:
            raise ValueError("L'état initial doit appartenir au sous-automate induit.")
        finals = set(getattr(self, "final_states")) & sub_states
        symbols = set(getattr(self, "input_symbols"))

        if isinstance(self, DFA):
            from automata_extensions.fa.dfa import ExtendedDFA
            new_trans: Dict[str, Dict[str, str]] = {}
            for q in sub_states:
                row: Dict[str, str] = {}
                for sym, tgt in getattr(self, "transitions", {}).get(q, {}).items():
                    if tgt in sub_states:
                        row[sym] = tgt
                if allow_partial or len(row) == len(symbols):
                    new_trans[q] = row
            return ExtendedDFA(
                states=sub_states,
                input_symbols=symbols,
                transitions=new_trans,
                initial_state=initial,
                final_states=finals,
                allow_partial=allow_partial,
            )

        from automata_extensions.fa.nfa import ExtendedNFA
        new_nfa_trans: Dict[str, Dict[str, Set[str]]] = {}
        for q in sub_states:
            row_nfa: Dict[str, Set[str]] = {}
            for sym, tgts in getattr(self, "transitions", {}).get(q, {}).items():
                tgt_set = set(tgts) if isinstance(tgts, (set, frozenset)) else {tgts}
                filtered = tgt_set & sub_states
                if filtered:
                    row_nfa[sym] = filtered
            new_nfa_trans[q] = row_nfa
        return ExtendedNFA(
            states=sub_states,
            input_symbols=symbols,
            transitions=new_nfa_trans,
            initial_state=initial,
            final_states=finals,
        )

    def trim(self, *, allow_partial: bool = True):
        """Émonde l'automate en ne gardant que les états utiles."""
        useful = set(self.useful_states())  # type: ignore[attr-defined]
        if not useful:
            initial = getattr(self, "initial_state")
            useful = {initial}
        return self.sub_automaton(useful, allow_partial=allow_partial)

    def complete(self, sink_state: str = "q_sink"):
        """Complète un DFA par ajout d'un état puits si nécessaire."""
        from automata_extensions.fa.dfa import ExtendedDFA

        dfa = self.determinize() if not isinstance(self, DFA) else self
        symbols = set(dfa.input_symbols)
        states = set(dfa.states)
        new_trans: Dict[str, Dict[str, str]] = {
            q: dict(dfa.transitions.get(q, {})) for q in states
        }
        need_sink = False
        for q in states:
            for sym in symbols:
                if sym not in new_trans[q]:
                    new_trans[q][sym] = sink_state
                    need_sink = True

        if need_sink:
            states.add(sink_state)
            new_trans[sink_state] = {sym: sink_state for sym in symbols}

        return ExtendedDFA(
            states=states,
            input_symbols=symbols,
            transitions=new_trans,
            initial_state=dfa.initial_state,
            final_states=set(dfa.final_states),
            allow_partial=False,
        )

    def complement(self):
        """Calcule le complémentaire d'un automate via complétion + inversion des finaux."""
        from automata_extensions.fa.dfa import ExtendedDFA

        completed = self.complete()
        new_finals = set(completed.states) - set(completed.final_states)
        return ExtendedDFA(
            states=set(completed.states),
            input_symbols=set(completed.input_symbols),
            transitions={q: dict(m) for q, m in completed.transitions.items()},
            initial_state=completed.initial_state,
            final_states=new_finals,
            allow_partial=False,
        )

    def reverse(self):
        """Renverse l'automate (inversion des transitions, échange initial/finaux)."""
        from automata_extensions.fa.nfa import ExtendedNFA

        states = set(getattr(self, "states"))
        symbols = set(getattr(self, "input_symbols"))
        initial = getattr(self, "initial_state")
        finals = set(getattr(self, "final_states"))
        rev_trans: Dict[str, Dict[str, Set[str]]] = {q: {} for q in states}

        for q in states:
            for sym, tgts in getattr(self, "transitions", {}).get(q, {}).items():
                tgt_set = set(tgts) if isinstance(tgts, (set, frozenset)) else {tgts}
                for tgt in tgt_set:
                    rev_trans.setdefault(tgt, {}).setdefault(sym, set()).add(q)

        virtual_init = "__rev_init__"
        while virtual_init in states:
            virtual_init += "_"
        rev_states = states | {virtual_init}
        rev_trans[virtual_init] = {"": set(finals)} if finals else {}

        return ExtendedNFA(
            states=rev_states,
            input_symbols=symbols,
            transitions=rev_trans,
            initial_state=virtual_init,
            final_states={initial},
        )

    def epsilon_closure(self, states: Set[str]) -> FrozenSet[str]:
        """Fermeture epsilon d'un ensemble d'états."""
        closure: Set[str] = set(states)
        stack: List[str] = list(states)
        transitions = getattr(self, "transitions", {})
        while stack:
            q = stack.pop()
            eps_targets = transitions.get(q, {}).get("", set())
            tgt_set = set(eps_targets) if isinstance(eps_targets, (set, frozenset)) else ({eps_targets} if eps_targets else set())
            for nxt in tgt_set:
                if nxt not in closure:
                    closure.add(nxt)
                    stack.append(nxt)
        return frozenset(closure)

    def determinize(self):
        """Construction des sous-ensembles pour produire un ExtendedDFA."""
        from automata_extensions.fa.dfa import ExtendedDFA

        if isinstance(self, DFA) and self.is_complete():  # type: ignore[attr-defined]
            return ExtendedDFA(
                states=set(self.states),
                input_symbols=set(self.input_symbols),
                transitions={q: dict(m) for q, m in self.transitions.items()},
                initial_state=self.initial_state,
                final_states=set(self.final_states),
                allow_partial=False,
            )

        symbols = set(getattr(self, "input_symbols"))
        finals_nfa = set(getattr(self, "final_states"))
        start_set = self.epsilon_closure({getattr(self, "initial_state")})

        def fmt(subset: FrozenSet[str]) -> str:
            return "{" + ",".join(sorted(subset)) + "}" if subset else "∅"

        queue: deque[FrozenSet[str]] = deque([start_set])
        seen: Set[FrozenSet[str]] = {start_set}
        dfa_states: Set[str] = set()
        dfa_finals: Set[str] = set()
        dfa_trans: Dict[str, Dict[str, str]] = {}

        while queue:
            cur = queue.popleft()
            cur_name = fmt(cur)
            dfa_states.add(cur_name)
            if cur & finals_nfa:
                dfa_finals.add(cur_name)
            dfa_trans[cur_name] = {}

            for sym in sorted(symbols):
                moved: Set[str] = set()
                for q in cur:
                    tgts = getattr(self, "transitions", {}).get(q, {}).get(sym)
                    if tgts is None:
                        continue
                    if isinstance(tgts, (set, frozenset)):
                        moved.update(tgts)
                    else:
                        moved.add(tgts)
                nxt_set = self.epsilon_closure(moved)
                nxt_name = fmt(nxt_set)
                dfa_trans[cur_name][sym] = nxt_name
                if nxt_set not in seen:
                    seen.add(nxt_set)
                    queue.append(nxt_set)

        return ExtendedDFA(
            states=dfa_states,
            input_symbols=symbols,
            transitions=dfa_trans,
            initial_state=fmt(start_set),
            final_states=dfa_finals,
            allow_partial=False,
        )

    def remove_epsilon(self):
        """Élimine les epsilon-transitions d'un NFA en propageant les transitions."""
        from automata_extensions.fa.nfa import ExtendedNFA

        states = set(getattr(self, "states"))
        symbols = set(getattr(self, "input_symbols"))
        initial = getattr(self, "initial_state")
        finals_orig = set(getattr(self, "final_states"))
        transitions = getattr(self, "transitions", {})

        new_trans: Dict[str, Dict[str, Set[str]]] = {q: {} for q in states}
        new_finals: Set[str] = set(finals_orig)

        for q in states:
            eps_q = self.epsilon_closure({q})
            if eps_q & finals_orig:
                new_finals.add(q)
            for sym in symbols:
                targets: Set[str] = set()
                for p in eps_q:
                    direct = transitions.get(p, {}).get(sym)
                    if direct is None:
                        continue
                    direct_set = set(direct) if isinstance(direct, (set, frozenset)) else {direct}
                    for r in direct_set:
                        targets.update(self.epsilon_closure({r}))
                if targets:
                    new_trans[q][sym] = targets

        return ExtendedNFA(
            states=states,
            input_symbols=symbols,
            transitions=new_trans,
            initial_state=initial,
            final_states=new_finals,
        )

    def _product_dfa(self, other: "ConversionsMixin", accept_mode: str):
        from automata_extensions.fa.dfa import ExtendedDFA

        d1 = self.determinize().complete()
        d2 = other.determinize().complete()
        symbols = set(d1.input_symbols) | set(d2.input_symbols)
        d1 = d1._with_alphabet(symbols)
        d2 = d2._with_alphabet(symbols)

        start = (d1.initial_state, d2.initial_state)
        queue: deque[Tuple[str, str]] = deque([start])
        seen: Set[Tuple[str, str]] = {start}
        states: Set[str] = set()
        finals: Set[str] = set()
        trans: Dict[str, Dict[str, str]] = {}

        def name(p: Tuple[str, str]) -> str:
            return f"({p[0]},{p[1]})"

        while queue:
            p = queue.popleft()
            pname = name(p)
            states.add(pname)
            f1 = p[0] in d1.final_states
            f2 = p[1] in d2.final_states
            if accept_mode == "intersection" and (f1 and f2):
                finals.add(pname)
            elif accept_mode == "union" and (f1 or f2):
                finals.add(pname)
            elif accept_mode == "difference" and (f1 and not f2):
                finals.add(pname)

            trans[pname] = {}
            for sym in sorted(symbols):
                nxt = (d1.transitions[p[0]][sym], d2.transitions[p[1]][sym])
                trans[pname][sym] = name(nxt)
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)

        return ExtendedDFA(
            states=states,
            input_symbols=symbols,
            transitions=trans,
            initial_state=name(start),
            final_states=finals,
            allow_partial=False,
        )

    def product(self, other: "ConversionsMixin"):
        return self._product_dfa(other, "intersection")

    def intersection(self, other: "ConversionsMixin"):
        return self._product_dfa(other, "intersection")

    def union(self, other: "ConversionsMixin"):
        return self._product_dfa(other, "union")

    def difference(self, other: "ConversionsMixin"):
        return self._product_dfa(other, "difference")

    def concatenate(self, other: "ConversionsMixin"):
        from automata_extensions.fa.nfa import ExtendedNFA

        n1 = self.remove_epsilon()
        n2 = other.remove_epsilon()
        symbols = set(n1.input_symbols) | set(n2.input_symbols)
        states = {f"L_{q}" for q in n1.states} | {f"R_{q}" for q in n2.states}
        trans: Dict[str, Dict[str, Set[str]]] = {}

        for q in n1.states:
            src = f"L_{q}"
            trans[src] = {}
            for sym, tgts in n1.transitions.get(q, {}).items():
                trans[src][sym] = {f"R_{t}" if (q in n1.final_states and sym == "") else f"L_{t}" for t in tgts}
            if q in n1.final_states:
                trans[src].setdefault("", set()).add(f"R_{n2.initial_state}")

        for q in n2.states:
            src = f"R_{q}"
            trans[src] = {sym: {f"R_{t}" for t in tgts} for sym, tgts in n2.transitions.get(q, {}).items()}

        return ExtendedNFA(
            states=states,
            input_symbols=symbols,
            transitions=trans,
            initial_state=f"L_{n1.initial_state}",
            final_states={f"R_{q}" for q in n2.final_states},
        )

    def kleene_star(self):
        from automata_extensions.fa.nfa import ExtendedNFA

        n = self.remove_epsilon()
        new_init = "__star_init__"
        while new_init in n.states:
            new_init += "_"
        states = set(n.states) | {new_init}
        trans: Dict[str, Dict[str, Set[str]]] = {
            q: {sym: set(tgts) for sym, tgts in n.transitions.get(q, {}).items()}
            for q in n.states
        }
        trans[new_init] = {"": {n.initial_state}}
        for f in n.final_states:
            trans.setdefault(f, {}).setdefault("", set()).add(n.initial_state)

        return ExtendedNFA(
            states=states,
            input_symbols=set(n.input_symbols),
            transitions=trans,
            initial_state=new_init,
            final_states=set(n.final_states) | {new_init},
        )

    def left_quotient(self, word: str):
        """Quotient à gauche w^{-1}L (automate acceptant {u | w u in L})."""
        from automata_extensions.fa.dfa import ExtendedDFA

        dfa = self.determinize().complete()
        cur = dfa.initial_state
        for ch in word:
            cur = dfa.transitions[cur][ch]
        return ExtendedDFA(
            states=set(dfa.states),
            input_symbols=set(dfa.input_symbols),
            transitions={q: dict(m) for q, m in dfa.transitions.items()},
            initial_state=cur,
            final_states=set(dfa.final_states),
            allow_partial=False,
        )

    def right_quotient(self, word: str):
        """Quotient à droite L w^{-1} via renversement + quotient à gauche."""
        rev_word = word[::-1]
        rev_dfa = self.reverse().determinize()
        q_rev = rev_dfa.left_quotient(rev_word)
        return q_rev.reverse().determinize()

    def minimize_hopcroft(self):
        """Minimisation d'un DFA par raffinement de partitions (Hopcroft/Moore)."""
        from automata_extensions.fa.dfa import ExtendedDFA

        dfa = self.determinize().complete()
        reachable = set(dfa.accessible_states())  # type: ignore[attr-defined]
        dfa = dfa.sub_automaton(reachable, allow_partial=False)

        finals = set(dfa.final_states)
        non_finals = set(dfa.states) - finals
        partitions: List[Set[str]] = [p for p in (finals, non_finals) if p]

        def block_of(state: str) -> int:
            for idx, part in enumerate(partitions):
                if state in part:
                    return idx
            raise KeyError(state)

        changed = True
        while changed:
            changed = False
            new_partitions: List[Set[str]] = []
            for part in partitions:
                if len(part) <= 1:
                    new_partitions.append(part)
                    continue
                groups: Dict[Tuple[int, ...], Set[str]] = {}
                for q in part:
                    sig = tuple(block_of(dfa.transitions[q][sym]) for sym in sorted(dfa.input_symbols))
                    groups.setdefault(sig, set()).add(q)
                if len(groups) > 1:
                    changed = True
                new_partitions.extend(groups.values())
            partitions = new_partitions

        state_to_id = {q: f"P{i}" for i, part in enumerate(partitions) for q in part}
        min_states = {f"P{i}" for i in range(len(partitions))}
        min_trans: Dict[str, Dict[str, str]] = {}
        for i, part in enumerate(partitions):
            rep = next(iter(part))
            min_trans[f"P{i}"] = {
                sym: state_to_id[dfa.transitions[rep][sym]]
                for sym in dfa.input_symbols
            }

        return ExtendedDFA(
            states=min_states,
            input_symbols=set(dfa.input_symbols),
            transitions=min_trans,
            initial_state=state_to_id[dfa.initial_state],
            final_states={state_to_id[q] for q in finals},
            allow_partial=False,
        )
