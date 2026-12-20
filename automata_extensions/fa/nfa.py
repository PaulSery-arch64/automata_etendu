"""ExtendedNFA : NFA de automata-lib enrichi par mixins."""

from automata.fa.nfa import NFA

from automata_extensions.fa.base import ExtendedFA


class ExtendedNFA(ExtendedFA, NFA):
    """Automate fini non déterministe étendu et immuable."""
