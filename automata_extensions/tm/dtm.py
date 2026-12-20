"""Wrapper léger autour de DTM (automata-lib==9.2.0)."""

from automata.tm.dtm import DTM


class ExtendedDTM(DTM):
    """Machine de Turing déterministe étendue."""
