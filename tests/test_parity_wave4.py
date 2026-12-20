from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.properties import are_equivalent_dfa
from automata_extensions.regex_ops_ext import (
    BrzozowskiNode,
    brzozowski_derivative,
    complete_dfa,
    product_dfa,
    reverse_dfa,
    reverse_word,
)


def test_product_completion_and_reverse():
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
    has_a = ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a", "b"},
        transitions={
            "p0": {"a": "p1", "b": "p0"},
            "p1": {"a": "p1", "b": "p1"},
        },
        initial_state="p0",
        final_states={"p1"},
    )

    inter = product_dfa(even_a, has_a, mode="intersection")
    assert inter.accepts_input("aa")
    assert not inter.accepts_input("bb")

    diff = product_dfa(even_a, has_a, mode="difference")
    assert diff.accepts_input("bb")
    assert not diff.accepts_input("aa")

    partial = ExtendedDFA(
        states={"s0", "s1"},
        input_symbols={"a", "b"},
        transitions={"s0": {"a": "s1"}, "s1": {}},
        initial_state="s0",
        final_states={"s1"},
        allow_partial=True,
    )
    completed = complete_dfa(partial)
    assert "⊥" in completed.states
    assert are_equivalent_dfa(partial, completed)

    rev = reverse_dfa(even_a)
    assert rev["final_state"] == "q0"
    assert reverse_word("abc") == "cba"


def test_brzozowski_derivative():
    star_a = BrzozowskiNode("star", children=(BrzozowskiNode("sym", "a"),))
    d_a = brzozowski_derivative(star_a, "a")
    assert d_a == star_a
    d_b = brzozowski_derivative(star_a, "b")
    assert d_b.kind == "empty"
