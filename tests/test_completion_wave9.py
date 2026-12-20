from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.pdf_completion_ext import ParseTree, brzozowski_dfa, find_distinguishing_word


def test_completion_algorithms():
    a = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q0"}},
        initial_state="q0",
        final_states={"q1"},
    )
    b = ExtendedDFA(
        states={"p0"},
        input_symbols={"a"},
        transitions={"p0": {"a": "p0"}},
        initial_state="p0",
        final_states={"p0"},
    )
    witness = find_distinguishing_word(a, b)
    assert witness == ""
    assert find_distinguishing_word(a, a) is None

    minimized = brzozowski_dfa(a)
    assert minimized.accepts_input("a")
    assert not minimized.accepts_input("")

    tree = ParseTree("S", [ParseTree("a"), ParseTree("A", [ParseTree("ε")])])
    assert "S" in tree.to_text() and "ε" in tree.to_text()
