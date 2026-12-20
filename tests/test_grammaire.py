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
    assert grammar["terminals"] == {"0", "1"}
    assert ("ε",) in grammar["productions"]["A_q1"]
    assert ("0", "A_q0") in grammar["productions"]["A_q0"]
    assert dfa.is_right_linear_grammar_valid()


def test_to_right_linear_grammar_accepts_epsilon():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    grammar = dfa.to_right_linear_grammar()
    assert ("ε",) in grammar["productions"]["A_q0"]
    assert dfa.is_right_linear_grammar_valid()


def test_to_right_linear_grammar_empty_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )
    grammar = dfa.to_right_linear_grammar()
    assert grammar["productions"]["A_q0"] == {("a", "A_q0")}
    assert dfa.is_right_linear_grammar_valid()


def test_format_right_linear_grammar():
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
    rendered = dfa.format_right_linear_grammar()
    assert "Axiome : A_q0" in rendered
    assert "A_q1 ->" in rendered
    assert "ε" in rendered