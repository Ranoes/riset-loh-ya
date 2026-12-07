"""FILKOM UB v3.0 Proposal Skripsi builder."""

from __future__ import annotations

from .base import AcademicTemplateBuilder


class ProposalBuilder(AcademicTemplateBuilder):
    """Builds Proposal Skripsi .docx from Template-ProposalSkripsi-v3.0.docx."""

    default_template = "Template-ProposalSkripsi-v3.0.docx"
    is_proposal = True

    def populate(self, data: dict) -> None:
        self.update_cover(data)
        self.populate_academic_body(data)
