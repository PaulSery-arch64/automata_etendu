from automata_extensions.algebra import SyntacticMonoid, is_morphism
from automata_extensions.equations import solve_arden
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.grammar import DerivationTree, GrammarNode, RegularGrammar
from automata_extensions.regex import parse_regex
from automata_extensions.traces import trace_dfa


def _mod2_dfa() -> ExtendedDFA:
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"0", "1"},
        transitions={
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q1", "1": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )


def test_analysis_relations_and_minimization():
    d1 = _mod2_dfa()
    d2 = _mod2_dfa()
    assert d1.is_equivalent(d2)
    assert d1.is_isomorphic(d2)
    assert d1.counterexample(d2) is None
    assert not d1.is_finite()
    assert d1.minimize_hopcroft().is_equivalent(d1)
    assert "digraph" in d1.dot()
    assert "tikzpicture" in d1.tikz()


def test_traces_and_regex():
    d = _mod2_dfa()
    tr = trace_dfa(d, "11")
    assert tr.accepted is True
    assert len(tr.steps) == 3

    ast = parse_regex("(a|b)*")
    dfa_from_ast = ast.to_dfa()
    assert dfa_from_ast.accepts_input("abba")


def test_grammar_equations_and_algebra():
    rg = RegularGrammar(
        non_terminals={"S"},
        terminals={"a"},
        start="S",
        productions={"S": {("a", "S"), ("ε",)}},
    )
    assert rg.is_right_linear()
    tree = DerivationTree(GrammarNode("S", [GrammarNode("ε")]))
    assert tree.leaves() == ["ε"]

    sol = solve_arden("S", parse_regex("a"), parse_regex("ε"))
    assert str(sol) == "(a)*"

    d = _mod2_dfa()
    sm = SyntacticMonoid.from_dfa(d)
    assert len(sm.elements) >= 2
    assert is_morphism(d, d, {"q0": "q0", "q1": "q1"})
