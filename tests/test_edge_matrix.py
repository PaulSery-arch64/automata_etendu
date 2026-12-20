from automata_extensions.analysis_ext import coaccessible_states, is_complete_dfa
from automata_extensions.automata_ops_ext import complement_dfa, intersection_dfa, union_dfa
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.pdf_parity_ext import (
    is_infinite_dfa,
    is_universal_dfa,
    myhill_nerode_classes,
    prefix_closed_subautomaton,
)
from automata_extensions.properties import is_empty_dfa, reachable_states

def test_edge_cases():
    sink = ExtendedDFA(
        states={"q0"}, input_symbols={"a"}, transitions={"q0": {"a": "q0"}}, initial_state="q0", final_states=set()
    )
    assert is_empty_dfa(sink) and not is_universal_dfa(sink) and not is_infinite_dfa(sink) and is_complete_dfa(sink)
    assert reachable_states(sink) == {"q0"} and coaccessible_states(sink) == set() and prefix_closed_subautomaton(sink).states == {"q0"}
    two = ExtendedDFA(
        states={"q0", "q1", "p0", "p1"}, input_symbols={"a"},
        transitions={"q0": {"a": "q0"}, "q1": {"a": "q1"}, "p0": {"a": "p1"}, "p1": {"a": "p0"}},
        initial_state="p0", final_states={"p1"},
    )
    assert len(myhill_nerode_classes(two)) >= 2
    assert union_dfa(sink, two).accepts_input("a") and not intersection_dfa(sink, two).accepts_input("a") and complement_dfa(sink).accepts_input("a")
