from __future__ import annotations

from typing import Any, List


def dfa_to_mermaid(dfa: Any, direction: str = "LR") -> str:
    lines: List[str] = [f"stateDiagram-v2", f"    direction {direction}", f"    [*] --> {dfa.initial_state}"]
    for src, edges in sorted(dfa.transitions.items(), key=lambda kv: str(kv[0])):
        for sym, dst in sorted(edges.items(), key=lambda kv: str(kv[0])):
            lines.append(f"    {src} --> {dst} : {sym}")
    for f in sorted(dfa.final_states, key=str):
        lines.append(f"    {f} --> [*]")
    return "\n".join(lines)


def dfa_to_svg(dfa: Any, radius: int = 24, spacing: int = 110) -> str:
    states = sorted(dfa.states, key=str)
    width = max(240, spacing * (len(states) + 1))
    height = 160
    cy = 80
    pos = {s: (spacing * (i + 1), cy) for i, s in enumerate(states)}

    elements: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<defs><marker id='arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M 0 1 L 10 5 L 0 9 z' fill='#111'/></marker></defs>",
    ]

    init_x, init_y = pos[dfa.initial_state]
    elements.append(f"<line x1='{init_x - radius - 35}' y1='{init_y}' x2='{init_x - radius}' y2='{init_y}' stroke='#111' stroke-width='2' marker-end='url(#arrow)'/>")

    for src, edges in sorted(dfa.transitions.items(), key=lambda kv: str(kv[0])):
        if src not in pos:
            continue
        x1, y1 = pos[src]
        for sym, dst in sorted(edges.items(), key=lambda kv: str(kv[0])):
            if dst not in pos:
                continue
            x2, y2 = pos[dst]
            if src == dst:
                elements.append(f"<path d='M {x1 - 10} {y1 - radius} C {x1 - 30} {y1 - 65}, {x1 + 30} {y1 - 65}, {x1 + 10} {y1 - radius}' fill='none' stroke='#333' stroke-width='1.5' marker-end='url(#arrow)'/>")
                elements.append(f"<text x='{x1}' y='{y1 - 62}' text-anchor='middle' font-size='12'>{sym}</text>")
            else:
                elements.append(f"<line x1='{x1 + radius}' y1='{y1}' x2='{x2 - radius}' y2='{y2}' stroke='#333' stroke-width='1.5' marker-end='url(#arrow)'/>")
                elements.append(f"<text x='{(x1 + x2) // 2}' y='{y1 - 10}' text-anchor='middle' font-size='12'>{sym}</text>")

    for s in states:
        cx, cy_s = pos[s]
        elements.append(f"<circle cx='{cx}' cy='{cy_s}' r='{radius}' fill='#fff' stroke='#111' stroke-width='2'/>")
        if s in dfa.final_states:
            elements.append(f"<circle cx='{cx}' cy='{cy_s}' r='{radius - 5}' fill='none' stroke='#111' stroke-width='1.5'/>")
        elements.append(f"<text x='{cx}' y='{cy_s + 4}' text-anchor='middle' font-size='13'>{s}</text>")

    elements.append("</svg>")
    return "\n".join(elements)
