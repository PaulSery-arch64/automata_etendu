"""ExtendedGNFA : GNFA de automata-lib enrichi par mixins."""

from automata.fa.gnfa import GNFA

from automata_extensions.fa.base import ExtendedFA


class ExtendedGNFA(ExtendedFA, GNFA):
    """Automate fini généralisé étendu."""
