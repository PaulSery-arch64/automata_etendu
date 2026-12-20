from __future__ import annotations

import json
from typing import Any, Dict, List


def dfa_to_dot(dfa: Any, name: str = "DFA") -> str:
    lines: List[str] = [f"digraph {name} {{", "  rankdir=LR;", "  __start [shape=point];"]
    for s in sorted(dfa.states, key=str):
        shape = "doublecircle" if s in dfa.final_states else "circle"
        lines.append(f'  "{s}" [shape={shape}];')
    lines.append(f'  __start -> "{dfa.initial_state}";')
    for src, edges in sorted(dfa.transitions.items(), key=lambda kv: str(kv[0])):
        grouped: Dict[Any, List[str]] = {}
        for sym, dst in edges.items():
            grouped.setdefault(dst, []).append(str(sym))
        for dst, syms in sorted(grouped.items(), key=lambda kv: str(kv[0])):
            label = ",".join(sorted(syms))
            lines.append(f'  "{src}" -> "{dst}" [label="{label}"];')
    lines.append("}")
    return "\n".join(lines)


def dfa_to_tikz(dfa: Any) -> str:
    states = sorted(dfa.states, key=str)
    lines: List[str] = ["\\begin{tikzpicture}[>=Stealth,shorten >=1pt,auto,node distance=2.2cm]"]
    prev: Any = None
    for s in states:
        opts = ["state"]
        if s == dfa.initial_state:
            opts.append("initial")
        if s in dfa.final_states:
            opts.append("accepting")
        pos = "" if prev is None else f"[right=of {prev}]"
        lines.append(f"  \\node[{','.join(opts)}] ({s}) {pos} {{${s}$}};")
        prev = s
    lines.append("  \\path[->]")
    for src, edges in sorted(dfa.transitions.items(), key=lambda kv: str(kv[0])):
        for sym, dst in sorted(edges.items(), key=lambda kv: str(kv[0])):
            loop = "loop above" if src == dst else ""
            lines.append(f"    ({src}) edge [{loop}] node {{{sym}}} ({dst})")
    lines.append("  ;")
    lines.append("\\end{tikzpicture}")
    return "\n".join(lines)


def dfa_to_json(dfa: Any) -> str:
    payload = {
        "states": sorted(map(str, dfa.states)),
        "alphabet": sorted(map(str, dfa.input_symbols)),
        "initial": str(dfa.initial_state),
        "finals": sorted(map(str, dfa.final_states)),
        "transitions": {
            str(src): {str(sym): str(dst) for sym, dst in edges.items()}
            for src, edges in sorted(dfa.transitions.items(), key=lambda kv: str(kv[0]))
        },
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
