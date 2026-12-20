"""Classe commune ExtendedFA combinant les mixins FA."""

from automata.fa.fa import FA

from automata_extensions.fa.mixins.analyse import AnalyseMixin
from automata_extensions.fa.mixins.conversions import ConversionsMixin
from automata_extensions.fa.mixins.grammaire import GrammaireMixin
from automata_extensions.fa.mixins.visualisation import VisualisationMixin


class ExtendedFA(
    AnalyseMixin,
    ConversionsMixin,
    GrammaireMixin,
    VisualisationMixin,
    FA,
):
    """Base étendue pour automates finis."""
