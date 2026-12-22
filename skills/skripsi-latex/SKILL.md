---
name: skripsi-latex
description: >-
  Full control over the FILKOM UB LaTeX thesis project (`skripsi-latex` using
  `skripsi-filkom.cls`): edits metadata and proposal/final mode in `template.tex`,
  updates `prakata.tex`/`abstrak.tex`/`abstract.tex`, writes or syncs `naskah/bab-01..06`
  into `babs/1-pendahuluan.tex`..`6-penutup.tex` and `lampiran.tex`, manages `referensi.bib`
  and Harvard-Anglia `\citep`/`\citet` citations, renders diagrams into `babs/images/`,
  audits LaTeX/RDMC compliance, and compiles/cleans PDF output via `pdflatex` + `bibtex`.
  Use when the user invokes `/skripsi-latex` or asks to edit, sync, manage, audit, or
  compile their `skripsi-latex` thesis files.
---

# Skripsi LaTeX Controller (`/skripsi-latex`)

Use this skill to fully control the FILKOM UB LaTeX thesis repository (`skripsi-latex/`, powered by `skripsi-filkom.cls`) while strictly enforcing **RDMC (Edisi Penelitian Kuantitatif)** Bab 1–3 rules, **Harvard-Anglia** citations (`natbib` + `referensi.bib`), and **FILKOM UB v3.0** formatting standards.

## Reference & Helper Tool

- **Class & macro reference (read before editing `.tex` files directly):** [skripsi-filkom-cls.md](./references/skripsi-filkom-cls.md)
- **All-in-one Python CLI controller (stdlib-only):** [latex_tool.py](./scripts/latex_tool.py)

All CLI commands automatically locate `skripsi-latex/` (from CWD, `./skripsi-latex`, or `../skripsi-latex`), or accept `--latex-dir <path>`. Resolve `<skill_dir>` to the active `skripsi-latex` directory (Antigravity plugin folder, `${CLAUDE_PLUGIN_ROOT}/skills/skripsi-latex` / `~/.claude/skills/skripsi-latex` in Claude Code, or `~/.codex/skills/skripsi-latex` / `~/.agents/skills/skripsi-latex` in Codex CLI):

```powershell
# Inspect current LaTeX project status, metadata, mode, placeholders, and PDF freshness
python "<skill_dir>/scripts/latex_tool.py" status

# Verify MiKTeX / TeX Live executables and every package required by skripsi-filkom.cls
python "<skill_dir>/scripts/latex_tool.py" doctor

# Audit citations, labels/refs, images, title/abstract word counts, RDMC red flags, and boilerplate
python "<skill_dir>/scripts/latex_tool.py" audit

# Compile PDF (pdflatex -> bibtex -> pdflatex -> pdflatex) and parse log diagnostics
python "<skill_dir>/scripts/latex_tool.py" build

# Clean auxiliary build artifacts (.aux, .log, .bbl, .toc, .lof, .lot, .app, etc.)
python "<skill_dir>/scripts/latex_tool.py" clean
```

## Full-Control Workflows

### 1. Metadata & Proposal / Skripsi Mode (`template.tex`)

Update student info, titles, supervisors, and Kadep block directly or from `profil-mahasiswa.md` + `naskah/bagian-awal.md`:

```powershell
# Sync automatically from workspace profil-mahasiswa.md & naskah/bagian-awal.md
python "<skill_dir>/scripts/latex_tool.py" set-meta --from-profil profil-mahasiswa.md --from-bagian-awal naskah/bagian-awal.md --fix-toc-refname

# Or set specific fields & switch between Proposal (Bab 1-3, no Kadep) and Skripsi Final (Bab 1-6 + Kadep)
python "<skill_dir>/scripts/latex_tool.py" set-meta --title "..." --titleen "..." --nama "..." --nim "..." --mode proposal
python "<skill_dir>/scripts/latex_tool.py" set-meta --kadep "Dr. ..." --nipkadep "NIP ..." --mode skripsi
```

- **Proposal mode (`--mode proposal`):** empties `\kadep{}` / `\nipkadep{}` and comments out `\include{babs/4-hasil.tex}`..`6-penutup.tex`.
- **Skripsi final mode (`--mode skripsi`):** enables all 6 chapters (`babs/1-pendahuluan.tex`..`6-penutup.tex`) and displays the Kadep signature block when `\kadep{...}` is non-empty.
- **Single vs dual supervisor:** leave `\pembimbingdua{}` empty for single supervisor, or fill both `\pembimbingdua` and `\nikpembimbingdua` for dual supervisors.

### 2. Front Matter (`prakata.tex`, `abstrak.tex`, `abstract.tex`)

- Preserve the class header macros (`\newpage`, `\centering{\bfseries\LARGE{...}}`, `\addcontentsline`, `\pnama`, `\ptitle`/`\ptitleen`, `\ppembimbingsatu`, `\ppembimbingdua`).
- Enforce FILKOM UB v3.0 limits: **200–300 words** per abstract, **5–7 keywords**, no citations/tables/figures/formulas inside abstracts.
- Sync via CLI or edit directly:
  ```powershell
  python "<skill_dir>/scripts/latex_tool.py" sync-frontmatter --target abstrak --from-bagian-awal naskah/bagian-awal.md
  python "<skill_dir>/scripts/latex_tool.py" sync-frontmatter --target abstract --from-bagian-awal naskah/bagian-awal.md
  ```

### 3. Writing & Syncing Chapters (`babs/1-pendahuluan.tex` .. `6-penutup.tex`)

Choose either **Markdown-first sync** (syncing `naskah/bab-01..06*.md` -> `babs/*.tex`) or **Direct LaTeX editing**:

```powershell
# Sync one chapter from Markdown (use --dry-run to preview first)
python "<skill_dir>/scripts/latex_tool.py" sync-chapter --chapter 1 --input naskah/bab-01-pendahuluan.md

# Sync metadata, abstracts, and all completed Markdown chapters in one shot
python "<skill_dir>/scripts/latex_tool.py" sync-all --workspace .
```

**Non-Negotiable `skripsi-filkom.cls` & RDMC Rules:**
1. **Preserve Bab 1 numbering header:** `babs/1-pendahuluan.tex` MUST begin with `\newpage`, `\pagenumbering{arabic}`, `\setcounter{page}{1}`, `\setstretch{1.15}` before `\chapter{Pendahuluan}`.
2. **Heading depth cap (3 levels):** `skripsi-filkom.cls` remaps `\chapter` -> `section`, `\section` -> `subsection`, `\subsection` -> `subsubsection`, and `\subsubsection` -> undefined `\subsubsubsection`. **NEVER write `\subsubsection{...}`**—use `\chapter`, `\section`, `\subsection` (and `\paragraph{...}` only if a 4th level is unavoidable).
3. **RDMC Bab 1–3 structure:**
   - Bab 1: `1.1 Latar Belakang` (containing `LB02` scope), `1.2 Rumusan Masalah` (`LB04`), `1.3 Tujuan` (`LB05`), `1.4 Manfaat` (`LB06`), `1.5 Sistematika Pembahasan`. **Remove** the template's `Batasan Masalah` section.
   - Bab 3: Follow `M01`–`M05` + FILKOM sampling/normality checks. **Do NOT include** *Jadwal Penelitian*.
4. **Captions & references:**
   - Tables: `\caption{...}` **above** `\begin{tabular}` (or inside `longtable` with `\endfirsthead` + `(lanjutan)` `\endhead`); cite external sources in the bottom row via `\multicolumn{N}{l}{\footnotesize{Sumber: \citep{key}}}`.
   - Figures: `\caption{...}` **below** `\includegraphics`, stored in `babs/images/`.
   - Always label (`\label{tab:...}`, `\label{fig:...}`, `\label{eq:...}`) and reference explicitly in prose (`Tabel~\ref{tab:...}`, `Gambar~\ref{fig:...}`, `Persamaan~\ref{eq:...}`)—never *"di atas"* or *"di bawah"*.
   - Italicize foreign non-product terms with `\textit{...}` (keep brand/product names upright).
5. **Appendices (`lampiran.tex`):** Use `\myappendix{Judul}` and `\subappendix{Subjudul}` with `\label{appendix:...}`, and reference every appendix in the main text.

### 4. BibTeX & Harvard-Anglia Citations (`referensi.bib`)

`skripsi-filkom.cls` loads `natbib` + `bibentry` with `\bibliographystyle{apalike}` (author–year).
- Parenthetical citation `(Alif, 2013)` -> `\citep{alif2013}`
- Narrative citation `Sommerville (2011)` -> `\citet{sommerville2011}`
- Direct quote with page `(Broughton, 2002, p. 564)` -> `\citep[p.~564]{broughton2002}`
- Multiple citations (sorted chronologically, oldest first) -> `\citep{john2012,ali2013,suhartono2014}`
- Secondary citation -> `(Hardiman, 1999 disitasi dalam \citealt[p.~25]{alfian2004})` (only `alfian2004` goes in `referensi.bib`!)

Manage & verify `referensi.bib` via CLI:
```powershell
python "<skill_dir>/scripts/latex_tool.py" bib list
python "<skill_dir>/scripts/latex_tool.py" bib remove --key Bloggs1950
python "<skill_dir>/scripts/latex_tool.py" bib add --entry-file entry.bib
python "<skill_dir>/scripts/latex_tool.py" bib sync-check --bank bank-referensi.md
```
Never fabricate BibTeX entries, DOIs, or years—mark missing sources with `% [CITATION NEEDED]` / `[CITATION NEEDED]` and verify via `/skripsi-cite`.

### 5. Diagrams & Figures (`babs/images/`)

Render hypothesis models (`M02`), research flowcharts, Mermaid, or Graphviz specs directly into `skripsi-latex/babs/images/` (using the `mmdc` -> `dot` -> pure-Python `Pillow` hierarchy):

```powershell
python "<skill_dir>/scripts/latex_tool.py" render-diagram --spec model-hipotesis.json --name model_hipotesis --caption "Model hipotesis penelitian" --label fig:model-hipotesis
```

The command writes `babs/images/model_hipotesis.png` and prints the ready-to-insert `\begin{figure}[ht]...\end{figure}` block.

### 6. Skripsi Full Mode: Proposal (Bab 1–3) + Data & PDF Jawaban Pertanyaan (Bab 4–6)

When assembling the full thesis (`--mode skripsi`) from an approved **Proposal** plus **collected data & advisor Q&A PDF**:
1. **Bab 1–3 (`babs/1-pendahuluan.tex`–`3-metodologi.tex`):** Migrate directly from the approved Proposal (keeping RDMC structure, Bab 1 Arabic page numbering header, and `referensi.bib` parity).
2. **Bab 4 (`babs/4-hasil.tex`) — Wajib memuat Poin 1–4 Template Dosen:**
   - **Poin 1:** Tabel statistika deskriptif lengkap atas seluruh data yang dikumpulkan (`\begin{table}` / `longtable` dengan `\label{tab:...}`).
   - **Poin 2:** Analisis data yang menjawab setiap rumusan masalah (uji prasyarat/normalitas + uji inferensial sesuai Bab 3).
   - **Poin 3:** Interpretasi hasil analisis sebagai jawaban langsung rumusan masalah.
   - **Poin 4 (Visualisasi Wajib di `babs/images/`):**
     - **Uji beda** -> **Boxplot** perbandingan kelompok yang dibandingkan.
     - **Uji korelasi** -> **Correlation map** (*heatmap*).
     - **Uji pengaruh** -> **Plot model linear/regresi**.
3. **Bab 5 (`babs/5-pembahasan.tex`) — Wajib memuat Poin 5 Template Dosen:**
   - Uraikan **mengapa** hasil Poin 2 dan Poin 3 terjadi berdasarkan **data dan fakta observasi nyata saat eksperimen/pengambilan data** (didukung kajian pustaka Bab 2).
   - **Tolak keras:** opini pribadi peneliti tanpa bukti data/observasi dan **penjelasan sirkular** (sekadar mengulang bahwa hasilnya demikian karena hasil analisis statistiknya menyatakan demikian).
4. **Bab 6 (`babs/6-penutup.tex`):** `Kesimpulan` menjawab langsung rumusan masalah (konsisten dengan Poin 3 Bab 4) dan `Saran` konkret berbasis keterbatasan data/observasi/metode.

### 7. Compiling, Troubleshooting & Stage Gate

1. Run `doctor` if this is the first build on the machine to confirm all required `.sty` packages are installed.
2. Run `audit` before building to catch missing citations, broken `\ref`s, `\subsubsection` errors, missing images, or leftover template boilerplate.
3. Run `build` to execute `pdflatex -> bibtex -> pdflatex -> pdflatex` and inspect parsed errors/warnings and output PDF page count.
4. When operating inside an initialized RDMC workspace (`checklist-tahap.md` / `audit-tahap/`), pair chapter updates with `/skripsi-audit` (`audit-tahap/tahap-XX-*.md`) and stop at the **User Approval Gate** before advancing to the next stage.

## Verification

Before declaring any LaTeX task done:
- Run `latex_tool.py audit` and confirm zero critical errors (no missing BibTeX keys, no broken `\ref`, no missing images, no `\subsubsection`, no leftover template placeholders in edited sections).
- Run `latex_tool.py build` (when LaTeX packages are installed) and verify exit code `0` with updated `template.pdf` (or report exact missing packages from `doctor` if compilation is blocked by missing MiKTeX/TeX Live packages).
