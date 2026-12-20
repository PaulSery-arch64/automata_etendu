from automata_extensions.fa.dfa import ExtendedDFA


def _dfa_even_a():
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q0", "b": "q1"},
        },
        initial_state="q0",
        final_states={"q0"},
    )


def _dfa_even_a_redundant():
    return ExtendedDFA(
        states={"s0", "s1", "s2"},
        input_symbols={"a", "b"},
        transitions={
            "s0": {"a": "s1", "b": "s0"},
            "s1": {"a": "s2", "b": "s1"},
            "s2": {"a": "s1", "b": "s2"},
        },
        initial_state="s0",
        final_states={"s0", "s2"},
    )


def test_equivalence_subset_and_minimize():
    a1 = _dfa_even_a()
    a2 = _dfa_even_a_redundant()

    assert a1.language_subset(a2) is True
    assert a2.language_subset(a1) is True
    assert a1.is_equivalent(a2) is True

    mini = a2.minimize_hopcroft()
    assert len(mini.states) == 2
    assert mini.is_equivalent(a1) is True

    inter = a1.intersection(a1)
    assert inter.is_equivalent(a1) is True
