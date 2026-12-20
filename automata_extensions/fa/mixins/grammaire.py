"""Conversion d'automates finis en grammaires linéaires droites."""

from __future__ import annotations

from typing import Dict, Set, Tuple


class GrammaireMixin:
    """Mixin pur (sans __init__) pour la conversion automate -> grammaire."""

    def to_right_linear_grammar(
        self,
        *,
        epsilon_symbol: str = "ε",
        state_prefix: str = "A_",
    ) -> dict:
        states = set(getattr(self, "states"))
        terminals = set(getattr(self, "input_symbols"))
        initial = getattr(self, "initial_state")
        finals = set(getattr(self, "final_states"))
        transitions = getattr(self, "transitions", {})

        non_terminals = {f"{state_prefix}{q}" for q in states}
        productions: Dict[str, Set[Tuple[str, ...]]] = {nt: set() for nt in non_terminals}

        for q in states:
            lhs = f"{state_prefix}{q}"
            if q in finals:
                productions[lhs].add((epsilon_symbol,))
            for sym, tgts in transitions.get(q, {}).items():
                if sym == "":
                    continue
                tgt_set = set(tgts) if isinstance(tgts, (set, frozenset)) else {tgts}
                for tgt in tgt_set:
                    productions[lhs].add((sym, f"{state_prefix}{tgt}"))

        return {
            "start": f"{state_prefix}{initial}",
            "non_terminals": non_terminals,
            "terminals": terminals,
            "productions": productions,
        }

    def format_right_linear_grammar(
        self,
        *,
        epsilon_symbol: str = "ε",
        state_prefix: str = "A_",
    ) -> str:
        grammar = self.to_right_linear_grammar(
            epsilon_symbol=epsilon_symbol,
            state_prefix=state_prefix,
        )
        lines = [f"Axiome : {grammar['start']}"]
        for nt in sorted(grammar["productions"]):
            prods = sorted(grammar["productions"][nt])
            rhs = " | ".join(" ".join(p) for p in prods) or "∅"
            lines.append(f"  {nt} -> {rhs}")
        return "\n".join(lines)

    def is_right_linear_grammar_valid(
        self,
        *,
        epsilon_symbol: str = "ε",
        state_prefix: str = "A_",
    ) -> bool:
        grammar = self.to_right_linear_grammar(
            epsilon_symbol=epsilon_symbol,
            state_prefix=state_prefix,
        )
        nts = set(grammar["non_terminals"])
        terms = set(grammar["terminals"])
        prods = grammar["productions"]
        if grammar["start"] not in nts:
            return False
        for lhs, rhs_set in prods.items():
            if lhs not in nts:
                return False
            for prod in rhs_set:
                if prod == (epsilon_symbol,):
                    continue
                if len(prod) == 2 and prod[0] in terms and prod[1] in nts:
                    continue
                return False
        return True
