from automata_extensions.algebra_ext import (
    is_aperiodic_cayley,
    is_monoid_morphism_on_cayley,
    quotient_dfa_by_partition,
)
from automata_extensions.export import dfa_to_dot, dfa_to_json, dfa_to_tikz
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.properties import (
    are_equivalent_dfa,
    find_equivalence_counterexample,
    is_empty_dfa,
    is_finite_dfa,
    is_included_dfa,
    pumping_check_dfa,
)


def test_properties_equivalence_and_inclusion():
    even_a = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q0", "b": "q1"},
        },
        initial_state="q0",
        final_states={"q0"},
    )
    all_words = ExtendedDFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q0", "b": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    assert not is_empty_dfa(even_a)
    assert not is_finite_dfa(even_a)
    assert are_equivalent_dfa(even_a, even_a)
    assert find_equivalence_counterexample(even_a, all_words) == "a"
    assert is_included_dfa(even_a, all_words) is None
    assert is_included_dfa(all_words, even_a) == "a"

    witness = pumping_check_dfa(all_words, lambda w: w.count("a") == w.count("b"))
    assert witness is not None


def test_algebra_ext_and_exports():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    q = quotient_dfa_by_partition(dfa, [["q0"], ["q1"]])
    assert q.transitions[0]["a"] == 1
    assert q.transitions[1]["a"] == 0

    cayley = {0: {0: 0, 1: 1}, 1: {0: 1, 1: 0}}
    assert is_monoid_morphism_on_cayley(cayley, cayley, {0: 0, 1: 1})
    assert not is_aperiodic_cayley(cayley)

    assert "digraph" in dfa_to_dot(dfa)
    assert "tikzpicture" in dfa_to_tikz(dfa)
    assert '"initial": "q0"' in dfa_to_json(dfa)
