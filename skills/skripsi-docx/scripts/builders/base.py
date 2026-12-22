"""Base OOP classes and shared XML/block helpers for .docx template builders."""

from __future__ import annotations

import copy
import os
import re
import tempfile
from abc import ABC, abstractmethod
from pathlib import Path

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm

from .chart import ChartRenderer
from .diagram import DiagramRenderer
from .omml import latex_to_omml_element

_INLINE_TOKEN_RE = re.compile(
    r"(\\\$)"
    r"|(\$\$.+?\$\$)"
    r"|(\$(?!\s)[^$\n]+?(?<!\s)\$)"
    r"|(`[^`\n]+`)"
    r"|(\[[^\]]+\]\(https?://[^\s)]+\))"
    r"|(https?://[^\s<>\]\"']+)"
    r"|(\n)"
    r"|(\*\*\*.+?\*\*\*)"
    r"|(\*\*.+?\*\*)"
    r"|((?<!\*)\*(?!\s).+?(?<!\s)\*(?!\*))",
    re.DOTALL,
)
_BR_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)
_CAPTION_PREFIX_RE = re.compile(
    r"^(?:Tabel|Gambar)\s+(?:(?:\d+(?:\.\d+)*|[A-Z]\.\d+|L\d+\.\d+)\s*[:.\-]?\s*)?",
    re.IGNORECASE,
)


def _get_list_separator() -> str:
    """Return the host list separator (';' on Indonesian Windows, ',' otherwise)."""
    if os.name == "nt":
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\International") as key:
                val, _ = winreg.QueryValueEx(key, "sList")
                if val in (";", ","):
                    return str(val)
        except OSError:
            pass
    return ";" if os.name == "nt" else ","


def _looks_like_math(expr: str) -> bool:
    """Distinguish LaTeX formulas ($H_0$, $p < 0.05$) from currency prose ($100 to $200)."""
    s = expr.strip()
    if not s:
        return False
    if re.match(r"^\d+(?:[.,]\d+)?(?:\s+[A-Za-z]{2,}\b|\s*$)", s):
        return False
    if any(ch in s for ch in ("\\", "^", "_", "=", "<", ">", "+", "{", "}", "×", "±", "≤", "≥", "≠")):
        return True
    return bool(re.match(r"^[A-Za-z](?:[A-Za-z0-9]*|\s*[-+/*]\s*[A-Za-z0-9]+)*$", s))


def _split_url_trailing(raw_url: str) -> tuple[str, str]:
    """Separate trailing sentence punctuation (e.g. '.', ',', ')') from bare URLs."""
    url = raw_url
    trail = ""
    while url:
        last = url[-1]
        if last in ".,;:!?\"'":
            trail = last + trail
            url = url[:-1]
        elif last == ")" and url.count(")") > url.count("("):
            trail = last + trail
            url = url[:-1]
        elif last == "]" and url.count("]") > url.count("["):
            trail = last + trail
            url = url[:-1]
        else:
            break
    return url, trail


class BaseDocxBuilder(ABC):
    """Abstract base builder implementing the template -> populate -> save lifecycle."""

    default_template: str = ""

    def __init__(self, template_path: str | None = None) -> None:
        self.template_path = self._resolve_template(template_path)
        self.doc: docx.Document | None = None
        self.warnings: list[str] = []
        self.diagram_renderer = DiagramRenderer(warnings=self.warnings)
        self.chart_renderer = ChartRenderer(warnings=self.warnings)
        self._diagram_dir: str = ""
        self._current_chapter_num: int = 0
        self._chapter_table_seq: int = 0
        self._chapter_figure_seq: int = 0
        self._in_appendix: bool = False

    def _resolve_template(self, custom_path: str | None) -> str:
        """Resolve template: explicit override -> CWD workspace file -> bundled plugin template."""
        if custom_path:
            if not os.path.exists(custom_path):
                raise FileNotFoundError(f"Custom template not found: {custom_path}")
            return custom_path
        if self.default_template:
            if os.path.exists(self.default_template):
                return self.default_template
            bundled = Path(__file__).resolve().parents[2] / "resources" / "templates" / self.default_template
            if bundled.exists():
                return str(bundled)
        return self.default_template

    def create_document(self) -> docx.Document:
        """Load the configured .docx template or initialize a blank document."""
        if self.template_path and os.path.exists(self.template_path):
            return docx.Document(self.template_path)
        if self.template_path:
            raise FileNotFoundError(f"Template not found in CWD or bundled resources: {self.template_path}")
        return docx.Document()

    @abstractmethod
    def populate(self, data: dict) -> None:
        """Populate document content from parsed JSON payload."""

    def build(self, data: dict, output_path: str) -> list[str]:
        """Run the full build pipeline and write output_path."""
        self.warnings.clear()
        self.diagram_renderer.last_engines.clear()
        self._current_chapter_num = 0
        self._chapter_table_seq = 0
        self._chapter_figure_seq = 0
        self._in_appendix = False
        self.doc = self.create_document()
        with tempfile.TemporaryDirectory() as tmp_dir:
            self._diagram_dir = tmp_dir
            self.populate(data)
            self.doc.save(output_path)
        self._diagram_dir = ""
        return self.warnings

    @staticmethod
    def _resolve_researchers(meta: dict) -> list[dict[str, str]]:
        """Return 1 researcher (default solo) or multiple researchers when meta['peneliti'] is provided."""
        raw = meta.get("peneliti")
        if isinstance(raw, list) and raw:
            out: list[dict[str, str]] = []
            for entry in raw:
                if isinstance(entry, dict) and (entry.get("nama") or entry.get("nim")):
                    out.append(
                        {
                            "nama": str(entry.get("nama", "Nama Mahasiswa")).strip(),
                            "nim": str(entry.get("nim", "-")).strip(),
                            "email": str(entry.get("email", "")).strip(),
                        }
                    )
            if out:
                return out
        return [
            {
                "nama": str(meta.get("nama", "Nama Mahasiswa")).strip(),
                "nim": str(meta.get("nim", "123456789")).strip(),
                "email": str(meta.get("email", "")).strip(),
            }
        ]

    @staticmethod
    def set_para_text_preserve_style(para, text: str) -> None:
        """Replace paragraph text while keeping first run formatting if available."""
        if not para.runs:
            para.text = text
            return
        first_run = para.runs[0]
        for r in para.runs[1:]:
            r._element.getparent().remove(r._element)
        first_run.text = text

    @classmethod
    def set_para_inline_preserve_style(cls, para, text: str, allow_bold: bool = False) -> None:
        """Replace paragraph text using first run's rPr while rendering inline formatting, URLs, and OMML."""
        template_rPr = copy.deepcopy(para.runs[0]._r.rPr) if para.runs and para.runs[0]._r.rPr is not None else None
        for child in list(para._p):
            if not child.tag.endswith("}pPr"):
                para._p.remove(child)
        cls.add_inline_formatted_runs(para, text, allow_bold=allow_bold, template_rPr=template_rPr)

    @staticmethod
    def insert_paragraph_after(anchor_para, text: str = "", style_name: str | None = None):
        """Insert a new paragraph directly after anchor_para in XML document order."""
        new_p = OxmlElement("w:p")
        anchor_para._p.addnext(new_p)
        from docx.text.paragraph import Paragraph

        p = Paragraph(new_p, anchor_para._parent)
        if style_name:
            p.style = style_name
        elif anchor_para.style:
            p.style = anchor_para.style
        if text:
            p.add_run(text)
        return p

    def resolve_style(self, candidates: list[str]) -> str | None:
        assert self.doc is not None
        existing = {s.name for s in self.doc.styles}
        for name in candidates:
            if name in existing:
                return name
        return None

    def insert_paragraph(
        self,
        text: str,
        style_candidates: list[str],
        bold: bool | None = None,
        align=None,
    ):
        assert self.doc is not None
        style_name = self.resolve_style(style_candidates)
        p = self.doc.add_paragraph(style=style_name) if style_name else self.doc.add_paragraph()
        run = p.add_run(text)
        if bold is not None:
            run.bold = bold
        if align is not None:
            p.alignment = align
        return p

    @staticmethod
    def _apply_run_style(r, template_rPr, bold: bool | None, italic: bool, allow_bold: bool) -> None:
        if template_rPr is not None:
            r._r.insert(0, copy.deepcopy(template_rPr))
        if bold is True and allow_bold:
            r.bold = True
        elif not allow_bold and r._r.rPr is not None and r._r.rPr.find(qn("w:b")) is not None:
            r.bold = False
        if italic:
            r.italic = True

    @staticmethod
    def _add_hyperlink_run(
        para,
        url: str,
        display_text: str,
        template_rPr=None,
        bold: bool | None = None,
        italic: bool = False,
        allow_bold: bool = False,
    ) -> None:
        part = para.part
        r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
        h_el = OxmlElement("w:hyperlink")
        h_el.set(qn("r:id"), r_id)
        h_el.set(qn("r:history"), "1")

        r_el = OxmlElement("w:r")
        rPr = copy.deepcopy(template_rPr) if template_rPr is not None else OxmlElement("w:rPr")
        if not allow_bold:
            for b_tag in (qn("w:b"), qn("w:bCs")):
                existing_b = rPr.find(b_tag)
                if existing_b is not None:
                    rPr.remove(existing_b)
        elif bold is True and rPr.find(qn("w:b")) is None:
            rPr.append(OxmlElement("w:b"))
        if italic and rPr.find(qn("w:i")) is None:
            rPr.append(OxmlElement("w:i"))

        has_hyperlink_style = False
        try:
            has_hyperlink_style = any(s.name == "Hyperlink" for s in para._parent.part.document.styles)
        except Exception:
            has_hyperlink_style = False

        if has_hyperlink_style:
            if rPr.find(qn("w:rStyle")) is None:
                rs = OxmlElement("w:rStyle")
                rs.set(qn("w:val"), "Hyperlink")
                rPr.insert(0, rs)
        else:
            if rPr.find(qn("w:color")) is None:
                c = OxmlElement("w:color")
                c.set(qn("w:val"), "0563C1")
                rPr.append(c)
            if rPr.find(qn("w:u")) is None:
                u = OxmlElement("w:u")
                u.set(qn("w:val"), "single")
                rPr.append(u)

        r_el.append(rPr)
        t_el = OxmlElement("w:t")
        if display_text.startswith(" ") or display_text.endswith(" "):
            t_el.set(qn("xml:space"), "preserve")
        t_el.text = display_text
        r_el.append(t_el)
        h_el.append(r_el)
        para._p.append(h_el)

    @classmethod
    def _emit_inline_tokens(
        cls,
        para,
        text: str,
        allow_bold: bool = False,
        template_rPr=None,
        bold: bool | None = None,
        italic: bool = False,
    ) -> None:
        pos = 0
        for m in _INLINE_TOKEN_RE.finditer(text):
            if m.start() > pos:
                plain = re.sub(r";{2,}", ";", text[pos : m.start()])
                if plain:
                    r = para.add_run(plain)
                    cls._apply_run_style(r, template_rPr, bold, italic, allow_bold)

            tok = m.group(0)
            if m.group(1):  # \$
                r = para.add_run("$")
                cls._apply_run_style(r, template_rPr, bold, italic, allow_bold)
            elif m.group(2):  # $$...$$
                para._p.append(latex_to_omml_element(tok[2:-2]))
            elif m.group(3):  # $...$
                inner = tok[1:-1]
                if _looks_like_math(inner):
                    para._p.append(latex_to_omml_element(inner))
                else:
                    r = para.add_run(tok)
                    cls._apply_run_style(r, template_rPr, bold, italic, allow_bold)
            elif m.group(4):  # `code`
                r = para.add_run(tok[1:-1])
                cls._apply_run_style(r, template_rPr, bold, italic, allow_bold)
            elif m.group(5):  # [label](url)
                lm = re.match(r"^\[([^\]]+)\]\((https?://[^\s)]+)\)$", tok)
                if lm:
                    cls._add_hyperlink_run(
                        para, lm.group(2), lm.group(1), template_rPr, bold, italic, allow_bold
                    )
            elif m.group(6):  # bare URL
                url, trail = _split_url_trailing(tok)
                if url:
                    cls._add_hyperlink_run(para, url, url, template_rPr, bold, italic, allow_bold)
                if trail:
                    trail = re.sub(r";{2,}", ";", trail)
                    r = para.add_run(trail)
                    cls._apply_run_style(r, template_rPr, bold, italic, allow_bold)
            elif m.group(7):  # \n
                para.add_run().add_break()
            elif m.group(8):  # ***...***
                cls._emit_inline_tokens(
                    para, tok[3:-3], allow_bold=allow_bold, template_rPr=template_rPr, bold=True, italic=True
                )
            elif m.group(9):  # **...**
                cls._emit_inline_tokens(
                    para, tok[2:-2], allow_bold=allow_bold, template_rPr=template_rPr, bold=True, italic=italic
                )
            elif m.group(10):  # *...*
                cls._emit_inline_tokens(
                    para, tok[1:-1], allow_bold=allow_bold, template_rPr=template_rPr, bold=bold, italic=True
                )
            pos = m.end()

        if pos < len(text):
            tail = re.sub(r";{2,}", ";", text[pos:])
            if tail:
                r = para.add_run(tail)
                cls._apply_run_style(r, template_rPr, bold, italic, allow_bold)

    @classmethod
    def add_inline_formatted_runs(
        cls,
        para,
        text: str,
        allow_bold: bool = False,
        template_rPr=None,
    ) -> None:
        """Render nested *italic*, **bold**, `code`, <br/>, URLs, and $math$ as native OMML."""
        normalized = _BR_RE.sub("\n", str(text))
        cls._emit_inline_tokens(para, normalized, allow_bold=allow_bold, template_rPr=template_rPr)

    def _create_restarted_num_id(self, style_name: str | None) -> str | None:
        """Clone the style's numbering definition with <w:startOverride w:val='1'/> for fresh lists."""
        if not self.doc or not style_name:
            return None
        try:
            style = self.doc.styles[style_name]
        except KeyError:
            return None
        num_pr = style._element.find(".//" + qn("w:numPr"))
        if num_pr is None:
            return None
        num_id_el = num_pr.find(qn("w:numId"))
        base_num_id = num_id_el.get(qn("w:val")) if num_id_el is not None else None
        if not base_num_id:
            return None
        try:
            numbering_el = self.doc.part.numbering_part.numbering_definitions._numbering
        except Exception:
            return None

        abs_id = None
        max_id = 0
        last_num = None
        for num_el in numbering_el.findall(qn("w:num")):
            last_num = num_el
            nid = num_el.get(qn("w:numId"))
            if nid and nid.isdigit():
                max_id = max(max_id, int(nid))
            if nid == base_num_id:
                abs_el = num_el.find(qn("w:abstractNumId"))
                if abs_el is not None:
                    abs_id = abs_el.get(qn("w:val"))
        if abs_id is None:
            return None

        new_id = str(max_id + 1)
        new_num = OxmlElement("w:num")
        new_num.set(qn("w:numId"), new_id)
        abs_ref = OxmlElement("w:abstractNumId")
        abs_ref.set(qn("w:val"), abs_id)
        new_num.append(abs_ref)
        lvl_ov = OxmlElement("w:lvlOverride")
        lvl_ov.set(qn("w:ilvl"), "0")
        start_ov = OxmlElement("w:startOverride")
        start_ov.set(qn("w:val"), "1")
        lvl_ov.append(start_ov)
        new_num.append(lvl_ov)
        if last_num is not None:
            last_num.addnext(new_num)
        else:
            numbering_el.append(new_num)
        return new_id

    @staticmethod
    def _apply_num_id(para, num_id: str) -> None:
        pPr = para._p.get_or_add_pPr()
        old = pPr.find(qn("w:numPr"))
        if old is not None:
            pPr.remove(old)
        num_pr = OxmlElement("w:numPr")
        ilvl = OxmlElement("w:ilvl")
        ilvl.set(qn("w:val"), "0")
        nid = OxmlElement("w:numId")
        nid.set(qn("w:val"), num_id)
        num_pr.append(ilvl)
        num_pr.append(nid)
        pPr.append(num_pr)

    @staticmethod
    def _append_field(para, instr: str, cached_text: str = "") -> None:
        r_beg = OxmlElement("w:r")
        fc_beg = OxmlElement("w:fldChar")
        fc_beg.set(qn("w:fldCharType"), "begin")
        r_beg.append(fc_beg)
        para._p.append(r_beg)

        r_ins = OxmlElement("w:r")
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = f" {instr.strip()} "
        r_ins.append(it)
        para._p.append(r_ins)

        r_sep = OxmlElement("w:r")
        fc_sep = OxmlElement("w:fldChar")
        fc_sep.set(qn("w:fldCharType"), "separate")
        r_sep.append(fc_sep)
        para._p.append(r_sep)

        if cached_text:
            r_val = OxmlElement("w:r")
            t = OxmlElement("w:t")
            t.text = cached_text
            r_val.append(t)
            para._p.append(r_val)

        r_end = OxmlElement("w:r")
        fc_end = OxmlElement("w:fldChar")
        fc_end.set(qn("w:fldCharType"), "end")
        r_end.append(fc_end)
        para._p.append(r_end)

    def _append_caption_paragraph(self, cap_text: str, kind: str, caption_styles: list[str]) -> None:
        assert self.doc is not None
        cap_style = self.resolve_style(caption_styles)
        p = self.doc.add_paragraph(style=cap_style) if cap_style else self.doc.add_paragraph()
        if not cap_style:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

        if not self._in_appendix and self._current_chapter_num > 0 and cap_style is not None:
            if kind == "Tabel":
                self._chapter_table_seq += 1
                seq_num = self._chapter_table_seq
            else:
                self._chapter_figure_seq += 1
                seq_num = self._chapter_figure_seq

            title_part = _CAPTION_PREFIX_RE.sub("", cap_text.strip(), count=1).strip() or cap_text.strip()
            p.add_run(f"{kind} ")
            self._append_field(p, "STYLEREF 1 \\s", str(self._current_chapter_num))
            p.add_run(".")
            self._append_field(p, f"SEQ {kind} \\* ARABIC \\s 1", str(seq_num))
            p.add_run(" ")
            self.add_inline_formatted_runs(p, title_part, allow_bold=True)
        else:
            self.add_inline_formatted_runs(p, cap_text, allow_bold=True)

    def render_blocks(
        self,
        blocks: list | str,
        body_styles: list[str],
        list_num_styles: list[str],
        list_bul_styles: list[str],
        caption_styles: list[str],
    ) -> None:
        """Render structured blocks following FILKOM template styles without stray paragraph bold."""
        assert self.doc is not None
        if isinstance(blocks, str):
            blocks = [seg for seg in blocks.split("\n\n") if seg.strip()] if blocks.strip() else []

        for item in blocks or []:
            if isinstance(item, str):
                style_name = self.resolve_style(body_styles)
                p = self.doc.add_paragraph(style=style_name) if style_name else self.doc.add_paragraph()
                self.add_inline_formatted_runs(p, item, allow_bold=False)
                continue

            if not isinstance(item, dict):
                continue

            btype = item.get("type", "paragraph")
            if btype == "paragraph":
                style_name = self.resolve_style(body_styles)
                p = self.doc.add_paragraph(style=style_name) if style_name else self.doc.add_paragraph()
                self.add_inline_formatted_runs(p, item.get("text", ""), allow_bold=False)
            elif btype in ("numbered_list", "alphabet_list", "bullet_list"):
                if btype == "alphabet_list":
                    candidates, fallback = ["List Alphabet", "List Number 2", "List Number"], "List Number"
                elif btype == "numbered_list":
                    candidates, fallback = list_num_styles, "List Number"
                else:
                    candidates, fallback = list_bul_styles, "List Bullet"
                style_name = self.resolve_style(candidates) or fallback
                restarted_num_id = (
                    self._create_restarted_num_id(style_name)
                    if btype in ("numbered_list", "alphabet_list")
                    else None
                )
                for entry in item.get("items", []):
                    try:
                        p = self.doc.add_paragraph(style=style_name)
                    except KeyError:
                        p = self.doc.add_paragraph()
                    if restarted_num_id:
                        self._apply_num_id(p, restarted_num_id)
                    self.add_inline_formatted_runs(p, str(entry), allow_bold=False)
            elif btype == "equation":
                eq_text = str(item.get("text", "")).strip()
                eq_num = str(item.get("number", "")).strip()
                eq_style = self.resolve_style(["Body Text", "Normal"])
                p = self.doc.add_paragraph(style=eq_style) if eq_style else self.doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(1.0)
                if eq_num:
                    sec = self.doc.sections[-1]
                    printable_w = sec.page_width - sec.left_margin - sec.right_margin
                    p.paragraph_format.tab_stops.add_tab_stop(printable_w, WD_TAB_ALIGNMENT.RIGHT)
                latex_body = eq_text
                if latex_body.startswith("$$") and latex_body.endswith("$$") and len(latex_body) > 4:
                    latex_body = latex_body[2:-2].strip()
                elif latex_body.startswith("$") and latex_body.endswith("$") and len(latex_body) > 2:
                    latex_body = latex_body[1:-1].strip()
                if latex_body:
                    p._p.append(latex_to_omml_element(latex_body))
                if eq_num:
                    p.add_run(f"\t({eq_num})")
            elif btype == "table":
                self._render_table_block(item, caption_styles)
            elif btype == "figure":
                self._render_figure_block(item, caption_styles)
            elif btype == "diagram":
                png_path = self.diagram_renderer.render(
                    item,
                    self._diagram_dir or tempfile.gettempdir(),
                    name_hint=item.get("kind", "diagram"),
                )
                if png_path:
                    self._render_figure_block(
                        {
                            "path": png_path,
                            "caption": item.get("caption", ""),
                            "source": item.get("source", ""),
                            "width_cm": item.get("width_cm", 12.5),
                        },
                        caption_styles,
                    )
            elif btype == "chart":
                png_path = self.chart_renderer.render(
                    item,
                    self._diagram_dir or tempfile.gettempdir(),
                    name_hint=item.get("kind", "chart"),
                )
                if png_path:
                    self._render_figure_block(
                        {
                            "path": png_path,
                            "caption": item.get("caption", ""),
                            "source": item.get("source", ""),
                            "width_cm": item.get("width_cm", 12.5),
                        },
                        caption_styles,
                    )

    @staticmethod
    def _set_row_xml_flag(row: object, tag: str) -> None:
        """Attach a boolean OOXML row property (e.g. w:tblHeader, w:cantSplit) to a table row."""
        tr_pr = row._tr.get_or_add_trPr()
        if tr_pr.find(qn(tag)) is None:
            tr_pr.append(OxmlElement(tag))

    def _render_table_block(self, item: dict, caption_styles: list[str]) -> None:
        assert self.doc is not None
        cap = item.get("caption", "")
        if cap:
            self._append_caption_paragraph(cap, "Tabel", caption_styles)

        headers = item.get("headers", [])
        rows = item.get("rows", [])
        cols = max(len(headers), max((len(r) for r in rows), default=0))
        if cols > 0:
            tbl = self.doc.add_table(rows=(1 if headers else 0) + len(rows), cols=cols)
            tbl.style = "Table Grid"
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = False
            col_widths_cm = item.get("col_widths_cm") or []
            hdr_style = self.resolve_style(["Table Column Title"])
            cell_style = self.resolve_style(["Table Content"])
            row_offset = 0
            if headers:
                self._set_row_xml_flag(tbl.rows[0], "w:tblHeader")
                self._set_row_xml_flag(tbl.rows[0], "w:cantSplit")
                for ci, h in enumerate(headers):
                    cell = tbl.rows[0].cells[ci]
                    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
                    if ci < len(col_widths_cm):
                        cell.width = Cm(float(col_widths_cm[ci]))
                    cp = cell.paragraphs[0]
                    if hdr_style:
                        cp.style = hdr_style
                    self.add_inline_formatted_runs(cp, str(h), allow_bold=(hdr_style is None))
                row_offset = 1
            for ri, rdata in enumerate(rows):
                trow = tbl.rows[row_offset + ri]
                self._set_row_xml_flag(trow, "w:cantSplit")
                for ci in range(min(cols, len(rdata))):
                    cell = trow.cells[ci]
                    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
                    if ci < len(col_widths_cm):
                        cell.width = Cm(float(col_widths_cm[ci]))
                    cp = cell.paragraphs[0]
                    if cell_style:
                        cp.style = cell_style
                    self.add_inline_formatted_runs(cp, str(rdata[ci]), allow_bold=False)

        if item.get("source"):
            sub_style = self.resolve_style(["Sub Caption", "Normal"])
            psrc = self.doc.add_paragraph(style=sub_style) if sub_style else self.doc.add_paragraph()
            psrc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self.add_inline_formatted_runs(psrc, f"Sumber: {item['source']}", allow_bold=False)

    def _render_figure_block(self, item: dict, caption_styles: list[str]) -> None:
        assert self.doc is not None
        img_path = item.get("path", "")
        if img_path and os.path.exists(img_path):
            pimg = self.doc.add_paragraph()
            pimg.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pimg.add_run().add_picture(img_path, width=Cm(float(item.get("width_cm", 12.0))))

        cap = item.get("caption", "")
        if cap:
            self._append_caption_paragraph(cap, "Gambar", caption_styles)

        if item.get("source"):
            sub_style = self.resolve_style(["Sub Caption", "Normal"])
            psrc = self.doc.add_paragraph(style=sub_style) if sub_style else self.doc.add_paragraph()
            psrc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self.add_inline_formatted_runs(psrc, f"Sumber: {item['source']}", allow_bold=False)


class AcademicTemplateBuilder(BaseDocxBuilder, ABC):
    """Shared base class for Proposal & Skripsi FILKOM UB v3.0 templates synced with RDMC."""

    is_proposal: bool = True
    start_heading_text: str = "PENDAHULUAN"

    def update_cover(self, data: dict) -> None:
        assert self.doc is not None
        meta = data.get("meta", {})
        title = meta.get("judul", "JUDUL PROPOSAL SKRIPSI" if self.is_proposal else "JUDUL SKRIPSI")
        researchers = self._resolve_researchers(meta)
        prodi = meta.get("prodi", "Program Studi Sistem Informasi")
        jurusan = meta.get("jurusan", "Jurusan Sistem Informasi")
        tahun = str(meta.get("tahun", "2026"))
        gelar = meta.get("gelar", "Sarjana Komputer")

        nama_para = None
        nim_para = None
        blank_author_paras = []

        for p in self.doc.paragraphs[:26]:
            st = p.style.name if p.style else ""
            t = p.text.strip()
            if st == "Title":
                self.set_para_text_preserve_style(p, title.upper())
            elif st == "Academic Requirement" and not self.is_proposal:
                self.set_para_text_preserve_style(p, f"Untuk memenuhi sebagian persyaratan memperoleh gelar {gelar}")
            elif st == "Author":
                if t == "Nama Mahasiswa":
                    nama_para = p
                    self.set_para_text_preserve_style(p, researchers[0]["nama"])
                elif t.startswith("NIM:"):
                    nim_para = p
                    self.set_para_text_preserve_style(p, f"NIM: {researchers[0]['nim']}")
                elif t == "" and nim_para is not None:
                    blank_author_paras.append(p)
            elif st == "Institution":
                if t == "NAMA PROGRAM STUDI":
                    self.set_para_text_preserve_style(p, prodi.upper())
                elif t == "NAMA JURUSAN":
                    self.set_para_text_preserve_style(p, jurusan.upper())
                elif t == "TAHUN":
                    self.set_para_text_preserve_style(p, tahun)

        if len(researchers) > 1 and nim_para is not None:
            author_style = nim_para.style.name if nim_para.style else "Author"
            nama_rPr = copy.deepcopy(nama_para.runs[0]._r.rPr) if nama_para and nama_para.runs and nama_para.runs[0]._r.rPr is not None else None
            nim_rPr = copy.deepcopy(nim_para.runs[0]._r.rPr) if nim_para.runs and nim_para.runs[0]._r.rPr is not None else None
            anchor = nim_para
            for person in researchers[1:]:
                p_name = self.insert_paragraph_after(anchor, style_name=author_style)
                r_name = p_name.add_run(person["nama"])
                if nama_rPr is not None:
                    r_name._r.insert(0, copy.deepcopy(nama_rPr))
                p_nim = self.insert_paragraph_after(p_name, style_name=author_style)
                r_nim = p_nim.add_run(f"NIM: {person['nim']}")
                if nim_rPr is not None:
                    r_nim._r.insert(0, copy.deepcopy(nim_rPr))
                anchor = p_nim

            # Trim matching blank Author spacers so the cover stays cleanly on Page 1
            trim_count = min(len(blank_author_paras), 2 * (len(researchers) - 1))
            for bp in blank_author_paras[:trim_count]:
                parent = bp._p.getparent()
                if parent is not None:
                    parent.remove(bp._p)

    def clear_cached_toc_entries(self) -> None:
        """Clear cached template TOC/TOF/TOL entries, repair fldChar bounds, and localize TOC separators."""
        assert self.doc is not None
        body = self.doc.element.body
        toc_styles = {"TOC1", "TOC2", "TOC3", "TableofFigures"}
        list_sep = _get_list_separator()
        to_remove = []

        def _localize_t_arg(m: re.Match[str]) -> str:
            inner = m.group(1).replace(",", list_sep).replace(";", list_sep)
            return f'\\t "{inner}"'

        for el in list(body):
            if not el.tag.endswith("}p"):
                continue
            pstyle = el.find(".//" + qn("w:pStyle"))
            st = pstyle.attrib.get(qn("w:val"), "") if pstyle is not None else ""
            txt = "".join(el.itertext()).strip()
            if st == "Heading1" and self.start_heading_text.upper() in txt.upper():
                break

            instr_txt = "".join(e.text or "" for e in el.findall(".//" + qn("w:instrText")))
            if st in toc_styles and "TOC " in instr_txt:
                localized_instr = re.sub(r'\\t\s+"([^"]+)"', _localize_t_arg, instr_txt).strip()
                for child in list(el):
                    if not child.tag.endswith("}pPr"):
                        el.remove(child)

                r_beg = OxmlElement("w:r")
                fc_beg = OxmlElement("w:fldChar")
                fc_beg.set(qn("w:fldCharType"), "begin")
                fc_beg.set(qn("w:dirty"), "true")
                r_beg.append(fc_beg)
                el.append(r_beg)

                r_ins = OxmlElement("w:r")
                it = OxmlElement("w:instrText")
                it.set(qn("xml:space"), "preserve")
                it.text = f" {localized_instr} "
                r_ins.append(it)
                el.append(r_ins)

                r_sep = OxmlElement("w:r")
                fc_sep = OxmlElement("w:fldChar")
                fc_sep.set(qn("w:fldCharType"), "separate")
                r_sep.append(fc_sep)
                el.append(r_sep)

                r_msg = OxmlElement("w:r")
                rpr_el = OxmlElement("w:rPr")
                rpr_el.append(OxmlElement("w:i"))
                r_msg.append(rpr_el)
                t_el = OxmlElement("w:t")
                t_el.text = "[Daftar otomatis: buka di Microsoft Word lalu tekan Ctrl+A dan F9 untuk memperbarui]"
                r_msg.append(t_el)
                el.append(r_msg)

                r_end = OxmlElement("w:r")
                fc_end = OxmlElement("w:fldChar")
                fc_end.set(qn("w:fldCharType"), "end")
                r_end.append(fc_end)
                el.append(r_end)
            elif st in toc_styles:
                to_remove.append(el)
            else:
                if not instr_txt:
                    for r_el in list(el.findall(qn("w:r"))):
                        fcs = r_el.findall(qn("w:fldChar"))
                        if not fcs:
                            continue
                        for fc in fcs:
                            r_el.remove(fc)
                        if not any(not ch.tag.endswith("}rPr") for ch in r_el):
                            el.remove(r_el)

        for el in to_remove:
            body.remove(el)

    def clear_sample_body(self) -> None:
        """Remove all sample template elements from start_heading_text up to final body sectPr."""
        assert self.doc is not None
        body = self.doc.element.body
        children = list(body)
        start_idx = None
        for idx, el in enumerate(children):
            if el.tag.endswith("}p"):
                pstyle = el.find(".//" + qn("w:pStyle"))
                st = pstyle.attrib.get(qn("w:val"), "") if pstyle is not None else ""
                txt = "".join(el.itertext()).strip()
                if st == "Heading1" and self.start_heading_text.upper() in txt.upper():
                    start_idx = idx
                    break
        if start_idx is None:
            raise ValueError(f"Could not find Heading1 containing '{self.start_heading_text}' in template.")

        end_idx = len(children)
        for idx in range(len(children) - 1, -1, -1):
            if children[idx].tag.endswith("}sectPr"):
                end_idx = idx
                break

        for el in children[start_idx:end_idx]:
            body.remove(el)

    def build_default_chapters_from_rdmc(self, data: dict) -> list[dict]:
        """Assemble Bab 1-3 (strict RDMC order) + Bab 4-6 (skripsi) when explicit chapters are omitted."""
        rdmc = data.get("rdmc", {})
        bab1_sections = [
            {
                "title": "Latar Belakang",
                "content": rdmc.get("klb_latar_belakang", [rdmc.get("lb01", ""), rdmc.get("lb02", ""), rdmc.get("lb03", "")]),
            },
            {"title": "Rumusan Masalah", "content": rdmc.get("lb04", [])},
            {"title": "Tujuan", "content": rdmc.get("lb05", [])},
            {"title": "Manfaat", "content": rdmc.get("lb06", [])},
            {"title": "Sistematika Pembahasan", "content": data.get("sistematika_pembahasan", [])},
        ]
        bab2_sections = data.get("bab2_sections") or [
            {"title": "Pengantar Tinjauan Pustaka", "content": rdmc.get("lr01", [])},
            {"title": "Sejarah dan Penelitian Terdahulu", "content": rdmc.get("lr02", [])},
            {"title": "Dasar Teori Variabel dan Hubungan Antarvariabel", "content": rdmc.get("lr03", [])},
            {"title": "Urgensi Penelitian", "content": rdmc.get("lr04", [])},
            {"title": "Research Gap", "content": rdmc.get("lr05", [])},
            {"title": "Sintesis Tinjauan Pustaka", "content": rdmc.get("lr06", [])},
        ]
        bab3_sections = data.get("bab3_sections") or [
            {"title": "Tipe dan Rancangan Penelitian", "content": data.get("rancangan_penelitian", [])},
            {"title": "Variabel Penelitian", "content": rdmc.get("m01", [])},
            {"title": "Model dan Hipotesis Penelitian", "content": rdmc.get("m02", [])},
            {"title": "Instrumen Penelitian", "content": rdmc.get("m03", [])},
            {"title": "Populasi, Sampel, dan Pengumpulan Data", "content": rdmc.get("m04", [])},
            {"title": "Pengolahan dan Analisis Data", "content": rdmc.get("m05", [])},
        ]

        chapters = [
            {"title": "PENDAHULUAN", "sections": bab1_sections},
            {"title": "LANDASAN KEPUSTAKAAN", "sections": bab2_sections},
            {"title": "METODOLOGI" if self.is_proposal else "METODOLOGI PENELITIAN", "sections": bab3_sections},
        ]
        if not self.is_proposal:
            chapters.extend([
                {"title": "HASIL", "sections": data.get("bab4_sections", [])},
                {"title": "PEMBAHASAN", "sections": data.get("bab5_sections", [])},
                {"title": "PENUTUP", "sections": [
                    {"title": "Kesimpulan", "content": data.get("kesimpulan", [])},
                    {"title": "Saran", "content": data.get("saran", [])},
                ]},
            ])
        return chapters

    def enable_update_fields(self) -> None:
        assert self.doc is not None
        settings = self.doc.settings.element
        if settings.find(qn("w:updateFields")) is None:
            el = OxmlElement("w:updateFields")
            el.set(qn("w:val"), "true")
            settings.append(el)

    @staticmethod
    def _clean_heading_title(title: str) -> str:
        """Remove accidental manual prefixes like 'BAB 1 ', 'LAMPIRAN A ', or '1.1 '."""
        cleaned = re.sub(
            r"^\s*(?:BAB\s+\d+|LAMPIRAN\s+[A-Z0-9]+|\d+(?:\.\d+)+|[A-Z]\.\d+)\s*[:.\-]?\s*",
            "",
            str(title),
            flags=re.IGNORECASE,
        )
        return cleaned.strip()

    def populate_academic_body(self, data: dict) -> None:
        assert self.doc is not None
        self.clear_cached_toc_entries()
        self.clear_sample_body()

        body_styles = ["Body Text First Indent", "Normal"]
        num_styles = ["List Number", "List Number 2"]
        bul_styles = ["List Bullet", "List Bullet 2"]
        cap_styles = ["Caption"]

        chapters = data.get("chapters") or self.build_default_chapters_from_rdmc(data)
        self._in_appendix = False
        self._current_chapter_num = 0
        for chap in chapters:
            self._current_chapter_num += 1
            self._chapter_table_seq = 0
            self._chapter_figure_seq = 0
            chap_title = self._clean_heading_title(chap.get("title", "BAB")).upper()
            self.insert_paragraph(chap_title, ["Heading 1"])
            if chap.get("intro"):
                self.render_blocks(chap["intro"], body_styles, num_styles, bul_styles, cap_styles)
            for sec in chap.get("sections", []):
                self.insert_paragraph(self._clean_heading_title(sec.get("title", "")), ["Heading 2"])
                if sec.get("content"):
                    self.render_blocks(sec["content"], body_styles, num_styles, bul_styles, cap_styles)
                for sub in sec.get("subsections", []):
                    self.insert_paragraph(self._clean_heading_title(sub.get("title", "")), ["Heading 3"])
                    if sub.get("content"):
                        self.render_blocks(sub["content"], body_styles, num_styles, bul_styles, cap_styles)
                    for sub4 in sub.get("subsubsections", []):
                        self.insert_paragraph(
                            self._clean_heading_title(sub4.get("title", "")),
                            ["Heading 4", "Heading 4 Unnumbered"],
                        )
                        if sub4.get("content"):
                            self.render_blocks(sub4["content"], body_styles, num_styles, bul_styles, cap_styles)

        # Daftar Referensi (Harvard-Anglia, sorted alphabetically, book/journal titles in *italic*, no bold)
        self.insert_paragraph("DAFTAR REFERENSI", ["Reference Heading", "Heading 1"])
        ref_style = self.resolve_style(["References", "Normal"])
        for ref in sorted(data.get("referensi", []), key=lambda x: x.lower()):
            p = self.doc.add_paragraph(style=ref_style) if ref_style else self.doc.add_paragraph()
            self.add_inline_formatted_runs(p, ref, allow_bold=False)

        self._in_appendix = True
        for app in data.get("lampiran", []):
            app_title = self._clean_heading_title(app.get("title", "LAMPIRAN")).upper() or "LAMPIRAN"
            self.insert_paragraph(app_title, ["Appendix Heading 1", "Heading 1"])
            if app.get("content"):
                self.render_blocks(app["content"], body_styles, num_styles, bul_styles, cap_styles)
            for sec in app.get("sections", []):
                self.insert_paragraph(
                    self._clean_heading_title(sec.get("title", "")),
                    ["Appendix Heading 2", "Heading 2"],
                )
                if sec.get("content"):
                    self.render_blocks(sec["content"], body_styles, num_styles, bul_styles, cap_styles)
                for sub in sec.get("subsections", []):
                    self.insert_paragraph(
                        self._clean_heading_title(sub.get("title", "")),
                        ["Appendix Heading 3", "Heading 3"],
                    )
                    if sub.get("content"):
                        self.render_blocks(sub["content"], body_styles, num_styles, bul_styles, cap_styles)

        self.enable_update_fields()
