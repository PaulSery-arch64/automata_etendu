from automata_extensions.analysis_ext import (
    coaccessible_states,
    enumerate_accepted_words,
    is_complete_dfa,
    scc_count_dfa,
    trim_states,
)
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.grammars_ext import cyk_accepts, is_cnf, solve_arden_2vars


def test_grammars_cnf_cyk_and_arden_2vars():
    nt = {"S", "A", "B"}
    t = {"a", "b"}
    prods = {
        "S": [("A", "B"), ("ε",)],
        "A": [("a",)],
        "B": [("b",)],
    }
    assert is_cnf(nt, t, "S", prods)
    assert cyk_accepts(nt, t, "S", prods, "")
    assert cyk_accepts(nt, t, "S", prods, "ab")
    assert not cyk_accepts(nt, t, "S", prods, "ba")
    assert not cyk_accepts(nt, t, "S", prods, "a")

    sol = solve_arden_2vars("a", "b", "ε", "b", "a", "∅")
    assert set(sol.keys()) == {"X1", "X2"}
    assert "X1" not in sol["X1"]


def test_analysis_ext_dfa_properties():
    dfa = ExtendedDFA(
        states={"q0", "q1", "dead"},
        input_symbols={"0", "1"},
        transitions={
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"},
            "dead": {"0": "dead", "1": "dead"},
        },
        initial_state="q0",
        final_states={"q1"},
    )
    assert is_complete_dfa(dfa)
    assert "dead" not in coaccessible_states(dfa)
    assert trim_states(dfa) == {"q0", "q1"}
    assert scc_count_dfa(dfa) == 2
    words = enumerate_accepted_words(dfa, max_length=3)
    assert "1" in words and "01" in words and "11" in words
