from automata_extensions.conversions_ext import has_cycle_dfa, minimize_dfa, nfa_to_dfa_subset
from automata_extensions.export_diagrams_ext import dfa_to_mermaid, dfa_to_svg
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA
from automata_extensions.properties import are_equivalent_dfa


def test_minimize_cycle_and_subset_conversion():
    redundant = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q0"}, "q2": {"a": "q1"}},
        initial_state="q0",
        final_states={"q0"},
    )
    mini = minimize_dfa(redundant)
    assert len(mini.states) == 2
    assert are_equivalent_dfa(redundant, mini)
    assert has_cycle_dfa(redundant)

    nfa = ExtendedNFA.from_regex("(0|1)*1")
    converted = nfa_to_dfa_subset(nfa)
    assert converted.accepts_input("101")
    assert not converted.accepts_input("100")


def test_mermaid_and_svg_exports():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    mermaid = dfa_to_mermaid(dfa)
    svg = dfa_to_svg(dfa)
    assert "stateDiagram-v2" in mermaid
    assert "<svg" in svg and "</svg>" in svg
