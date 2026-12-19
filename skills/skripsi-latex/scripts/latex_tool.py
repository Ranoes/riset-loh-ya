#!/usr/bin/env python3
"""Full-control CLI helper for the FILKOM UB `skripsi-latex` thesis template.

Subcommands:
  status           Inspect metadata, proposal/skripsi mode, chapters, placeholders, PDF freshness
  doctor           Check LaTeX toolchain binaries and required skripsi-filkom.cls packages
  set-meta         Update template.tex metadata, proposal/skripsi mode, or TOC refname
  sync-frontmatter Update abstrak.tex, abstract.tex, or prakata.tex preserving class headers
  sync-chapter     Convert a Markdown chapter (naskah/bab-0X-*.md) to babs/X-*.tex
  sync-all         Sync profil-mahasiswa.md, bagian-awal.md, and naskah/bab-01..06 into skripsi-latex
  bib              List, add, remove, or sync-check referensi.bib entries
  audit            Run comprehensive citation, ref, image, word-count, class, & RDMC checks
  render-diagram   Render hypothesis/flowchart/mermaid/dot JSON spec into babs/images/<name>.png
  build            Compile template.tex via pdflatex -> bibtex -> pdflatex -> pdflatex
  clean            Remove auxiliary LaTeX build files safely
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

CHAPTER_MAP = {
    1: "babs/1-pendahuluan.tex",
    2: "babs/2-landasan-pustaka.tex",
    3: "babs/3-metodologi.tex",
    4: "babs/4-hasil.tex",
    5: "babs/5-pembahasan.tex",
    6: "babs/6-penutup.tex",
}

CHAPTER_MD_GLOBS = {
    1: ["bab-01*.md", "bab-1*.md", "1-*.md"],
    2: ["bab-02*.md", "bab-2*.md", "2-*.md"],
    3: ["bab-03*.md", "bab-3*.md", "3-*.md"],
    4: ["bab-04*.md", "bab-4*.md", "4-*.md"],
    5: ["bab-05*.md", "bab-5*.md", "5-*.md"],
    6: ["bab-06*.md", "bab-6*.md", "6-*.md"],
}

CHAPTER_DEFAULT_TITLES = {
    1: "Pendahuluan",
    2: "Landasan Kepustakaan",
    3: "Metodologi Penelitian",
    4: "Hasil",
    5: "Pembahasan",
    6: "Penutup",
}

META_FIELDS = [
    "title",
    "titleen",
    "nama",
    "nim",
    "prodi",
    "departemen",
    "fakultas",
    "universitas",
    "tahun",
    "tanggalujian",
    "pembimbingsatu",
    "nikpembimbingsatu",
    "pembimbingdua",
    "nikpembimbingdua",
    "kadep",
    "nipkadep",
]

STY_TO_PKG = {
    "beramono": "bera",
    "chngcntr": "chngcntr",
    "ragged2e": "ms",
    "indentfirst": "tools",
    "multicol": "tools",
    "longtable": "tools",
    "xspace": "tools",
    "fontenc": "latex-base",
    "ifthen": "latex-base",
    "graphicx": "graphics",
}

BOILERPLATE_PATTERNS = [
    (r"Sunama Mahasiswa", "Default placeholder student name"),
    (r"22211234918239823", "Default placeholder NIM"),
    (r"Djoko Bimbing Satu", "Default placeholder Pembimbing 1"),
    (r"Title and Description of The Document", "Default template title"),
    (r"Judul Skripsi dalam Bahasa Inggris", "Default template English title"),
    (r"Subbab (?:Dua|Tiga|Empat|Lima)\s+(?:Satu|Dua|Tiga)", "Template placeholder heading"),
    (r"\\lipsum", "Template Lorem Ipsum placeholder (\\lipsum)"),
    (r"Bagian ini diisi dengan abstrak dalam Bahasa Indonesia", "Default template Indonesian abstract"),
    (r"Abstract in English\.", "Default template English abstract"),
    (r"Bagian ini memuat pernyataan resmi untuk menyampaikan rasa terima kasih", "Default template Prakata"),
    (r"anggariawan:2014|Bloggs1950", "Sample BibTeX entry still present"),
]

AUX_EXTENSIONS = {
    ".aux",
    ".log",
    ".bbl",
    ".blg",
    ".toc",
    ".lof",
    ".lot",
    ".app",
    ".out",
    ".fls",
    ".fdb_latexmk",
    ".synctex.gz",
    ".nav",
    ".snm",
    ".vrb",
}


# ---------------------------------------------------------------------------
# Discovery & File Helpers
# ---------------------------------------------------------------------------


def find_latex_dir(explicit: str | None = None) -> Path:
    """Locate the skripsi-latex project directory containing skripsi-filkom.cls or template.tex."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser().resolve())
    cwd = Path.cwd().resolve()
    candidates.extend(
        [
            cwd,
            cwd / "skripsi-latex",
            cwd.parent / "skripsi-latex",
            cwd.parent,
        ]
    )
    # Also inspect sibling of riset-loh-ya relative to this script
    script_root = Path(__file__).resolve().parents[3]  # riset-loh-ya/
    candidates.append(script_root.parent / "skripsi-latex")

    seen: set[Path] = set()
    for c in candidates:
        if c in seen:
            continue
        seen.add(c)
        if (c / "skripsi-filkom.cls").exists() or (c / "template.tex").exists():
            return c

    raise FileNotFoundError(
        "Could not locate skripsi-latex directory (containing skripsi-filkom.cls or template.tex). "
        "Pass --latex-dir <path> explicitly."
    )


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def strip_latex_comments(text: str) -> str:
    """Remove unescaped % comments from LaTeX source."""
    out_lines = []
    for line in text.splitlines():
        cleaned = re.sub(r"(?<!\\)%.*$", "", line)
        out_lines.append(cleaned)
    return "\n".join(out_lines)


def extract_macro_value(tex: str, macro: str) -> str | None:
    """Extract the value inside \\macro{...} from uncommented LaTeX source."""
    uncommented = strip_latex_comments(tex)
    pattern = re.compile(rf"\\{re.escape(macro)}\s*\{{")
    m = pattern.search(uncommented)
    if not m:
        return None
    idx = m.end()
    depth = 1
    buf: list[str] = []
    while idx < len(uncommented) and depth > 0:
        ch = uncommented[idx]
        if ch == "{" and (idx == 0 or uncommented[idx - 1] != "\\"):
            depth += 1
            buf.append(ch)
        elif ch == "}" and (idx == 0 or uncommented[idx - 1] != "\\"):
            depth -= 1
            if depth > 0:
                buf.append(ch)
        else:
            buf.append(ch)
        idx += 1
    return "".join(buf).strip()


def replace_macro_value(tex: str, macro: str, value: str) -> tuple[str, bool]:
    """Replace \\macro{...} in template.tex (handles active or commented lines)."""
    lines = tex.splitlines(keepends=True)
    active_pat = re.compile(rf"^(\s*)\\{re.escape(macro)}\s*\{{.*\}}")
    commented_pat = re.compile(rf"^(\s*%\s*)\\{re.escape(macro)}\s*\{{.*\}}")

    # First pass: replace active (uncommented) declaration
    for i, line in enumerate(lines):
        if active_pat.match(line):
            eol = "\r\n" if line.endswith("\r\n") else ("\n" if line.endswith("\n") else "")
            indent = active_pat.match(line).group(1)
            lines[i] = f"{indent}\\{macro}{{{value}}}{eol}"
            return "".join(lines), True

    # Second pass: uncomment and replace commented declaration
    for i, line in enumerate(lines):
        if commented_pat.match(line):
            eol = "\r\n" if line.endswith("\r\n") else ("\n" if line.endswith("\n") else "")
            lines[i] = f"\\{macro}{{{value}}}{eol}"
            return "".join(lines), True

    # Fallback: insert right before \begin{document}
    for i, line in enumerate(lines):
        if r"\begin{document}" in line:
            lines.insert(i, f"\\{macro}{{{value}}}\n")
            return "".join(lines), True

    return tex, False


def latex_to_plain_words(tex: str) -> list[str]:
    """Roughly strip LaTeX commands to count prose words accurately."""
    s = strip_latex_comments(tex)
    s = re.sub(r"\\(?:begin|end)\{[^}]+\}", " ", s)
    s = re.sub(r"\\(?:addcontentsline|label|ref|pageref|includegraphics|vspace|hspace|setcounter|pagenumbering|setstretch)\*?\{[^}]*\}(?:\{[^}]*\})*", " ", s)
    s = re.sub(r"\\(?:textbf|textit|emph|underline|MakeUppercase|LARGE|Large|large|normalsize|footnotesize|bfseries|centering|justifying|indent|noindent|newpage)\b", " ", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", s)
    s = re.sub(r"[{}\\\[\]~]", " ", s)
    return [w for w in re.findall(r"[A-Za-z0-9À-ÖØ-öø-ÿ'-]+", s) if w]


def escape_latex_prose(text: str) -> str:
    """Escape LaTeX special characters in prose while preserving inline $...$ math and existing commands."""
    # Split on inline math $...$ so we don't escape inside equations
    parts = re.split(r"(\$[^$\n]+\$)", text)
    out = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            out.append(part)
            continue
        # Escape %, &, _, # when not already escaped
        s = re.sub(r"(?<!\\)%", r"\%", part)
        s = re.sub(r"(?<!\\)&", r"\&", s)
        s = re.sub(r"(?<!\\)#", r"\#", s)
        s = re.sub(r"(?<!\\)_", r"\_", s)
        out.append(s)
    return "".join(out)


# ---------------------------------------------------------------------------
# BibTeX Helpers
# ---------------------------------------------------------------------------


def parse_bibtex_entries(bib_path: Path) -> list[dict]:
    """Parse BibTeX entries from referensi.bib with key, type, author, year, title, raw block."""
    if not bib_path.exists():
        return []
    text = read_text(bib_path)
    entries: list[dict] = []
    header_re = re.compile(r"@([a-zA-Z]+)\s*\{\s*([^,\s]+)\s*,", re.MULTILINE)
    for m in header_re.finditer(text):
        etype = m.group(1).lower()
        if etype in ("comment", "preamble", "string"):
            continue
        key = m.group(2).strip()
        start = m.start()
        # Walk braces from opening '{'
        brace_start = text.find("{", m.start())
        idx = brace_start + 1
        depth = 1
        while idx < len(text) and depth > 0:
            if text[idx] == "{":
                depth += 1
            elif text[idx] == "}":
                depth -= 1
            idx += 1
        raw = text[start:idx]

        def field(name: str) -> str:
            fm = re.search(
                rf"\b{name}\s*=\s*(?:\{{([^{{}}]*(?:\{{[^{{}}]*\}}[^{{}}]*)*)\}}|\"([^\"]*)\"|(\d+))",
                raw,
                re.IGNORECASE | re.DOTALL,
            )
            if not fm:
                return ""
            val = next((g for g in fm.groups() if g is not None), "")
            return re.sub(r"\s+", " ", val).strip()

        entries.append(
            {
                "type": etype,
                "key": key,
                "author": field("author"),
                "year": field("year"),
                "title": field("title"),
                "start": start,
                "end": idx,
                "raw": raw,
            }
        )
    return entries


def build_author_year_index(entries: list[dict]) -> dict[tuple[str, str], str]:
    """Map (first_author_lastname_lower, year) -> bibtex_key for automatic citation matching."""
    index: dict[tuple[str, str], str] = {}
    for e in entries:
        author = e.get("author", "")
        year = e.get("year", "")
        if not author or not year:
            continue
        first_author = re.split(r"\s+and\s+", author, maxsplit=1, flags=re.IGNORECASE)[0]
        first_author = first_author.replace("{", "").replace("}", "").strip()
        if "," in first_author:
            last = first_author.split(",", 1)[0].strip()
        else:
            tokens = first_author.split()
            last = tokens[-1] if tokens else first_author
        if last:
            index[(last.lower(), year.strip())] = e["key"]
    return index


def scan_tex_citations(latex_dir: Path) -> dict[str, list[str]]:
    """Return {cite_key: [file:line, ...]} across all .tex files in latex_dir."""
    cited: dict[str, list[str]] = {}
    cite_re = re.compile(
        r"\\(?:cite|citep|citet|citealt|citealp|citeauthor|citeyear|bibentry)\*?(?:\[[^\]]*\]){0,2}\{([^}]+)\}"
    )
    for tex_path in sorted(latex_dir.rglob("*.tex")):
        rel = tex_path.relative_to(latex_dir).as_posix()
        for lineno, line in enumerate(read_text(tex_path).splitlines(), start=1):
            clean = re.sub(r"(?<!\\)%.*$", "", line)
            for m in cite_re.finditer(clean):
                for raw_key in m.group(1).split(","):
                    k = raw_key.strip()
                    if k:
                        cited.setdefault(k, []).append(f"{rel}:L{lineno}")
    return cited


# ---------------------------------------------------------------------------
# Subcommand: status
# ---------------------------------------------------------------------------


def cmd_status(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    template_path = latex_dir / "template.tex"
    tex = read_text(template_path) if template_path.exists() else ""

    meta = {f: extract_macro_value(tex, f) for f in META_FIELDS}
    active_includes = []
    commented_includes = []
    for line in tex.splitlines():
        m_act = re.match(r"^\s*\\include\{([^}]+)\}", line)
        m_com = re.match(r"^\s*%\s*\\include\{([^}]+)\}", line)
        if m_act:
            active_includes.append(m_act.group(1))
        elif m_com:
            commented_includes.append(m_com.group(1))

    has_bab4 = any("4-hasil" in inc for inc in active_includes)
    kadep_filled = bool(meta.get("kadep"))
    mode = "skripsi" if (has_bab4 or kadep_filled) else "proposal"

    bib_entries = parse_bibtex_entries(latex_dir / "referensi.bib")
    images_dir = latex_dir / "babs" / "images"
    images = (
        sorted(p.name for p in images_dir.iterdir() if p.is_file())
        if images_dir.exists()
        else []
    )

    placeholders: dict[str, list[str]] = {}
    for tex_file in sorted(list(latex_dir.glob("*.tex")) + list((latex_dir / "babs").glob("*.tex")) + [latex_dir / "referensi.bib"]):
        if not tex_file.exists():
            continue
        content = read_text(tex_file)
        hits = [desc for pat, desc in BOILERPLATE_PATTERNS if re.search(pat, content)]
        if hits:
            placeholders[tex_file.relative_to(latex_dir).as_posix()] = hits

    pdf_path = latex_dir / "template.pdf"
    pdf_info: dict = {"exists": pdf_path.exists()}
    if pdf_path.exists():
        pdf_mtime = pdf_path.stat().st_mtime
        newest_src = max(
            (p.stat().st_mtime for p in list(latex_dir.rglob("*.tex")) + [latex_dir / "referensi.bib", latex_dir / "skripsi-filkom.cls"] if p.exists()),
            default=0.0,
        )
        pdf_info["size_kb"] = round(pdf_path.stat().st_size / 1024, 1)
        pdf_info["modified"] = datetime.fromtimestamp(pdf_mtime).strftime("%Y-%m-%d %H:%M:%S")
        pdf_info["up_to_date"] = pdf_mtime >= newest_src

    toc_refname_issue = r"\addcontentsline{toc}{section}{Daftar Pustaka}" in tex

    report = {
        "latex_dir": str(latex_dir),
        "mode": mode,
        "meta": meta,
        "active_includes": active_includes,
        "commented_includes": commented_includes,
        "bib_entry_count": len(bib_entries),
        "bib_keys": [e["key"] for e in bib_entries],
        "images": images,
        "pdf": pdf_info,
        "toc_refname_mismatch": toc_refname_issue,
        "files_with_placeholders": placeholders,
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print(f"=== Skripsi LaTeX Status: {latex_dir} ===")
    print(f"Mode           : {mode.upper()} (Bab 4-6 included: {has_bab4}, Kadep set: {kadep_filled})")
    print(f"Title (ID)     : {meta.get('title') or '(empty)'}")
    print(f"Title (EN)     : {meta.get('titleen') or '(empty)'}")
    print(f"Mahasiswa      : {meta.get('nama') or '(empty)'} ({meta.get('nim') or 'no NIM'})")
    print(f"Prodi/Dept     : {meta.get('prodi') or '-'} / {meta.get('departemen') or '-'} ({meta.get('tahun') or '-'})")
    print(f"Pembimbing 1   : {meta.get('pembimbingsatu') or '-'} [{meta.get('nikpembimbingsatu') or '-'}]")
    print(f"Pembimbing 2   : {meta.get('pembimbingdua') or '(tunggal)'}")
    print(f"Kadep          : {meta.get('kadep') or '(empty - proposal mode)'}")
    print(f"Active includes: {', '.join(active_includes)}")
    if commented_includes:
        print(f"Disabled       : {', '.join(commented_includes)}")
    print(f"BibTeX entries : {len(bib_entries)} ({', '.join(report['bib_keys'][:8])}{'...' if len(bib_entries) > 8 else ''})")
    print(f"Images         : {len(images)} ({', '.join(images) if images else 'none'})")
    if pdf_info["exists"]:
        freshness = "UP-TO-DATE" if pdf_info["up_to_date"] else "STALE (rebuild needed)"
        print(f"PDF            : template.pdf ({pdf_info['size_kb']} KB, {pdf_info['modified']}, {freshness})")
    else:
        print("PDF            : not built yet")
    if toc_refname_issue:
        print("Notice         : template.tex TOC says 'Daftar Pustaka' while heading is 'Daftar Referensi' (fix via set-meta --fix-toc-refname)")
    if placeholders:
        print(f"\nTemplate placeholders remaining in {len(placeholders)} file(s):")
        for fname, hits in placeholders.items():
            print(f"  - {fname}: {'; '.join(hits)}")
    return 0


# ---------------------------------------------------------------------------
# Subcommand: doctor
# ---------------------------------------------------------------------------


def cmd_doctor(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    print(f"=== Skripsi LaTeX Environment Doctor ({latex_dir}) ===")

    tools = ["pdflatex", "xelatex", "lualatex", "bibtex", "biber", "latexmk", "kpsewhich", "miktex", "tlmgr", "mmdc", "dot"]
    print("\n[1] Executables:")
    has_miktex = False
    has_tlmgr = False
    for t in tools:
        path = shutil.which(t)
        if t == "miktex" and path:
            has_miktex = True
        if t == "tlmgr" and path:
            has_tlmgr = True
        status = f"OK      {path}" if path else "MISSING"
        print(f"  {t:<12} {status}")

    try:
        import PIL  # noqa: F401
        print("  Pillow       OK (Python fallback for diagrams)")
    except ImportError:
        print("  Pillow       MISSING (optional: pip install Pillow for diagram fallback)")

    # Parse required packages from skripsi-filkom.cls and template.tex
    pkgs: list[str] = []
    for fname in ("skripsi-filkom.cls", "template.tex"):
        p = latex_dir / fname
        if not p.exists():
            continue
        clean = strip_latex_comments(read_text(p))
        for m in re.finditer(r"\\(?:usepackage|RequirePackage)(?:\[[^\]]*\])?\{([^}]+)\}", clean):
            for item in m.group(1).split(","):
                name = item.strip()
                if name and name not in pkgs:
                    pkgs.append(name)

    print(f"\n[2] Required LaTeX Packages ({len(pkgs)} found in class/template):")
    kpse = shutil.which("kpsewhich")
    missing_sty: list[str] = []
    if not kpse:
        print("  WARN: kpsewhich not found; cannot inspect installed .sty packages.")
    else:
        for pkg in pkgs:
            res = subprocess.run([kpse, f"{pkg}.sty"], capture_output=True, text=True, check=False)
            if res.returncode == 0 and res.stdout.strip():
                print(f"  OK      {pkg}")
            else:
                print(f"  MISSING {pkg}.sty")
                missing_sty.append(pkg)

    if missing_sty:
        install_names = []
        for sty in missing_sty:
            pkg_name = STY_TO_PKG.get(sty, sty)
            if pkg_name not in install_names:
                install_names.append(pkg_name)
        print(f"\n[!] {len(missing_sty)} package(s) missing before pdflatex can compile.")
        if has_miktex:
            print(f"    MiKTeX install command:\n      miktex packages install {' '.join(install_names)}")
        if has_tlmgr:
            print(f"    TeX Live install command:\n      tlmgr install {' '.join(install_names)}")
        return 2

    print("\n[OK] All required LaTeX packages are installed!")
    return 0


# ---------------------------------------------------------------------------
# Subcommand: set-meta
# ---------------------------------------------------------------------------


def parse_profil_mahasiswa(path: Path) -> dict[str, str]:
    """Extract non-placeholder metadata fields from profil-mahasiswa.md."""
    text = read_text(path)
    mapping = {
        "Nama": "nama",
        "NIM": "nim",
        "Program Studi": "prodi",
        "Jurusan": "departemen",
        "Departemen": "departemen",
        "Fakultas": "fakultas",
        "Judul Skripsi": "title",
        "Calon / Pembimbing 1": "pembimbingsatu",
        "Pembimbing 1": "pembimbingsatu",
        "Calon / Pembimbing 2": "pembimbingdua",
        "Pembimbing 2": "pembimbingdua",
    }
    extracted: dict[str, str] = {}
    for line in text.splitlines():
        m = re.match(r"^\s*[-*]\s*\*\*([^*:]+?):\*\*\s*(.+?)\s*$", line)
        if not m:
            continue
        label, val = m.group(1).strip(), m.group(2).strip()
        if not val or (val.startswith("[") and val.endswith("]")) or val in ("-", "Belum ditetapkan"):
            continue
        if label in mapping:
            if mapping[label] == "fakultas" and "," in val:
                fak, univ = [x.strip() for x in val.split(",", 1)]
                extracted["fakultas"] = fak
                if univ:
                    extracted["universitas"] = univ
            else:
                extracted[mapping[label]] = val
    return extracted


def parse_bagian_awal(path: Path) -> dict[str, str]:
    """Extract titles, Indonesian/English abstracts, and keywords from naskah/bagian-awal.md."""
    text = read_text(path)
    result: dict[str, str] = {}

    m_id = re.search(r"(?:Judul(?:\s+Indonesia|\s+Skripsi)?)\s*[:\-]\s*(.+)", text, re.IGNORECASE)
    if m_id:
        v = m_id.group(1).strip().strip("*").strip()
        if v and not (v.startswith("[") and v.endswith("]")):
            result["title"] = v

    m_en = re.search(r"(?:Judul\s+(?:Bahasa\s+)?Inggris|Title\s*\(EN\)|English\s+Title)\s*[:\-]\s*(.+)", text, re.IGNORECASE)
    if m_en:
        v = m_en.group(1).strip().strip("*").strip()
        if v and not (v.startswith("[") and v.endswith("]")):
            result["titleen"] = v

    # Extract sections by heading
    sections = re.split(r"(?m)^#{1,3}\s+", text)
    for sec in sections[1:]:
        lines = sec.splitlines()
        heading = lines[0].strip().lower()
        body = "\n".join(lines[1:]).strip()
        if heading.startswith("abstrak") and "en" not in heading and "inggris" not in heading:
            kw_m = re.search(r"(?im)^\*{0,2}Kata\s+[Kk]unci\*{0,2}\s*:\s*(.+)$", body)
            if kw_m:
                result["keywords_id"] = kw_m.group(1).strip()
                body = body[: kw_m.start()].strip()
            if body and not (body.startswith("[") and body.endswith("]")):
                result["abstrak"] = body
        elif heading.startswith("abstract") or "abstrak (en" in heading or "inggris" in heading:
            kw_m = re.search(r"(?im)^\*{0,2}Keywords?\*{0,2}\s*:\s*(.+)$", body)
            if kw_m:
                result["keywords_en"] = kw_m.group(1).strip()
                body = body[: kw_m.start()].strip()
            if body and not (body.startswith("[") and body.endswith("]")):
                result["abstract"] = body
    return result


def toggle_chapter_includes(tex: str, mode: str) -> str:
    """Comment out Bab 4-6 in proposal mode; enable them in skripsi mode."""
    targets = ("babs/4-hasil.tex", "babs/5-pembahasan.tex", "babs/6-penutup.tex")
    out_lines = []
    for line in tex.splitlines(keepends=True):
        matched = False
        for t in targets:
            if f"\\include{{{t}}}" in line:
                matched = True
                eol = "\r\n" if line.endswith("\r\n") else ("\n" if line.endswith("\n") else "")
                if mode == "proposal":
                    out_lines.append(f"% \\include{{{t}}}{eol}")
                else:
                    out_lines.append(f"\\include{{{t}}}{eol}")
                break
        if not matched:
            out_lines.append(line)
    return "".join(out_lines)


def cmd_set_meta(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    template_path = latex_dir / "template.tex"
    tex = read_text(template_path)

    updates: dict[str, str] = {}
    if args.from_profil:
        p = Path(args.from_profil).expanduser().resolve()
        if p.exists():
            updates.update(parse_profil_mahasiswa(p))
        else:
            print(f"WARN: profil file not found: {p}", file=sys.stderr)

    if args.from_bagian_awal:
        p = Path(args.from_bagian_awal).expanduser().resolve()
        if p.exists():
            ba = parse_bagian_awal(p)
            for k in ("title", "titleen"):
                if k in ba:
                    updates[k] = ba[k]
        else:
            print(f"WARN: bagian-awal file not found: {p}", file=sys.stderr)

    cli_map = {
        "title": args.title,
        "titleen": args.titleen,
        "nama": args.nama,
        "nim": args.nim,
        "prodi": args.prodi,
        "departemen": args.departemen,
        "fakultas": args.fakultas,
        "universitas": args.universitas,
        "tahun": args.tahun,
        "tanggalujian": args.tanggalujian,
        "pembimbingsatu": args.pembimbing1,
        "nikpembimbingsatu": args.nik1,
        "pembimbingdua": args.pembimbing2,
        "nikpembimbingdua": args.nik2,
        "kadep": args.kadep,
        "nipkadep": args.nipkadep,
    }
    for k, v in cli_map.items():
        if v is not None:
            updates[k] = v

    if args.mode == "proposal":
        updates.setdefault("kadep", "")
        updates.setdefault("nipkadep", "")

    changed: list[str] = []
    for k, v in updates.items():
        tex, ok = replace_macro_value(tex, k, v)
        if ok:
            changed.append(f"\\{k}{{{v}}}")

    if args.mode:
        tex = toggle_chapter_includes(tex, args.mode)
        changed.append(f"mode={args.mode}")

    if args.fix_toc_refname:
        if r"\addcontentsline{toc}{section}{Daftar Pustaka}" in tex:
            tex = tex.replace(
                r"\addcontentsline{toc}{section}{Daftar Pustaka}",
                r"\addcontentsline{toc}{section}{Daftar Referensi}",
            )
            changed.append("TOC: Daftar Pustaka -> Daftar Referensi")

    if not changed:
        print("No metadata changes requested or extracted.")
        return 0

    if args.dry_run:
        print("[DRY-RUN] Would apply changes to template.tex:")
        for c in changed:
            print(f"  - {c}")
        return 0

    write_text(template_path, tex)
    print(f"Updated {template_path}:")
    for c in changed:
        print(f"  - {c}")
    return 0


# ---------------------------------------------------------------------------
# Subcommand: sync-frontmatter
# ---------------------------------------------------------------------------


def format_frontmatter_tex(target: str, body: str, keywords: str | None = None) -> str:
    """Wrap body paragraphs into the exact skripsi-filkom.cls frontmatter file structure."""
    paras = [p.strip() for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]
    tex_body = "\n\n".join(convert_inline_md(p, {}) for p in paras)

    if target == "abstrak":
        kw = keywords or "kata kunci 1, kata kunci 2, kata kunci 3, kata kunci 4, kata kunci 5"
        return (
            "\\newpage\n"
            "\\centering{\n"
            "  \\bfseries\\LARGE{\n"
            "    ABSTRAK \\\\\n"
            "  }\n"
            "}\n"
            "\\addcontentsline{toc}{section}{Abstrak}\n"
            "\\vspace{10mm}\n"
            "\\normalsize\n"
            "\\justifying\n\n"
            "\\noindent\n"
            "\\textbf{\\pnama, \\ptitle}\n"
            "\\textbf{\n"
            "  \\noindent\n"
            "  \\\\Pembimbing: \\ppembimbingsatu\n"
            "  \\ifthenelse{\\equal{\\ppembimbingdua}{}}\n"
            "  {} {\\phantom{ }dan \\ppembimbingdua}}\n\n"
            "\\vspace{5mm}\n\n"
            "\\indent\n"
            f"{tex_body}\n\n"
            "\\vspace{5mm}\n"
            "\\noindent\n"
            f"Kata kunci: {escape_latex_prose(kw)}\n"
        )

    if target == "abstract":
        kw = keywords or "keyword 1, keyword 2, keyword 3, keyword 4, keyword 5"
        return (
            "\\newpage\n"
            "\\centering{\n"
            "  \\bfseries\\LARGE{\n"
            "    ABSTRACT \\\\\n"
            "  }\n"
            "}\n"
            "\\addcontentsline{toc}{section}{Abstract}\n"
            "\\vspace{10mm}\n"
            "\\normalsize\n"
            "\\justifying\n\n"
            "\\noindent\n"
            "\\textbf{\\pnama, \\ptitleen}\n"
            "\\textbf{\n"
            "  \\noindent\n"
            "  \\\\Supervisor: \\ppembimbingsatu\n"
            "  \\ifthenelse{\\equal{\\ppembimbingdua}{}}\n"
            "  {} {\\phantom{ }and \\ppembimbingdua}\n"
            "}\n\n"
            "\\vspace{5mm}\n\n"
            "\\indent\n"
            f"{tex_body}\n\n"
            "\\vspace{5mm}\n"
            "\\noindent\n"
            f"Keywords: {escape_latex_prose(kw)}\n"
        )

    # prakata
    return (
        "\\newpage\n"
        "\\centering{\n"
        "  \\bfseries\\LARGE{\n"
        "    PRAKATA \\\\\n"
        "  }\n"
        "}\n"
        "\\addcontentsline{toc}{section}{Prakata}\n"
        "\\vspace{10mm}\n"
        "\\normalsize\n"
        "\\justifying\n\n"
        f"{tex_body}\n"
    )


def cmd_sync_frontmatter(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    target = args.target
    body = ""
    keywords = args.keywords

    if args.from_bagian_awal:
        ba = parse_bagian_awal(Path(args.from_bagian_awal).expanduser().resolve())
        if target == "abstrak":
            body = ba.get("abstrak", "")
            keywords = keywords or ba.get("keywords_id")
        elif target == "abstract":
            body = ba.get("abstract", "")
            keywords = keywords or ba.get("keywords_en")
    elif args.text_file:
        body = read_text(Path(args.text_file).expanduser().resolve()).strip()

    if not body:
        print(f"ERROR: No body content found for {target}.", file=sys.stderr)
        return 1

    rendered = format_frontmatter_tex(target, body, keywords)
    out_path = latex_dir / f"{target}.tex"

    words = len(latex_to_plain_words(body))
    if target in ("abstrak", "abstract"):
        if words < 200 or words > 300:
            print(f"WARN: {target} word count is {words} (FILKOM UB v3.0 target: 200-300 words).")
        if keywords:
            kw_count = len([k for k in keywords.split(",") if k.strip()])
            if kw_count < 5 or kw_count > 7:
                print(f"WARN: {target} keyword count is {kw_count} (FILKOM UB v3.0 target: 5-7 keywords).")

    if args.dry_run:
        print(f"[DRY-RUN] {out_path} ({words} words):\n")
        print(rendered)
        return 0

    write_text(out_path, rendered)
    print(f"Synced {out_path} ({words} words).")
    return 0


# ---------------------------------------------------------------------------
# Markdown -> LaTeX Converter (sync-chapter & sync-all)
# ---------------------------------------------------------------------------


def convert_inline_md(text: str, bib_index: dict[tuple[str, str], str]) -> str:
    """Convert inline Markdown formatting and matching citations into LaTeX."""
    # Protect inline math $...$ and inline code `...` with placeholders
    placeholders: list[str] = []

    def stash(val: str) -> str:
        token = f"\x00PH{len(placeholders)}\x00"
        placeholders.append(val)
        return token

    # 1. Stash inline math $...$
    s = re.sub(r"\$[^$\n]+\$", lambda m: stash(m.group(0)), text)
    # 2. Stash inline code `...`
    s = re.sub(
        r"`([^`]+)`",
        lambda m: stash(f"\\texttt{{{escape_latex_prose(m.group(1))}}}"),
        s,
    )
    # 3. Stash existing LaTeX citation/ref commands
    s = re.sub(
        r"\\(?:cite|citep|citet|citealt|citealp|ref|pageref|label)\*?(?:\[[^\]]*\]){0,2}\{[^}]+\}",
        lambda m: stash(m.group(0)),
        s,
    )

    # 4. Escape plain prose special characters
    s = escape_latex_prose(s)

    # 5. Convert **bold** and *italic*
    s = re.sub(r"\*\*([^*\n]+)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\\textit{\1}", s)

    # 6. Auto-convert parenthetical citations (Author, 2020) if present in bib_index
    if bib_index:

        def repl_paren_cite(m: re.Match) -> str:
            inner = m.group(1)
            chunks = [c.strip() for c in inner.split(";")]
            keys: list[str] = []
            for ch in chunks:
                cm = re.match(
                    r"^([A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'-]+)(?:,\s*et\s+al\.|\s+et\s+al\.|\s*(?:dan|\\&)\s*[A-Z][^,]+)?,\s*(\d{4}[a-z]?)$",
                    ch,
                )
                if not cm:
                    return m.group(0)
                key = bib_index.get((cm.group(1).lower(), cm.group(2)))
                if not key:
                    return m.group(0)
                keys.append(key)
            return stash(f"\\citep{{{','.join(keys)}}}")

        s = re.sub(r"\(([^()\n]*\d{4}[a-z]?[^()\n]*)\)", repl_paren_cite, s)

    # Restore stashed tokens
    for idx, val in enumerate(placeholders):
        s = s.replace(f"\x00PH{idx}\x00", val)
    return s


def slugify_label(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:36] or "item"


def render_md_table(
    rows: list[list[str]],
    caption: str | None,
    source: str | None,
    bib_index: dict[tuple[str, str], str],
) -> str:
    """Render a Markdown table into LaTeX tabular or longtable."""
    if not rows:
        return ""
    ncols = max(len(r) for r in rows)
    norm_rows = [r + [""] * (ncols - len(r)) for r in rows]
    header = norm_rows[0]
    body = norm_rows[1:]
    colspec = "l" * ncols
    cap_text = escape_latex_prose(caption) if caption else "Tabel"
    lbl = f"tab:{slugify_label(caption or header[0])}"

    def fmt_row(r: list[str]) -> str:
        return " & ".join(convert_inline_md(cell.strip(), bib_index) for cell in r) + r" \\"

    use_long = len(body) > 20
    lines: list[str] = []
    if use_long:
        lines.append(f"\\begin{{longtable}}{{{colspec}}}")
        lines.append(f"  \\caption{{{cap_text}}} \\label{{{lbl}}} \\\\")
        lines.append("  \\hline")
        lines.append(f"  {fmt_row(header)}")
        lines.append("  \\hline")
        lines.append("  \\endfirsthead")
        lines.append(f"  \\caption{{{cap_text} (lanjutan)}} \\\\")
        lines.append("  \\hline")
        lines.append(f"  {fmt_row(header)}")
        lines.append("  \\hline")
        lines.append("  \\endhead")
        lines.append("  \\hline")
        lines.append("  \\endfoot")
        for r in body:
            lines.append(f"  {fmt_row(r)}")
        lines.append("  \\hline")
        if source:
            lines.append(f"  \\multicolumn{{{ncols}}}{{l}}{{\\footnotesize{{{convert_inline_md(source, bib_index)}}}}} \\\\")
        lines.append("\\end{longtable}")
    else:
        lines.append("\\begin{table}[ht]")
        lines.append("  \\centering")
        lines.append(f"  \\caption{{{cap_text}}}")
        lines.append(f"  \\label{{{lbl}}}")
        lines.append("  \\renewcommand{\\arraystretch}{1.2}")
        lines.append(f"  \\begin{{tabular}}{{{colspec}}}")
        lines.append("    \\hline")
        lines.append(f"    {fmt_row(header)}")
        lines.append("    \\hline")
        for r in body:
            lines.append(f"    {fmt_row(r)}")
        lines.append("    \\hline")
        if source:
            lines.append(f"    \\multicolumn{{{ncols}}}{{l}}{{\\footnotesize{{{convert_inline_md(source, bib_index)}}}}} \\\\")
        lines.append("  \\end{tabular}")
        lines.append("\\end{table}")
    return "\n".join(lines)


def markdown_to_latex_chapter(
    md_text: str,
    chapter_num: int,
    bib_index: dict[tuple[str, str], str],
) -> str:
    """Convert a Markdown chapter into skripsi-filkom.cls-safe LaTeX."""
    lines = md_text.splitlines()
    out: list[str] = []

    if chapter_num == 1:
        out.extend(
            [
                "\\newpage",
                "\\pagenumbering{arabic}",
                "\\setcounter{page}{1}",
                "\\setstretch{1.15}",
                "",
            ]
        )
    else:
        out.append("\\newpage")

    chapter_emitted = False
    i = 0
    n = len(lines)
    pending_table_caption: str | None = None

    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        # Blank line
        if not stripped:
            i += 1
            continue

        # Display math block $$ ... $$
        if stripped.startswith("$$"):
            math_lines: list[str] = []
            if stripped == "$$":
                i += 1
                while i < n and lines[i].strip() != "$$":
                    math_lines.append(lines[i])
                    i += 1
                i += 1
            else:
                math_lines.append(stripped.strip("$").strip())
                i += 1
            out.append("\\begin{equation}")
            out.extend(f"  {ml}" for ml in math_lines)
            out.append("\\end{equation}")
            out.append("")
            continue

        # Fenced code block ```
        if stripped.startswith("```"):
            i += 1
            code_lines: list[str] = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            out.append("\\begin{Verbatim}[numbers=left,xleftmargin=5mm,fontsize=\\small]")
            out.extend(code_lines)
            out.append("\\end{Verbatim}")
            out.append("")
            continue

        # Headings (#, ##, ###, ####)
        hm = re.match(r"^(#{1,4})\s+(.+?)\s*$", stripped)
        if hm:
            level = len(hm.group(1))
            title = hm.group(2).strip()
            if level == 1:
                # Strip leading "BAB X" / "Bab X:" prefix since skripsi-filkom.cls adds BAB \thesection
                clean_title = re.sub(r"^(?:BAB\s+\d+[\s:\-–—]*)", "", title, flags=re.IGNORECASE).strip() or title
                out.append(f"\\chapter{{{escape_latex_prose(clean_title)}}}")
                out.append("")
                chapter_emitted = True
            elif level == 2:
                if not chapter_emitted:
                    out.append(f"\\chapter{{{CHAPTER_DEFAULT_TITLES.get(chapter_num, 'Bab')}}}")
                    out.append("")
                    chapter_emitted = True
                clean_title = re.sub(r"^\d+\.\d+\s+", "", title).strip()
                out.append(f"\\section{{{escape_latex_prose(clean_title)}}}")
                out.append("")
            elif level == 3:
                clean_title = re.sub(r"^\d+\.\d+\.\d+\s+", "", title).strip()
                out.append(f"\\subsection{{{escape_latex_prose(clean_title)}}}")
                out.append("")
            else:
                # NEVER emit \subsubsection in skripsi-filkom.cls!
                clean_title = re.sub(r"^\d+(?:\.\d+)+\s+", "", title).strip()
                out.append(f"\\paragraph{{{escape_latex_prose(clean_title)}}}")
                out.append("")
            i += 1
            continue

        # Ensure chapter header exists before body
        if not chapter_emitted:
            out.append(f"\\chapter{{{CHAPTER_DEFAULT_TITLES.get(chapter_num, 'Bab')}}}")
            out.append("")
            chapter_emitted = True

        # Detect preceding "Tabel X.Y ..." caption line right before a Markdown table
        cap_m = re.match(r"^\*{0,2}Tabel\s+\d+\.\d+\s+(.+?)\*{0,2}\s*$", stripped)
        if cap_m and i + 1 < n:
            lookahead = i + 1
            while lookahead < n and not lines[lookahead].strip():
                lookahead += 1
            if lookahead < n and lines[lookahead].strip().startswith("|"):
                pending_table_caption = cap_m.group(1).strip().rstrip(".")
                i += 1
                continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            trows: list[list[str]] = []
            while i < n and lines[i].strip().startswith("|"):
                row_line = lines[i].strip().strip("|")
                cells = [c.strip() for c in row_line.split("|")]
                if not all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
                    trows.append(cells)
                i += 1
            source_line: str | None = None
            look = i
            while look < n and not lines[look].strip():
                look += 1
            if look < n and re.match(r"^\*{0,2}Sumber\s*:", lines[look].strip(), re.IGNORECASE):
                source_line = lines[look].strip().strip("*")
                i = look + 1
            out.append(render_md_table(trows, pending_table_caption, source_line, bib_index))
            out.append("")
            pending_table_caption = None
            continue

        # Image ![caption](path)
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", stripped)
        if img_m:
            cap = img_m.group(1).strip()
            img_path = img_m.group(2).strip().replace("\\", "/")
            if not img_path.startswith("babs/images/"):
                img_path = f"babs/images/{Path(img_path).name}"
            lbl = f"fig:{slugify_label(cap or Path(img_path).stem)}"
            out.extend(
                [
                    "\\begin{figure}[ht]",
                    "  \\centering",
                    f"  \\includegraphics[width=0.8\\textwidth]{{{img_path}}}",
                    f"  \\caption{{{escape_latex_prose(cap or Path(img_path).stem)}}}",
                    f"  \\label{{{lbl}}}",
                    "\\end{figure}",
                    "",
                ]
            )
            i += 1
            continue

        # Blockquote > ...
        if stripped.startswith(">"):
            q_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("\\begin{displayquote}")
            out.append(f"  {convert_inline_md(' '.join(q_lines), bib_index)}")
            out.append("\\end{displayquote}")
            out.append("")
            continue

        # Ordered list (1. ...)
        if re.match(r"^\d+\.\s+", stripped):
            out.append("\\begin{enumerate}")
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                out.append(f"  \\item {convert_inline_md(item_text, bib_index)}")
                i += 1
                # Nested alphabetical sublist (  a. ...)
                if i < n and re.match(r"^\s{2,}[a-z]\.\s+", lines[i]):
                    out.append("  \\begin{enumerate}[label=\\alph*.]")
                    while i < n and re.match(r"^\s{2,}[a-z]\.\s+", lines[i]):
                        sub_text = re.sub(r"^\s+[a-z]\.\s+", "", lines[i]).strip()
                        out.append(f"    \\item {convert_inline_md(sub_text, bib_index)}")
                        i += 1
                    out.append("  \\end{enumerate}")
            out.append("\\end{enumerate}")
            out.append("")
            continue

        # Unordered list (- ... or * ...)
        if re.match(r"^[-*]\s+", stripped):
            out.append("\\begin{itemize}")
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*]\s+", "", lines[i]).strip()
                out.append(f"  \\item {convert_inline_md(item_text, bib_index)}")
                i += 1
            out.append("\\end{itemize}")
            out.append("")
            continue

        # Normal paragraph (collect consecutive non-special lines)
        para_lines: list[str] = []
        while i < n:
            cur = lines[i].strip()
            if (
                not cur
                or cur.startswith(("#", ">", "```", "$$", "|", "!["))
                or re.match(r"^\d+\.\s+", cur)
                or re.match(r"^[-*]\s+", cur)
            ):
                break
            para_lines.append(cur)
            i += 1
        if para_lines:
            out.append(convert_inline_md(" ".join(para_lines), bib_index))
            out.append("")

    return "\n".join(out).rstrip() + "\n"


def cmd_sync_chapter(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    md_path = Path(args.input).expanduser().resolve()
    if not md_path.exists():
        print(f"ERROR: Markdown input not found: {md_path}", file=sys.stderr)
        return 1

    bib_path = Path(args.bib).expanduser().resolve() if args.bib else (latex_dir / "referensi.bib")
    bib_index = build_author_year_index(parse_bibtex_entries(bib_path))

    tex_content = markdown_to_latex_chapter(read_text(md_path), args.chapter, bib_index)
    out_path = latex_dir / CHAPTER_MAP[args.chapter]

    if args.dry_run:
        print(f"[DRY-RUN] {md_path.name} -> {out_path}:\n")
        print(tex_content)
        return 0

    write_text(out_path, tex_content)
    print(f"Synced {md_path.name} -> {out_path} ({len(tex_content.splitlines())} lines).")
    return 0


def cmd_sync_all(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    ws = Path(args.workspace).expanduser().resolve() if args.workspace else latex_dir.parent

    print(f"=== Syncing Workspace ({ws}) -> LaTeX ({latex_dir}) ===")
    profil = ws / "profil-mahasiswa.md"
    bagian_awal = ws / "naskah" / "bagian-awal.md"
    if profil.exists() or bagian_awal.exists():
        meta_ns = argparse.Namespace(
            latex_dir=str(latex_dir),
            from_profil=str(profil) if profil.exists() else None,
            from_bagian_awal=str(bagian_awal) if bagian_awal.exists() else None,
            title=None,
            titleen=None,
            nama=None,
            nim=None,
            prodi=None,
            departemen=None,
            fakultas=None,
            universitas=None,
            tahun=None,
            tanggalujian=None,
            pembimbing1=None,
            nik1=None,
            pembimbing2=None,
            nik2=None,
            kadep=None,
            nipkadep=None,
            mode=args.mode,
            fix_toc_refname=True,
            dry_run=args.dry_run,
        )
        cmd_set_meta(meta_ns)

    if bagian_awal.exists():
        ba = parse_bagian_awal(bagian_awal)
        for target in ("abstrak", "abstract"):
            if target in ba:
                fm_ns = argparse.Namespace(
                    latex_dir=str(latex_dir),
                    target=target,
                    from_bagian_awal=str(bagian_awal),
                    text_file=None,
                    keywords=None,
                    dry_run=args.dry_run,
                )
                cmd_sync_frontmatter(fm_ns)

    naskah_dir = ws / "naskah"
    synced_chapters = 0
    if naskah_dir.exists():
        for ch_num, globs in CHAPTER_MD_GLOBS.items():
            matched_file = None
            for pattern in globs:
                hits = sorted(naskah_dir.glob(pattern))
                if hits:
                    matched_file = hits[0]
                    break
            if not matched_file:
                continue
            body_words = len(re.findall(r"\w+", read_text(matched_file)))
            if body_words < 20 and not args.force_skeleton:
                print(f"Skipped {matched_file.name} (skeleton: only {body_words} words; pass --force-skeleton to sync).")
                continue
            ch_ns = argparse.Namespace(
                latex_dir=str(latex_dir),
                chapter=ch_num,
                input=str(matched_file),
                bib=None,
                dry_run=args.dry_run,
            )
            cmd_sync_chapter(ch_ns)
            synced_chapters += 1

    if synced_chapters == 0:
        print("No populated naskah/bab-0X-*.md chapters found to sync.")
    return 0


# ---------------------------------------------------------------------------
# Subcommand: bib
# ---------------------------------------------------------------------------


def cmd_bib(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    bib_path = latex_dir / "referensi.bib"

    if args.bib_action == "list":
        entries = parse_bibtex_entries(bib_path)
        if not entries:
            print("referensi.bib has no entries.")
            return 0
        print(f"=== referensi.bib ({len(entries)} entries) ===")
        for e in entries:
            print(f"  [{e['key']}] ({e['type']}, {e['year'] or '?'}) {e['author'] or '?'} — {e['title'] or '?'}")
        return 0

    if args.bib_action == "add":
        raw_entry = ""
        if args.entry_file:
            raw_entry = read_text(Path(args.entry_file).expanduser().resolve()).strip()
        elif args.raw:
            raw_entry = args.raw.strip()
        else:
            print("ERROR: Provide --entry-file or --raw.", file=sys.stderr)
            return 1

        m = re.match(r"@([a-zA-Z]+)\s*\{\s*([^,\s]+)\s*,", raw_entry)
        if not m:
            print("ERROR: Invalid BibTeX entry (must start with @type{key, ...).", file=sys.stderr)
            return 1
        new_key = m.group(2).strip()
        existing = parse_bibtex_entries(bib_path)
        dup = next((e for e in existing if e["key"] == new_key), None)
        content = read_text(bib_path) if bib_path.exists() else ""

        if dup:
            if not args.replace:
                print(f"ERROR: Key '{new_key}' already exists in referensi.bib (use --replace to overwrite).", file=sys.stderr)
                return 1
            content = content[: dup["start"]] + raw_entry + content[dup["end"] :]
            write_text(bib_path, content.strip() + "\n")
            print(f"Replaced BibTeX entry '{new_key}' in {bib_path}.")
            return 0

        sep = "\n\n" if content.strip() else ""
        write_text(bib_path, content.rstrip() + sep + raw_entry + "\n")
        print(f"Added BibTeX entry '{new_key}' to {bib_path}.")
        return 0

    if args.bib_action == "remove":
        if not args.key:
            print("ERROR: Provide --key <bibtex_key>.", file=sys.stderr)
            return 1
        entries = parse_bibtex_entries(bib_path)
        target = next((e for e in entries if e["key"] == args.key), None)
        if not target:
            print(f"ERROR: Key '{args.key}' not found in referensi.bib.", file=sys.stderr)
            return 1
        content = read_text(bib_path)
        updated = (content[: target["start"]] + content[target["end"] :]).strip()
        updated = re.sub(r"\n{3,}", "\n\n", updated)
        write_text(bib_path, (updated + "\n") if updated else "")
        print(f"Removed BibTeX entry '{args.key}' from {bib_path}.")
        return 0

    if args.bib_action == "sync-check":
        entries = parse_bibtex_entries(bib_path)
        bib_keys = {e["key"] for e in entries}
        cited = scan_tex_citations(latex_dir)
        cited_keys = set(cited.keys())

        missing = sorted(cited_keys - bib_keys)
        unused = sorted(bib_keys - cited_keys)

        print(f"=== BibTeX Sync Check ({latex_dir}) ===")
        print(f"Entries in referensi.bib : {len(bib_keys)}")
        print(f"Unique keys cited in .tex: {len(cited_keys)}")
        if missing:
            print(f"MISSING from referensi.bib ({len(missing)}):")
            for k in missing:
                print(f"  - {k} (cited at {', '.join(cited[k])})")
        if unused:
            print(f"UNUSED in referensi.bib ({len(unused)} — remove or cite per RDMC RF rule):")
            for k in unused:
                print(f"  - {k}")
        if args.bank:
            bank_path = Path(args.bank).expanduser().resolve()
            if bank_path.exists():
                bank_txt = read_text(bank_path)
                digunakan = len(re.findall(r"\|\s*`?DIGUNAKAN`?\s*\|", bank_txt))
                tidak = len(re.findall(r"\|\s*`?TIDAK DIGUNAKAN`?\s*\|", bank_txt))
                print(f"bank-referensi.md counts : DIGUNAKAN={digunakan}, TIDAK DIGUNAKAN={tidak}")
                if digunakan and digunakan != len(cited_keys):
                    print(f"  WARN: bank-referensi.md has {digunakan} DIGUNAKAN entries, while .tex cites {len(cited_keys)} unique keys.")
        if not missing and not unused:
            print("[OK] 1-to-1 parity between .tex citations and referensi.bib!")
            return 0
        return 1

    return 0


# ---------------------------------------------------------------------------
# Subcommand: audit
# ---------------------------------------------------------------------------


def cmd_audit(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    errors: list[str] = []
    warnings: list[str] = []

    template_path = latex_dir / "template.tex"
    template_tex = read_text(template_path) if template_path.exists() else ""

    # 1. Title word count (10-15 words)
    title = extract_macro_value(template_tex, "title") or ""
    title_words = len(title.split())
    if title and not (10 <= title_words <= 15):
        warnings.append(f"Title length is {title_words} words (FILKOM UB v3.0 recommends 10-15 words).")

    # 2. Abstract word counts & keywords
    for fname, kw_label in (("abstrak.tex", "Kata kunci"), ("abstract.tex", "Keywords")):
        fpath = latex_dir / fname
        if not fpath.exists():
            errors.append(f"Missing required frontmatter file: {fname}")
            continue
        raw = read_text(fpath)
        # Extract body between \indent and \vspace{5mm}\n\noindent\nKata kunci/Keywords
        m_body = re.search(r"\\indent(.*?)(?:\\vspace\{5mm\}\s*\\noindent\s*(?:Kata kunci|Keywords)\s*:|$)", raw, re.DOTALL)
        body_text = m_body.group(1) if m_body else raw
        wcount = len(latex_to_plain_words(body_text))
        if not (200 <= wcount <= 300):
            warnings.append(f"{fname}: abstract length is {wcount} words (target: 200-300 words).")
        m_kw = re.search(rf"{kw_label}\s*:\s*(.+)", raw, re.IGNORECASE)
        if m_kw:
            kws = [k.strip() for k in m_kw.group(1).split(",") if k.strip()]
            if not (5 <= len(kws) <= 7):
                warnings.append(f"{fname}: {len(kws)} keywords found (target: 5-7).")

    # 3. Citations vs referensi.bib
    bib_entries = parse_bibtex_entries(latex_dir / "referensi.bib")
    bib_keys = {e["key"] for e in bib_entries}
    cited = scan_tex_citations(latex_dir)
    for k in sorted(set(cited.keys()) - bib_keys):
        errors.append(f"Missing BibTeX key '{k}' cited at {', '.join(cited[k])}")
    for k in sorted(bib_keys - set(cited.keys())):
        warnings.append(f"Unused BibTeX entry '{k}' in referensi.bib (Daftar Referensi must list cited works only).")

    # 4. Scan all .tex files for labels, refs, images, \subsubsection, raw citations, RDMC checks, boilerplate
    labels: dict[str, list[str]] = {}
    refs: list[tuple[str, str]] = []
    raw_cite_re = re.compile(r"\([A-Z][A-Za-z'-]+(?:\s+et\s+al\.|\s*(?:dan|&)\s*[A-Z][A-Za-z'-]+)?,\s*(?:19|20)\d{2}[a-z]?\)")

    for tex_path in sorted(latex_dir.rglob("*.tex")):
        rel = tex_path.relative_to(latex_dir).as_posix()
        raw = read_text(tex_path)
        for lineno, line in enumerate(raw.splitlines(), start=1):
            clean = re.sub(r"(?<!\\)%.*$", "", line)
            loc = f"{rel}:L{lineno}"

            # Forbidden \subsubsection in skripsi-filkom.cls
            if re.search(r"\\subsubsection\b", clean):
                errors.append(f"{loc}: Forbidden \\subsubsection detected (skripsi-filkom.cls remaps it to undefined \\subsubsubsection!).")

            # Labels & refs
            for lm in re.finditer(r"\\label\{([^}]+)\}", clean):
                labels.setdefault(lm.group(1).strip(), []).append(loc)
            for rm in re.finditer(r"\\(?:ref|pageref|eqref)\{([^}]+)\}", clean):
                refs.append((rm.group(1).strip(), loc))

            # Images
            for im in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", clean):
                img_rel = im.group(1).strip()
                img_candidate = latex_dir / img_rel
                if not img_candidate.exists() and not any((latex_dir / f"{img_rel}{ext}").exists() for ext in (".png", ".jpg", ".jpeg", ".pdf")):
                    errors.append(f"{loc}: Missing image file '{img_rel}'")

            # Unconverted raw Harvard citations
            for rc in raw_cite_re.finditer(clean):
                warnings.append(f"{loc}: Hardcoded citation '{rc.group(0)}' — convert to \\citep{{...}} for BibTeX sync.")

            # RDMC structure red flags
            if rel.endswith("1-pendahuluan.tex") and re.search(r"\\section\{Batasan Masalah\}", clean, re.IGNORECASE):
                warnings.append(f"{loc}: RDMC rule prefers integrating scope (LB02) inside 1.1 Latar Belakang instead of a separate 'Batasan Masalah' section.")
            if rel.endswith("3-metodologi.tex") and re.search(r"\\(?:section|subsection)\{.*Jadwal\s+Penelitian.*\}", clean, re.IGNORECASE):
                errors.append(f"{loc}: RDMC/FILKOM workflow prohibits 'Jadwal Penelitian' inside Bab 3.")

        # Boilerplate detection
        for pat, desc in BOILERPLATE_PATTERNS:
            if re.search(pat, raw):
                warnings.append(f"{rel}: {desc}")

    # Bab 1 Arabic page numbering check
    bab1 = latex_dir / "babs" / "1-pendahuluan.tex"
    if bab1.exists() and r"\pagenumbering{arabic}" not in strip_latex_comments(read_text(bab1)):
        errors.append("babs/1-pendahuluan.tex is missing \\pagenumbering{arabic} (Arabic page numbering will break!).")

    # Duplicate labels & undefined refs
    for lbl, locs in sorted(labels.items()):
        if len(locs) > 1:
            errors.append(f"Duplicate \\label{{{lbl}}} at {', '.join(locs)}")
    for ref_key, loc in refs:
        if ref_key not in labels:
            errors.append(f"{loc}: Undefined reference \\ref{{{ref_key}}}")

    if args.json:
        print(json.dumps({"latex_dir": str(latex_dir), "errors": errors, "warnings": warnings}, indent=2, ensure_ascii=False))
    else:
        print(f"=== Skripsi LaTeX Audit ({latex_dir}) ===")
        print(f"Errors  : {len(errors)}")
        for e in errors:
            print(f"  [ERROR] {e}")
        print(f"Warnings: {len(warnings)}")
        for w in warnings:
            print(f"  [WARN]  {w}")
        if not errors and not warnings:
            print("[OK] Clean audit — zero errors and zero warnings!")

    return 1 if errors else 0


# ---------------------------------------------------------------------------
# Subcommand: render-diagram
# ---------------------------------------------------------------------------


def load_diagram_renderer():
    """Dynamically load DiagramRenderer from sibling skripsi-docx skill."""
    diagram_py = Path(__file__).resolve().parents[2] / "skripsi-docx" / "scripts" / "builders" / "diagram.py"
    if not diagram_py.exists():
        raise FileNotFoundError(f"DiagramRenderer not found at {diagram_py}")
    spec = importlib.util.spec_from_file_location("riset_diagram_renderer", str(diagram_py))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod.DiagramRenderer


def cmd_render_diagram(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    spec_path = Path(args.spec).expanduser().resolve()
    if not spec_path.exists():
        print(f"ERROR: Spec JSON not found: {spec_path}", file=sys.stderr)
        return 1

    spec_data = json.loads(read_text(spec_path))
    DiagramRenderer = load_diagram_renderer()
    warnings: list[str] = []
    renderer = DiagramRenderer(warnings=warnings)

    images_dir = latex_dir / "babs" / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    rendered = renderer.render(spec_data, str(images_dir), name_hint=args.name)
    if not rendered:
        for w in warnings:
            print(f"ERROR: {w}", file=sys.stderr)
        return 1

    final_path = images_dir / f"{args.name}.png"
    if Path(rendered).resolve() != final_path.resolve():
        shutil.move(rendered, final_path)

    engine = renderer.last_engines[-1] if renderer.last_engines else "unknown"
    caption = args.caption or spec_data.get("caption") or args.name.replace("_", " ").capitalize()
    label = args.label or f"fig:{slugify_label(args.name)}"
    width = args.width

    print(f"Rendered diagram -> {final_path} (engine: {engine})\n")
    print("Ready-to-paste LaTeX snippet:")
    print("\\begin{figure}[ht]")
    print("  \\centering")
    print(f"  \\includegraphics[width={width}\\textwidth]{{babs/images/{final_path.name}}}")
    print(f"  \\caption{{{escape_latex_prose(caption)}}}")
    print(f"  \\label{{{label}}}")
    print("\\end{figure}")
    return 0


# ---------------------------------------------------------------------------
# Subcommand: build & clean
# ---------------------------------------------------------------------------


def parse_latex_log(log_path: Path) -> dict:
    """Parse a LaTeX .log file for fatal errors, missing packages, warnings, and page count."""
    info = {
        "errors": [],
        "missing_sty": [],
        "undefined_refs": [],
        "undefined_cites": [],
        "overfull_count": 0,
        "pages": None,
        "output_line": None,
    }
    if not log_path.exists():
        return info
    lines = read_text(log_path).splitlines()
    for idx, line in enumerate(lines):
        if line.startswith("! "):
            ctx = line
            if idx + 1 < len(lines) and lines[idx + 1].strip():
                ctx += " | " + lines[idx + 1].strip()
            info["errors"].append(ctx)
            m_sty = re.search(r"File `([^']+)\.sty' not found", line)
            if m_sty and m_sty.group(1) not in info["missing_sty"]:
                info["missing_sty"].append(m_sty.group(1))
        elif "Reference `" in line and "undefined" in line:
            info["undefined_refs"].append(line.strip())
        elif "Citation `" in line and "undefined" in line:
            info["undefined_cites"].append(line.strip())
        elif line.startswith("Overfull \\hbox"):
            info["overfull_count"] += 1
        elif line.startswith("Output written on "):
            info["output_line"] = line.strip()
            mp = re.search(r"\((\d+)\s+page", line)
            if mp:
                info["pages"] = int(mp.group(1))
    return info


def cmd_build(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    main_tex = args.main
    stem = Path(main_tex).stem
    engine = args.engine

    if not (latex_dir / main_tex).exists():
        print(f"ERROR: Main TeX file not found: {latex_dir / main_tex}", file=sys.stderr)
        return 1
    if not shutil.which(engine):
        print(f"ERROR: LaTeX engine '{engine}' not found in PATH.", file=sys.stderr)
        return 1

    print(f"=== Building {latex_dir / main_tex} with {engine} ===")

    def run_step(cmd: list[str], label: str) -> int:
        res = subprocess.run(cmd, cwd=str(latex_dir), capture_output=True, text=True, check=False)
        print(f"  [{label}] exit={res.returncode}")
        return res.returncode

    tex_cmd = [engine, "-interaction=nonstopmode", "-file-line-error", main_tex]
    rc1 = run_step(tex_cmd, f"{engine} (pass 1)")
    if rc1 != 0:
        log_info = parse_latex_log(latex_dir / f"{stem}.log")
        print("\n[BUILD FAILED on pass 1]")
        for e in log_info["errors"][:10]:
            print(f"  ERROR: {e}")
        if log_info["missing_sty"]:
            pkgs = [STY_TO_PKG.get(s, s) for s in log_info["missing_sty"]]
            print(f"\n  Missing LaTeX package(s): {', '.join(log_info['missing_sty'])}")
            if shutil.which("miktex"):
                print(f"  Install with MiKTeX: miktex packages install {' '.join(pkgs)}")
            elif shutil.which("tlmgr"):
                print(f"  Install with TeX Live: tlmgr install {' '.join(pkgs)}")
        return rc1

    if not args.no_bibtex and shutil.which("bibtex"):
        run_step(["bibtex", stem], "bibtex")

    run_step(tex_cmd, f"{engine} (pass 2)")
    rc3 = run_step(tex_cmd, f"{engine} (pass 3)")

    log_info = parse_latex_log(latex_dir / f"{stem}.log")
    pdf_path = latex_dir / f"{stem}.pdf"

    print("\n=== Build Summary ===")
    if log_info["output_line"]:
        print(f"  {log_info['output_line']}")
    if pdf_path.exists():
        print(f"  PDF path       : {pdf_path} ({round(pdf_path.stat().st_size / 1024, 1)} KB)")
    if log_info["undefined_cites"]:
        print(f"  Undefined cites: {len(log_info['undefined_cites'])}")
        for c in log_info["undefined_cites"][:5]:
            print(f"    - {c}")
    if log_info["undefined_refs"]:
        print(f"  Undefined refs : {len(log_info['undefined_refs'])}")
        for r in log_info["undefined_refs"][:5]:
            print(f"    - {r}")
    if log_info["overfull_count"]:
        print(f"  Overfull hboxes: {log_info['overfull_count']}")
    if log_info["errors"]:
        print(f"  Errors         : {len(log_info['errors'])}")
        for e in log_info["errors"][:10]:
            print(f"    - {e}")

    if args.output and pdf_path.exists():
        dest = Path(args.output).expanduser().resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pdf_path, dest)
        print(f"  Copied PDF     : {dest}")

    if args.clean:
        cmd_clean(argparse.Namespace(latex_dir=str(latex_dir)))

    return rc3


def cmd_clean(args: argparse.Namespace) -> int:
    latex_dir = find_latex_dir(args.latex_dir)
    removed: list[str] = []
    for p in list(latex_dir.rglob("*")):
        if not p.is_file():
            continue
        if ".git" in p.parts:
            continue
        if p.name.endswith(".synctex.gz") or p.suffix in AUX_EXTENSIONS:
            p.unlink()
            removed.append(p.relative_to(latex_dir).as_posix())
    print(f"Cleaned {len(removed)} auxiliary file(s) from {latex_dir}.")
    return 0


# ---------------------------------------------------------------------------
# Argument Parser
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="CLI controller for FILKOM UB skripsi-latex")
    p.add_argument("--latex-dir", help="Path to skripsi-latex directory (auto-detected if omitted)")
    sub = p.add_subparsers(dest="command", required=True)

    # status
    s_status = sub.add_parser("status", help="Inspect skripsi-latex metadata, mode, placeholders, and PDF status")
    s_status.add_argument("--json", action="store_true", help="Output JSON")
    s_status.set_defaults(func=cmd_status)

    # doctor
    s_doc = sub.add_parser("doctor", help="Check LaTeX binaries and required skripsi-filkom.cls packages")
    s_doc.set_defaults(func=cmd_doctor)

    # set-meta
    s_meta = sub.add_parser("set-meta", help="Update template.tex metadata and proposal/skripsi mode")
    s_meta.add_argument("--from-profil", help="Read student & supervisor metadata from profil-mahasiswa.md")
    s_meta.add_argument("--from-bagian-awal", help="Read Indonesian/English titles from naskah/bagian-awal.md")
    s_meta.add_argument("--title")
    s_meta.add_argument("--titleen")
    s_meta.add_argument("--nama")
    s_meta.add_argument("--nim")
    s_meta.add_argument("--prodi")
    s_meta.add_argument("--departemen")
    s_meta.add_argument("--fakultas")
    s_meta.add_argument("--universitas")
    s_meta.add_argument("--tahun")
    s_meta.add_argument("--tanggalujian")
    s_meta.add_argument("--pembimbing1")
    s_meta.add_argument("--nik1")
    s_meta.add_argument("--pembimbing2")
    s_meta.add_argument("--nik2")
    s_meta.add_argument("--kadep")
    s_meta.add_argument("--nipkadep")
    s_meta.add_argument("--mode", choices=["proposal", "skripsi"], help="Toggle Proposal (Bab 1-3) vs Skripsi (Bab 1-6)")
    s_meta.add_argument("--fix-toc-refname", action="store_true", help="Change TOC 'Daftar Pustaka' -> 'Daftar Referensi'")
    s_meta.add_argument("--dry-run", action="store_true")
    s_meta.set_defaults(func=cmd_set_meta)

    # sync-frontmatter
    s_fm = sub.add_parser("sync-frontmatter", help="Update abstrak.tex, abstract.tex, or prakata.tex")
    s_fm.add_argument("--target", required=True, choices=["abstrak", "abstract", "prakata"])
    s_fm.add_argument("--from-bagian-awal", help="Extract from naskah/bagian-awal.md")
    s_fm.add_argument("--text-file", help="Plain text / Markdown body file")
    s_fm.add_argument("--keywords", help="Comma-separated keywords (5-7)")
    s_fm.add_argument("--dry-run", action="store_true")
    s_fm.set_defaults(func=cmd_sync_frontmatter)

    # sync-chapter
    s_ch = sub.add_parser("sync-chapter", help="Convert a Markdown chapter into babs/X-*.tex")
    s_ch.add_argument("--chapter", type=int, required=True, choices=[1, 2, 3, 4, 5, 6])
    s_ch.add_argument("--input", required=True, help="Path to Markdown chapter file")
    s_ch.add_argument("--bib", help="Optional path to .bib file for auto-matching citations")
    s_ch.add_argument("--dry-run", action="store_true")
    s_ch.set_defaults(func=cmd_sync_chapter)

    # sync-all
    s_all = sub.add_parser("sync-all", help="Sync metadata, abstracts, and all naskah/bab-01..06 chapters")
    s_all.add_argument("--workspace", help="Workspace folder containing profil-mahasiswa.md & naskah/")
    s_all.add_argument("--mode", choices=["proposal", "skripsi"])
    s_all.add_argument("--force-skeleton", action="store_true", help="Sync even nearly-empty skeleton chapters")
    s_all.add_argument("--dry-run", action="store_true")
    s_all.set_defaults(func=cmd_sync_all)

    # bib
    s_bib = sub.add_parser("bib", help="Manage referensi.bib entries and check citation parity")
    s_bib.add_argument("bib_action", choices=["list", "add", "remove", "sync-check"])
    s_bib.add_argument("--entry-file", help="File containing BibTeX entry (for add)")
    s_bib.add_argument("--raw", help="Raw BibTeX entry string (for add)")
    s_bib.add_argument("--replace", action="store_true", help="Overwrite existing key (for add)")
    s_bib.add_argument("--key", help="BibTeX key to remove (for remove)")
    s_bib.add_argument("--bank", help="Path to bank-referensi.md (for sync-check)")
    s_bib.set_defaults(func=cmd_bib)

    # audit
    s_aud = sub.add_parser("audit", help="Audit citations, refs, images, word counts, class safety & RDMC rules")
    s_aud.add_argument("--bank", help="Optional path to bank-referensi.md")
    s_aud.add_argument("--json", action="store_true")
    s_aud.set_defaults(func=cmd_audit)

    # render-diagram
    s_diag = sub.add_parser("render-diagram", help="Render JSON diagram spec into babs/images/<name>.png")
    s_diag.add_argument("--spec", required=True, help="Path to JSON diagram specification")
    s_diag.add_argument("--name", required=True, help="Output PNG stem (inside babs/images/)")
    s_diag.add_argument("--caption", help="Figure caption")
    s_diag.add_argument("--label", help="LaTeX label (default: fig:<name>)")
    s_diag.add_argument("--width", default="0.8", help="Width fraction of \\textwidth (default: 0.8)")
    s_diag.set_defaults(func=cmd_render_diagram)

    # build
    s_bld = sub.add_parser("build", help="Compile template.tex into PDF with full pdflatex+bibtex pipeline")
    s_bld.add_argument("--main", default="template.tex", help="Main .tex filename (default: template.tex)")
    s_bld.add_argument("--engine", default="pdflatex", choices=["pdflatex", "xelatex", "lualatex"])
    s_bld.add_argument("--no-bibtex", action="store_true", help="Skip bibtex pass")
    s_bld.add_argument("--output", help="Optional path to copy resulting PDF")
    s_bld.add_argument("--clean", action="store_true", help="Clean auxiliary files after build")
    s_bld.set_defaults(func=cmd_build)

    # clean
    s_cln = sub.add_parser("clean", help="Remove auxiliary LaTeX build files")
    s_cln.set_defaults(func=cmd_clean)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
