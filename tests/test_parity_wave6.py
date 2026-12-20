from automata_extensions.automata_ops_ext import (
    complement_dfa,
    difference_dfa,
    intersection_dfa,
    summarize_automaton,
    union_dfa,
)
from automata_extensions.fa.dfa import ExtendedDFA


def test_boolean_dfa_ops_and_summary():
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

    comp = complement_dfa(even_a)
    assert comp.accepts_input("a")
    assert not comp.accepts_input("")

    u = union_dfa(even_a, has_a)
    assert u.accepts_input("")
    assert u.accepts_input("a")

    inter = intersection_dfa(even_a, has_a)
    assert inter.accepts_input("aa")
    assert not inter.accepts_input("")

    diff = difference_dfa(even_a, has_a)
    assert diff.accepts_input("")
    assert not diff.accepts_input("aa")

    summary = summarize_automaton(even_a)
    assert summary["type"] == "ExtendedDFA"
    assert summary["num_states"] == 2


def test_public_exports_present():
    import automata_extensions as ext

    for name in (
        "minimize_dfa",
        "nfa_to_dfa_subset",
        "dfa_to_mermaid",
        "dfa_to_svg",
        "complement_dfa",
        "summarize_automaton",
    ):
        assert hasattr(ext, name)
