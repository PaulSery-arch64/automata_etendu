from automata_extensions.fa.dfa import ExtendedDFA


def _make_dfa_with_dead_and_unreachable():
    """
    q0 --a--> q1 --b--> q2 (final)
    q0 --b--> q3 (puits)
    q4 --a--> q4 (inaccessible)
    """
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q3"},
            "q1": {"a": "q3", "b": "q2"},
            "q2": {"a": "q2", "b": "q3"},
            "q3": {"a": "q3", "b": "q3"},
            "q4": {"a": "q4", "b": "q4"},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def test_accessible_and_coaccessible_and_trim():
    dfa = _make_dfa_with_dead_and_unreachable()

    assert dfa.accessible_states() == frozenset({"q0", "q1", "q2", "q3"})
    assert dfa.coaccessible_states() == frozenset({"q0", "q1", "q2"})
    assert dfa.useful_states() == frozenset({"q0", "q1", "q2"})
    assert not dfa.is_trim()
    assert not dfa.is_empty()

    trimmed = dfa.trim()
    assert trimmed is not dfa
    assert trimmed.states == {"q0", "q1", "q2"}
    assert trimmed.is_trim()


def test_single_state_empty_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q0", "b": "q0"}},
        initial_state="q0",
        final_states=set(),
    )
    assert dfa.accessible_states() == frozenset({"q0"})
    assert dfa.coaccessible_states() == frozenset()
    assert dfa.useful_states() == frozenset()
    assert dfa.is_empty()
    trimmed = dfa.trim()
    assert trimmed.states == {"q0"}
    assert trimmed.final_states == set()