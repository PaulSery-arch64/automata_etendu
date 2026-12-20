from automata_extensions.codes_ext import is_biprefix, is_prefix_free, is_suffix_free, unique_decode
from automata_extensions.dfa_algorithms_ext import (
    are_isomorphic_dfa,
    dfa_trace_to_html,
    hopcroft_partition,
    residual_language_words,
)
from automata_extensions.fa.dfa import ExtendedDFA


def test_codes_and_decoding():
    code = ["0", "10", "11"]
    assert is_prefix_free(code)
    assert not is_suffix_free(code)
    assert not is_biprefix(code)
    assert unique_decode(code, "10011") == ["10", "0", "11"]


def test_hopcroft_isomorphism_residuals_and_html():
    d1 = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q0"}, "q2": {"a": "q1"}},
        initial_state="q0",
        final_states={"q0"},
    )
    d2 = ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={"p0": {"a": "p1"}, "p1": {"a": "p0"}},
        initial_state="p0",
        final_states={"p0"},
    )
    part = hopcroft_partition(d1)
    assert len(part) == 2
    assert are_isomorphic_dfa(d1, d2)
    assert "a" in residual_language_words(d1, "q1", max_length=2)

    html = dfa_trace_to_html(d2, "aa")
    assert "ACCEPTED" in html and "<table" in html
