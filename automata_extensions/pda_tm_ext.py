from __future__ import annotations

from typing import Any, Dict, Iterable, List


def validate_word_symbols(word: Iterable[str], alphabet: Iterable[str]) -> List[str]:
    """Retourne la liste des symboles absents de l'alphabet (vide si tout est valide)."""
    allowed = set(alphabet)
    return [sym for sym in word if sym not in allowed]


def describe_machine(machine: Any) -> Dict[str, Any]:
    """Résumé générique compatible DFA, NFA, DPDA et DTM."""
    states = getattr(machine, "states", ())
    input_symbols = getattr(machine, "input_symbols", ())
    stack_symbols = getattr(machine, "stack_alphabet", getattr(machine, "tape_symbols", ()))
    return {
        "type": type(machine).__name__,
        "num_states": len(states),
        "input_alphabet_size": len(input_symbols),
        "auxiliary_alphabet_size": len(stack_symbols) if hasattr(stack_symbols, "__len__") else 0,
    }
