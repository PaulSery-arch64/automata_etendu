"""Extension pédagogique et non intrusive de automata-lib==9.2.0."""

from automata_extensions.fa import (
    ExtendedDFA,
    ExtendedFA,
    ExtendedGNFA,
    ExtendedNFA,
)
from automata_extensions.regex import (
    Concat,
    Empty,
    Epsilon,
    RegexNode,
    Star,
    Symbol,
    Union,
    parse_regex,
)
from automata_extensions.grammar import (
    ContextFreeGrammar,
    DerivationTree,
    Grammar,
    GrammarNode,
    RegularGrammar,
)
from automata_extensions.algebra import (
    SyntacticMonoid,
    TransitionMonoid,
    is_morphism,
    myhill_nerode_partition,
)
from automata_extensions.equations import (
    ArdenEquation,
    solve_arden,
    solve_linear_system,
)
from automata_extensions.traces import (
    ExecutionTrace,
    trace_dfa,
    trace_nfa,
)

__all__ = [
    "ExtendedFA",
    "ExtendedDFA",
    "ExtendedNFA",
    "ExtendedGNFA",
    "RegexNode",
    "Empty",
    "Epsilon",
    "Symbol",
    "Union",
    "Concat",
    "Star",
    "parse_regex",
    "Grammar",
    "RegularGrammar",
    "ContextFreeGrammar",
    "DerivationTree",
    "GrammarNode",
    "SyntacticMonoid",
    "TransitionMonoid",
    "myhill_nerode_partition",
    "is_morphism",
    "ArdenEquation",
    "solve_arden",
    "solve_linear_system",
    "ExecutionTrace",
    "trace_dfa",
    "trace_nfa",
]
