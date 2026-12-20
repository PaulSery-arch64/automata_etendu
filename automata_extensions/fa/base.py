from automata.fa.fa import FA
from .mixins.analyse import AnalyseMixin
from .mixins.conversions import ConversionsMixin
from .mixins.grammaire import GrammaireMixin
from .mixins.visualisation import VisualisationMixin


class ExtendedFA(
    AnalyseMixin,
    ConversionsMixin,
    GrammaireMixin,
    VisualisationMixin,
    FA,
):
    """Classe de base étendue pour les automates finis."""