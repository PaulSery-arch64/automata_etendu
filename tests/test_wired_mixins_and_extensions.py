from automata_extensions.algebra import SyntacticMonoid
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA
from automata_extensions.grammar import ContextFreeGrammar
from automata_extensions.pda import ExtendedDPDA
from automata_extensions.tm import ExtendedDTM


def test_wired_mixins_and_subpackages():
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
    assert dfa.bfs() == ["q0", "q1"]
    assert dfa.shortest_word_to_accept() == ""
    assert "a" in dfa.enumerate_words(max_count=5) or "aa" in dfa.enumerate_words(max_count=5)
    assert dfa.pumping_length_bound() == 2
    assert dfa.is_minimal()
    assert len(dfa.equivalence_classes()) >= 1
    assert dfa.largest_prefix_closed_subautomaton().initial_state == "q0"

    nfa = ExtendedNFA.from_regex("(a|b)*")
    assert nfa.determinize().accepts_input("abba")

    sm = SyntacticMonoid.from_dfa(dfa)
    assert isinstance(sm.is_aperiodic(), bool)

    cfg = ContextFreeGrammar(
        non_terminals={"S", "A"},
        terminals={"a"},
        start="S",
        productions={"S": {("A", "A")}, "A": {("a",)}},
    )
    assert cfg.is_cnf()
    assert cfg.nullable_non_terminals() == set()

    assert ExtendedDPDA is not None
    assert ExtendedDTM is not None
