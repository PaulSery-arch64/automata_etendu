from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.pdf_parity_ext import (
    dfa_to_regular_grammar, is_infinite_dfa, is_universal_dfa,
    myhill_nerode_classes, prefix_closed_subautomaton, shuffle_words,
)

def test_pdf_parity_algorithms():
    univ = ExtendedDFA(states={"q0"}, input_symbols={"a"}, transitions={"q0": {"a": "q0"}}, initial_state="q0", final_states={"q0"})
    assert is_universal_dfa(univ) and is_infinite_dfa(univ)
    empty_lang = ExtendedDFA(states={"q0"}, input_symbols={"a"}, transitions={"q0": {"a": "q0"}}, initial_state="q0", final_states=set())
    assert not is_universal_dfa(empty_lang) and not is_infinite_dfa(empty_lang)
    assert prefix_closed_subautomaton(empty_lang).initial_state == "q0"
    assert shuffle_words("ab", "c") == ["abc", "acb", "cab"]
    assert len(myhill_nerode_classes(univ)) == 1
    g = dfa_to_regular_grammar(univ)
    assert ("a", "q0") in g["q0"] and ("ε",) in g["q0"]
