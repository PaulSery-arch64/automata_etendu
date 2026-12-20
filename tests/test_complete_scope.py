"""Tests exhaustifs sur regex, grammaires CNF/CYK, monoïdes, traces, PDA et TM."""

from automata_extensions.algebra import SyntacticMonoid, is_morphism
from automata_extensions.equations import ArdenEquation, solve_arden_system
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA
from automata_extensions.grammar.grammar import ContextFreeGrammar
from automata_extensions.pda.dpda import ExtendedDPDA
from automata_extensions.regex.parser import parse_regex
from automata_extensions.tm.dtm import ExtendedDTM
from automata_extensions.traces import trace_dfa, trace_nfa


def test_regex_quantifiers_and_thompson() -> None:
    ast = parse_regex("(a|b)+c?d{2}")
    nfa = ExtendedNFA.from_regex("(a|b)+c?d{2}")
    assert nfa.accepts_input("acdd")
    assert nfa.accepts_input("bbdd")
    assert not nfa.accepts_input("d")
    assert ast.alphabet() == {"a", "b", "c", "d"}


def test_cfg_cnf_and_cyk() -> None:
    cfg = ContextFreeGrammar(
        start="S",
        non_terminals={"S"},
        terminals={"a", "b"},
        productions={"S": {("a", "S", "b"), ("ε",)}},
    )
    cnf = cfg.to_cnf()
    assert cnf.format_productions()
    assert cfg.cyk_accepts([])
    assert cfg.cyk_accepts(["a", "b"])
    assert cfg.cyk_accepts(["a", "a", "b", "b"])
    assert not cfg.cyk_accepts(["a", "b", "a"])


def test_monoid_aperiodicity_and_morphism() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q0"}},
        initial_state="q0",
        final_states={"q1"},
    )
    monoid = SyntacticMonoid.from_dfa(dfa)
    assert monoid.order == 2
    assert not monoid.is_aperiodic()
    assert is_morphism(
        lambda x, y: (x + y) % 2 if isinstance(x, int) else "0",
        lambda x, y: x,
        ["0"],
        lambda x: x,
    )


def test_traces_and_arden() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"0", "1"},
        transitions={"q0": {"0": "q0", "1": "q1"}, "q1": {"0": "q0", "1": "q1"}},
        initial_state="q0",
        final_states={"q1"},
    )
    steps, ok = trace_dfa(dfa, "10")
    assert not ok and len(steps) == 3
    nfa = ExtendedNFA.from_regex("0*1")
    nsteps, nok = trace_nfa(nfa, "001")
    assert nok and len(nsteps) == 4
    sol = solve_arden_system([ArdenEquation("L", "a", "b")])
    assert "a" in sol["L"] and "b" in sol["L"]


def test_dpda_and_dtm_wrappers() -> None:
    dpda = ExtendedDPDA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        stack_symbols={"Z", "A"},
        transitions={
            "q0": {"a": {"Z": ("q0", ("A", "Z")), "A": ("q0", ("A", "A"))}},
            "q1": {"b": {"A": ("q1", ())}, "": {"Z": ("q2", ("Z",))}},
            "q2": {},
        },
        initial_state="q0",
        initial_stack_symbol="Z",
        final_states={"q2"},
        acceptance_mode="final_state",
    )
    # Transition ε de q0 -> q1 sur b
    dpda_bal = ExtendedDPDA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        stack_symbols={"Z", "A"},
        transitions={
            "q0": {
                "a": {"Z": ("q0", ("A", "Z")), "A": ("q0", ("A", "A"))},
                "b": {"A": ("q1", ())},
            },
            "q1": {"b": {"A": ("q1", ())}},
        },
        initial_state="q0",
        initial_stack_symbol="Z",
        final_states={"q1"},
        acceptance_mode="final_state",
    )
    assert dpda_bal.accepts_all(["ab", "aabb"])
    assert not dpda_bal.accepts_input("a")

    dtm = ExtendedDTM(
        states={"q0", "q1", "qaccept", "qreject"},
        input_symbols={"0", "1"},
        tape_symbols={"0", "1", "X", "."},
        transitions={
            "q0": {"0": ("q1", "X", "R"), ".": ("qreject", ".", "R")},
            "q1": {"0": ("q1", "0", "R"), "X": ("q1", "X", "R"), ".": ("qaccept", ".", "R")},
        },
        initial_state="q0",
        blank_symbol=".",
        final_states={"qaccept"},
    )
    assert dtm.accepts_input("00")
