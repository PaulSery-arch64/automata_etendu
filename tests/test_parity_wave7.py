import pytest

from automata_extensions.grammars_ext import cyk_accepts, is_cnf
from automata_extensions.pda_tm_ext import describe_machine, validate_word_symbols
from automata_extensions.regex_ops_ext import complete_dfa, product_dfa
from automata_extensions.fa.dfa import ExtendedDFA


def test_word_validation_and_machine_summary():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q0", "b": "q1"},
        },
        initial_state="q0",
        final_states={"q0"},
    )
    assert validate_word_symbols("abba", dfa.input_symbols) == []
    assert validate_word_symbols("abz", dfa.input_symbols) == ["z"]
    info = describe_machine(dfa)
    assert info["type"] == "ExtendedDFA"
    assert info["num_states"] == 2


def test_grammar_edge_cases_and_invalid_product_mode():
    assert not is_cnf({"S"}, {"a"}, "S", {"S": [("a", "b")]})
    assert not cyk_accepts({"S"}, {"a"}, "S", {"S": [("a",)]}, "z")

    d = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    with pytest.raises(ValueError):
        product_dfa(d, d, mode="xor")
    assert complete_dfa(d).states == {"q0"}
