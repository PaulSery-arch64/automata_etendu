"""Export DOT, Graphviz et SVG pour les automates finis."""

from __future__ import annotations

from typing import Any


class VisualisationMixin:
    """Mixin de visualisation basé sur la hiérarchie dot() -> graph() -> svg()."""

    def dot(self) -> str:
        """Génère la description Graphviz DOT de l'automate."""
        lines = ["digraph Automaton {", "  rankdir=LR;", "  __start [shape=none, label=\"\"];"]
        for q in sorted(self.states, key=str):
            shape = "doublecircle" if q in self.final_states else "circle"
            lines.append(f'  "{q}" [shape={shape}];')
        lines.append(f'  __start -> "{self.initial_state}";')

        for src in sorted(self.states, key=str):
            src_trans = self.transitions.get(src, {})
            grouped: dict[Any, list[str]] = {}
            for sym, raw in src_trans.items():
                targets = list(raw) if isinstance(raw, (set, frozenset)) else [raw]
                label = "ε" if sym == "" else str(sym)
                for dst in targets:
                    grouped.setdefault(dst, []).append(label)
            for dst, labels in grouped.items():
                lbl = ", ".join(sorted(labels))
                lines.append(f'  "{src}" -> "{dst}" [label="{lbl}"];')

        lines.append("}")
        return "\n".join(lines)

    def graph(self):
        """Retourne un objet `graphviz.Digraph` construit depuis `dot()`."""
        try:
            from graphviz import Source
        except ImportError as exc:
            raise ImportError(
                "Installe 'graphviz' (pip install graphviz) pour utiliser graph()/svg()."
            ) from exc
        return Source(self.dot())

    def svg(self) -> str:
        """Exporte l'automate en SVG (chaîne UTF-8) via Graphviz."""
        return self.graph().pipe(format="svg").decode("utf-8")