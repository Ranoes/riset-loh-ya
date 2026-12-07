"""Per-template OOP builders for FILKOM UB v3.0 & RDMC .docx generation."""

from .base import AcademicTemplateBuilder, BaseDocxBuilder
from .diagram import DiagramRenderer
from .praproposal import PraproposalBuilder
from .proposal import ProposalBuilder
from .rdmc import RdmcBuilder
from .skripsi import SkripsiBuilder

__all__ = [
    "AcademicTemplateBuilder",
    "BaseDocxBuilder",
    "DiagramRenderer",
    "PraproposalBuilder",
    "ProposalBuilder",
    "RdmcBuilder",
    "SkripsiBuilder",
]
