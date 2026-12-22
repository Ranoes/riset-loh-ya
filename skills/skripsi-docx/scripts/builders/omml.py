"""LaTeX to Word native OMML (<m:oMath>) converter with XSLT + pure-Python fallback."""

from __future__ import annotations

import functools
import os
import re
from lxml import etree

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
MML_NS = "http://www.w3.org/1998/Math/MathML"
NSMAP = {"m": M_NS, "w": W_NS}

_OFFICE_XSL_CANDIDATES = (
    r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL",
    r"C:\Program Files (x86)\Microsoft Office\root\Office16\MML2OMML.XSL",
    r"C:\Program Files\Microsoft Office\root\Office15\MML2OMML.XSL",
    r"C:\Program Files (x86)\Microsoft Office\root\Office15\MML2OMML.XSL",
    r"C:\Program Files\Microsoft Office\Office16\MML2OMML.XSL",
    r"C:\Program Files\Microsoft Office\Office15\MML2OMML.XSL",
)

_LATEX_SYMBOLS = {
    r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ",
    r"\epsilon": "ϵ", r"\varepsilon": "ε", r"\zeta": "ζ", r"\eta": "η",
    r"\theta": "θ", r"\iota": "ι", r"\kappa": "κ", r"\lambda": "λ",
    r"\mu": "μ", r"\nu": "ν", r"\xi": "ξ", r"\pi": "π", r"\rho": "ρ",
    r"\sigma": "σ", r"\tau": "τ", r"\phi": "ϕ", r"\varphi": "φ",
    r"\chi": "χ", r"\psi": "ψ", r"\omega": "ω",
    r"\Gamma": "Γ", r"\Delta": "Δ", r"\Theta": "Θ", r"\Lambda": "Λ",
    r"\Sigma": "Σ", r"\Phi": "Φ", r"\Psi": "Ψ", r"\Omega": "Ω",
    r"\leq": "≤", r"\le": "≤", r"\geq": "≥", r"\ge": "≥",
    r"\neq": "≠", r"\ne": "≠", r"\approx": "≈", r"\equiv": "≡",
    r"\pm": "±", r"\mp": "∓", r"\times": "×", r"\div": "÷",
    r"\cdot": "·", r"\infty": "∞", r"\in": "∈", r"\notin": "∉",
    r"\subset": "⊂", r"\subseteq": "⊆", r"\cup": "∪", r"\cap": "∩",
    r"\forall": "∀", r"\exists": "∃", r"\rightarrow": "→", r"\to": "→",
    r"\leftarrow": "←", r"\Rightarrow": "⇒", r"\Leftrightarrow": "⇔",
    r"\sum": "∑", r"\prod": "∏", r"\int": "∫", r"\partial": "∂",
    r"\nabla": "∇", r"\ldots": "…", r"\cdots": "⋯",
}


def _m(tag: str, **attrib: str) -> etree._Element:
    return etree.Element(f"{{{M_NS}}}{tag}", nsmap=NSMAP, **attrib)


def _m_run(text: str, normal_text: bool = False) -> etree._Element:
    r = _m("r")
    if normal_text:
        rpr = _m("rPr")
        rpr.append(_m("sty", **{f"{{{M_NS}}}val": "p"}))
        r.append(rpr)
    t = _m("t")
    t.text = text
    r.append(t)
    return r


@functools.lru_cache(maxsize=1)
def _load_office_xslt() -> etree.XSLT | None:
    for p in _OFFICE_XSL_CANDIDATES:
        if os.path.exists(p):
            try:
                return etree.XSLT(etree.parse(p))
            except Exception:
                return None
    return None


def _local(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def _convert_mml_children(nodes: list[etree._Element]) -> list[etree._Element]:
    out: list[etree._Element] = []
    for ch in nodes:
        out.extend(_mml_node_to_omml(ch))
    return out


def _wrap_container(tag: str, nodes: list[etree._Element]) -> etree._Element:
    el = _m(tag)
    for n in nodes:
        el.append(n)
    if len(el) == 0:
        el.append(_m_run(""))
    return el


def _mml_node_to_omml(node: etree._Element) -> list[etree._Element]:
    tag = _local(node.tag)
    children = list(node)

    if tag in ("math", "mrow", "mstyle", "mpadded", "mphantom", "semantics"):
        return _convert_mml_children(children)

    if tag in ("mi", "mn", "mo", "ms"):
        txt = "".join(node.itertext())
        return [_m_run(txt)] if txt else []

    if tag == "mtext":
        txt = "".join(node.itertext())
        return [_m_run(txt, normal_text=True)] if txt else []

    if tag == "mspace":
        return [_m_run(" ")]

    if tag == "mfrac" and len(children) >= 2:
        f = _m("f")
        f.append(_wrap_container("num", _mml_node_to_omml(children[0])))
        f.append(_wrap_container("den", _mml_node_to_omml(children[1])))
        return [f]

    if tag == "msqrt":
        rad = _m("rad")
        rpr = _m("radPr")
        rpr.append(_m("degHide", **{f"{{{M_NS}}}val": "1"}))
        rad.append(rpr)
        rad.append(_m("deg"))
        rad.append(_wrap_container("e", _convert_mml_children(children)))
        return [rad]

    if tag == "mroot" and len(children) >= 2:
        rad = _m("rad")
        rad.append(_wrap_container("deg", _mml_node_to_omml(children[1])))
        rad.append(_wrap_container("e", _mml_node_to_omml(children[0])))
        return [rad]

    if tag == "msub" and len(children) >= 2:
        s = _m("sSub")
        s.append(_wrap_container("e", _mml_node_to_omml(children[0])))
        s.append(_wrap_container("sub", _mml_node_to_omml(children[1])))
        return [s]

    if tag == "msup" and len(children) >= 2:
        s = _m("sSup")
        s.append(_wrap_container("e", _mml_node_to_omml(children[0])))
        s.append(_wrap_container("sup", _mml_node_to_omml(children[1])))
        return [s]

    if tag == "msubsup" and len(children) >= 3:
        s = _m("sSubSup")
        s.append(_wrap_container("e", _mml_node_to_omml(children[0])))
        s.append(_wrap_container("sub", _mml_node_to_omml(children[1])))
        s.append(_wrap_container("sup", _mml_node_to_omml(children[2])))
        return [s]

    if tag in ("mover", "munder", "munderover") and len(children) >= 2:
        base_txt = "".join(children[0].itertext()).strip()
        if base_txt in ("∑", "∏", "∫", "⋃", "⋂"):
            nary = _m("nary")
            npr = _m("naryPr")
            npr.append(_m("chr", **{f"{{{M_NS}}}val": base_txt}))
            npr.append(_m("limLoc", **{f"{{{M_NS}}}val": "subSup"}))
            if tag == "mover":
                npr.append(_m("subHide", **{f"{{{M_NS}}}val": "1"}))
                sub_nodes, sup_nodes = [], _mml_node_to_omml(children[1])
            elif tag == "munder":
                npr.append(_m("supHide", **{f"{{{M_NS}}}val": "1"}))
                sub_nodes, sup_nodes = _mml_node_to_omml(children[1]), []
            else:
                sub_nodes = _mml_node_to_omml(children[1])
                sup_nodes = _mml_node_to_omml(children[2]) if len(children) >= 3 else []
            nary.append(npr)
            nary.append(_wrap_container("sub", sub_nodes))
            nary.append(_wrap_container("sup", sup_nodes))
            nary.append(_m("e"))
            return [nary]

        acc_txt = "".join(children[1].itertext()).strip() if tag == "mover" else ""
        if tag == "mover" and acc_txt in ("¯", "‾", "-", "^", "ˆ", "~", "˜", "→", "˙", "¨"):
            if acc_txt in ("¯", "‾", "-"):
                bar = _m("bar")
                bpr = _m("barPr")
                bpr.append(_m("pos", **{f"{{{M_NS}}}val": "top"}))
                bar.append(bpr)
                bar.append(_wrap_container("e", _mml_node_to_omml(children[0])))
                return [bar]
            acc = _m("acc")
            apr = _m("accPr")
            apr.append(_m("chr", **{f"{{{M_NS}}}val": acc_txt}))
            acc.append(apr)
            acc.append(_wrap_container("e", _mml_node_to_omml(children[0])))
            return [acc]

        if tag == "munder":
            lim = _m("limLow")
            lim.append(_wrap_container("e", _mml_node_to_omml(children[0])))
            lim.append(_wrap_container("lim", _mml_node_to_omml(children[1])))
            return [lim]

        lim = _m("limUpp")
        lim.append(_wrap_container("e", _mml_node_to_omml(children[0])))
        lim.append(_wrap_container("lim", _mml_node_to_omml(children[1])))
        return [lim]

    if tag == "mfenced":
        d = _m("d")
        dpr = _m("dPr")
        dpr.append(_m("begChr", **{f"{{{M_NS}}}val": node.attrib.get("open", "(")}))
        dpr.append(_m("endChr", **{f"{{{M_NS}}}val": node.attrib.get("close", ")")}))
        d.append(dpr)
        d.append(_wrap_container("e", _convert_mml_children(children)))
        return [d]

    if tag == "mtable":
        m_el = _m("m")
        for row in children:
            if _local(row.tag) == "mtr":
                mr = _m("mr")
                for cell in row:
                    if _local(cell.tag) == "mtd":
                        mr.append(_wrap_container("e", _convert_mml_children(list(cell))))
                m_el.append(mr)
        return [m_el]

    txt = "".join(node.itertext())
    return [_m_run(txt)] if txt else []


def _fallback_latex_to_omml(latex: str) -> etree._Element:
    """Minimal pure-Python LaTeX -> OMML fallback when latex2mathml is unavailable."""
    s = latex.strip()
    for cmd, sym in _LATEX_SYMBOLS.items():
        s = re.sub(re.escape(cmd) + r"(?![A-Za-z])", sym, s)
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\(?:mathrm|mathbf|mathit|operatorname)\{([^}]*)\}", r"\1", s)
    s = s.replace("{", "").replace("}", "").replace("\\", "")
    omath = _m("oMath")
    omath.append(_m_run(s))
    return omath


def latex_to_omml_element(latex: str) -> etree._Element:
    """Convert a LaTeX math string into an <m:oMath> XML element."""
    cleaned = latex.strip()
    try:
        import latex2mathml.converter

        mml_str = latex2mathml.converter.convert(cleaned)
        mml_root = etree.fromstring(mml_str.encode("utf-8"))

        xslt = _load_office_xslt()
        if xslt is not None:
            omml_doc = xslt(mml_root)
            omath = omml_doc.getroot()
            if omath is not None and _local(omath.tag) == "oMath":
                return omath

        omath = _m("oMath")
        for el in _mml_node_to_omml(mml_root):
            omath.append(el)
        if len(omath) == 0:
            omath.append(_m_run(cleaned))
        return omath
    except Exception:
        return _fallback_latex_to_omml(cleaned)
