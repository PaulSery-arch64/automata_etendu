"""Classe commune ExtendedFA combinant les mixins FA centraux et spécialisés."""

from automata.fa.fa import FA

from automata_extensions.fa.dfa_mixins.hopcroft import HopcroftMixin
from automata_extensions.fa.dfa_mixins.prefix import PrefixMixin
from automata_extensions.fa.fa_mixins.enumeration import EnumerationMixin
from automata_extensions.fa.fa_mixins.pumping import PumpingMixin
from automata_extensions.fa.fa_mixins.traversal import TraversalMixin
from automata_extensions.fa.gnfa_mixins.elimination import EliminationMixin
from automata_extensions.fa.mixins.analyse import AnalyseMixin
from automata_extensions.fa.mixins.conversions import ConversionsMixin
from automata_extensions.fa.mixins.grammaire import GrammaireMixin
from automata_extensions.fa.mixins.visualisation import VisualisationMixin
from automata_extensions.fa.nfa_mixins.thompson import ThompsonMixin


class ExtendedFA(
    AnalyseMixin,
    ConversionsMixin,
    GrammaireMixin,
    VisualisationMixin,
    TraversalMixin,
    EnumerationMixin,
    PumpingMixin,
    HopcroftMixin,
    PrefixMixin,
    ThompsonMixin,
    EliminationMixin,
    FA,
):
    """Base étendue pour automates finis."""
