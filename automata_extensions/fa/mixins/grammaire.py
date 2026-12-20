from __future__ import annotations

from typing import Any


class GrammaireMixin:
    """Mixin dédié aux conversions vers/depuis les grammaires formelles."""

    def to_right_linear_grammar(
        self,
        *,
        epsilon_symbol: str = "ε",
        state_prefix: str = "A_",
    ) -> dict[str, Any]:
        """Convertit un automate fini en grammaire régulière droite.

        Retourne un dictionnaire contenant :
        - ``start`` : symbole de départ
        - ``non_terminals`` : ensemble des non-terminaux
        - ``terminals`` : ensemble des symboles terminaux
        - ``productions`` : dict ``non_terminal -> set[tuple[str, ...]]``
        """
        states = set(getattr(self, "states", ()))
        input_symbols = set(getattr(self, "input_symbols", ()))
        initial_state = getattr(self, "initial_state", None)
        final_states = set(getattr(self, "final_states", ()))
        transitions = getattr(self, "transitions", {})

        def nt_name(state: Any) -> str:
            return f"{state_prefix}{state}"

        start = nt_name(initial_state)
        non_terminals = {nt_name(s) for s in states}
        productions: dict[str, set[tuple[str, ...]]] = {nt: set() for nt in non_terminals}

        for state in states:
            src_nt = nt_name(state)
            state_trans = transitions.get(state, {})
            if isinstance(state_trans, dict):
                for symbol, targets in state_trans.items():
                    if isinstance(targets, (set, frozenset, list, tuple)):
                        target_list = list(targets)
                    else:
                        target_list = [targets]
                    for target in target_list:
                        productions[src_nt].add((str(symbol), nt_name(target)))

            if state in final_states:
                productions[src_nt].add((epsilon_symbol,))

        return {
            "start": start,
            "non_terminals": non_terminals,
            "terminals": {str(sym) for sym in input_symbols},
            "productions": productions,
        }
    
    def format_right_linear_grammar(
        self,
        *,
        epsilon_symbol: str = "ε",
        state_prefix: str = "A_",
    ) -> str:
        """Retourne une représentation texte lisible de la grammaire linéaire droite."""
        grammar = self.to_right_linear_grammar(
            epsilon_symbol=epsilon_symbol,
            state_prefix=state_prefix,
        )
        lines = [f"Axiome : {grammar['start']}"]
        for non_terminal in sorted(grammar["productions"]):
            prods = sorted(grammar["productions"][non_terminal])
            rhs = " | ".join(" ".join(sym for sym in prod) for prod in prods) or "∅"
            lines.append(f"  {non_terminal} -> {rhs}")
        return "\n".join(lines)

    def is_right_linear_grammar_valid(
        self,
        *,
        epsilon_symbol: str = "ε",
        state_prefix: str = "A_",
    ) -> bool:
        """Vérifie la cohérence structurelle de la grammaire droite produite."""
        grammar = self.to_right_linear_grammar(
            epsilon_symbol=epsilon_symbol,
            state_prefix=state_prefix,
        )
        non_terminals = set(grammar["non_terminals"])
        terminals = set(grammar["terminals"])
        productions = grammar["productions"]

        if grammar["start"] not in non_terminals:
            return False

        for lhs, rhs_set in productions.items():
            if lhs not in non_terminals:
                return False
            for prod in rhs_set:
                if prod == (epsilon_symbol,):
                    continue
                if len(prod) == 2 and prod[0] in terminals and prod[1] in non_terminals:
                    continue
                return False
        return True