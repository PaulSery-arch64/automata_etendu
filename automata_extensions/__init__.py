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

from .analysis_ext import (
    coaccessible_states,
    enumerate_accepted_words,
    is_complete_dfa,
    scc_count_dfa,
    trim_states,
)
from .codes_ext import is_biprefix, is_prefix_free, is_suffix_free, unique_decode
from .dfa_algorithms_ext import (
    are_isomorphic_dfa,
    dfa_trace_to_html,
    hopcroft_partition,
    residual_language_words,
)
from .export import dfa_to_dot, dfa_to_json, dfa_to_tikz
from .grammars_ext import cyk_accepts, is_cnf, normalize_productions, solve_arden_2vars
from .properties import (
    PumpingWitness,
    are_equivalent_dfa,
    find_equivalence_counterexample,
    is_empty_dfa,
    is_finite_dfa,
    is_included_dfa,
    pumping_check_dfa,
    reachable_states,
)
from .regex_ops_ext import (
    BrzozowskiNode,
    brzozowski_derivative,
    complete_dfa,
    product_dfa,
    reverse_dfa,
    reverse_word,
)

from .conversions_ext import has_cycle_dfa, minimize_dfa, nfa_to_dfa_subset
from .export_diagrams_ext import dfa_to_mermaid, dfa_to_svg

from .automata_ops_ext import (
    complement_dfa,
    difference_dfa,
    intersection_dfa,
    summarize_automaton,
    union_dfa,
)

from .pda_tm_ext import describe_machine, validate_word_symbols

from .pdf_parity_ext import dfa_to_regular_grammar, is_infinite_dfa, is_universal_dfa, myhill_nerode_classes, prefix_closed_subautomaton, shuffle_words
