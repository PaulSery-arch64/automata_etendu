from automata_extensions.fa.dfa import ExtendedDFA


def test_complete_complement_and_reverse():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1", "b": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )
    assert not dfa.is_complete()

    comp = dfa.complete()
    assert comp.is_complete()
    assert comp.accepts_input("b") is False

    compl = dfa.complement()
    assert compl.accepts_input("") is True
    assert compl.accepts_input("a") is False
    assert compl.accepts_input("b") is True

    rev = dfa.reverse()
    assert rev.final_states == {"q0"}
    assert "digraph Automaton" in dfa.dot()


def test_scc_and_cycle():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q1"},
    )
    assert dfa.has_cycle() is True
    sccs = dfa.strongly_connected_components()
    assert frozenset({"q0", "q1"}) in sccs
