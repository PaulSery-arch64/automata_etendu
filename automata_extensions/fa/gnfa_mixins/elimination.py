"""Élimination d'états GNFA vers regex."""

from __future__ import annotations

from typing import Dict, Tuple


class EliminationMixin:
    def to_regex_expr(self) -> str:
        states = list(getattr(self, "states"))
        transitions = getattr(self, "transitions", {})
        edges: Dict[Tuple[str, str], str] = {}
        for src, mapping in transitions.items():
            for sym, tgt in mapping.items():
                label = "ε" if sym == "" else str(sym)
                targets = sorted(tgt) if isinstance(tgt, (set, frozenset)) else [tgt]
                for dst in targets:
                    key = (src, dst)
                    edges[key] = f"({edges[key]}|{label})" if key in edges else label

        start = getattr(self, "initial_state")
        finals = sorted(getattr(self, "final_states"))
        target = finals[0] if finals else start
        elim = [q for q in states if q not in (start, target)]

        for k in elim:
            preds = [u for (u, v) in list(edges) if v == k and u != k]
            succs = [v for (u, v) in list(edges) if u == k and v != k]
            loop = edges.get((k, k))
            loop_expr = f"({loop})*" if loop else ""
            for u in preds:
                for v in succs:
                    path = f"{edges[(u, k)]}{loop_expr}{edges[(k, v)]}"
                    uv = (u, v)
                    edges[uv] = f"({edges[uv]}|{path})" if uv in edges else path
            for key in [e for e in list(edges) if k in e]:
                del edges[key]

        return edges.get((start, target), "∅")
