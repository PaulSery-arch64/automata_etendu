"""Wrapper léger autour de DPDA (automata-lib==9.2.0)."""

from automata.pda.dpda import DPDA


class ExtendedDPDA(DPDA):
    """Automate à pile déterministe étendu."""
