"""Export DOT, Graphviz Digraph, SVG et TikZ pour les automates."""

from __future__ import annotations

from typing import Set


class VisualisationMixin:
    """Mixin pur (sans __init__) pour la visualisation d'automates."""

    def dot(self) -> str:
        states = sorted(getattr(self, "states"))
        initial = getattr(self, "initial_state")
        finals: Set[str] = set(getattr(self, "final_states"))
        transitions = getattr(self, "transitions", {})

        lines = [
            "digraph Automaton {",
            "  rankdir=LR;",
            '  __start [shape=none, label=""];',
            f'  __start -> "{initial}";',
        ]
        for q in states:
            shape = "doublecircle" if q in finals else "circle"
            lines.append(f'  "{q}" [shape={shape}];')

        for q in states:
            for sym, tgts in sorted(transitions.get(q, {}).items()):
                label = "ε" if sym == "" else sym
                tgt_set = sorted(tgts) if isinstance(tgts, (set, frozenset)) else [tgts]
                for tgt in tgt_set:
                    lines.append(f'  "{q}" -> "{tgt}" [label="{label}"];')
        lines.append("}")
        return "\n".join(lines)

    def graph(self):
        import graphviz

        return graphviz.Source(self.dot())

    def svg(self) -> str:
        return self.graph().pipe(format="svg").decode("utf-8")

    def tikz(self) -> str:
        states = sorted(getattr(self, "states"))
        initial = getattr(self, "initial_state")
        finals: Set[str] = set(getattr(self, "final_states"))
        transitions = getattr(self, "transitions", {})

        lines = [r"\begin{tikzpicture}[>=stealth, node distance=2.4cm, auto]"]
        prev = None
        for q in states:
            opts = ["state"]
            if q == initial:
                opts.append("initial")
            if q in finals:
                opts.append("accepting")
            pos = "" if prev is None else f", right=of {prev}"
            safe = q.replace("_", "")
            lines.append(f"  \node[{', '.join(opts)}{pos}] ({safe}) {{{q}}};")
            prev = safe
        lines.append(r"  \path[->]")
        for q in states:
            src = q.replace("_", "")
            for sym, tgts in sorted(transitions.get(q, {}).items()):
                label = r"$\varepsilon$" if sym == "" else sym
                tgt_set = sorted(tgts) if isinstance(tgts, (set, frozenset)) else [tgts]
                for tgt in tgt_set:
                    dst = tgt.replace("_", "")
                    lines.append(f"    ({src}) edge node {{{label}}} ({dst})")
        lines.append("  ;")
        lines.append(r"\end{tikzpicture}")
        return "\n".join(lines)
