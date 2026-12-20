from automata_extensions.fa.dfa import ExtendedDFA


def test_to_right_linear_grammar_basic():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"0", "1"},
        transitions={
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )
    grammar = dfa.to_right_linear_grammar()
    assert grammar["start"] == "A_q0"
    assert ("ε",) in grammar["productions"]["A_q1"]
    assert dfa.is_right_linear_grammar_valid()
    assert "Axiome : A_q0" in dfa.format_right_linear_grammar()
