---
name: skripsi-polish
description: >-
  Proofreads and polishes S1 thesis drafts for formal Indonesian KBBI style, FILKOM UB v3.0
  formatting conventions (title, abstract, tables, figures, equations, pseudocode, layout),
  and plagiarism/paraphrase risk (<25%). Use when the user invokes /skripsi-polish or asks
  to proofread, fix Indonesian spelling/grammar, or check title/abstract/formatting rules.
---

# Skripsi Language, Title/Abstract & Format Polisher (`/skripsi-polish`)

Use this skill to proofread and polish thesis text against **FILKOM UB v3.0** writing, language, illustration, title/abstract, and anti-plagiarism standards while preserving RDMC precision and formal tone.

## Reference Source

Read sections 3 and 4 before auditing or editing:
- [filkom-companion.md](../research-design-canvas/references/filkom-companion.md)
- [q1-rigor-s1.md](../research-design-canvas/references/q1-rigor-s1.md) (two-part colon title pattern & 5-pillar Q1 abstract)

## Polishing Checklist

1. **Title & Abstract (`3.3.2`, `3.3.6`):**
   - **Title:** Check length (recommended 10–15 words; suggest two-part colon `:` pattern *Konsep/Fenomena: Sudut Mekanisme atau Metode* if long/unclear), clarity of variables/object/goal, and remove math formulas or indexing-hostile symbols.
   - **Abstract (ID & EN):** Check word count (200–300 words), presence of all **5 Q1 pillars** (**Context** -> **Tension/Gap** -> **Method & Sample** -> **Key Results + Effect Magnitude** -> **Implications**), absence of prohibited elements (overlong background, citations, incomplete sentences, unexplained jargon, tables/figures, excessive raw numbers, formulas), and 5–7 keywords ordered by relevance.
2. **Formal Indonesian & Common Errors (`3.7`, `3.6.2`):**
   - Separate prepositions `di`, `ke`, `dari` from following nouns (e.g., `di atas`, not `diatas`), unlike prefixes (`dilakukan`, `kepada`, `daripada`).
   - Italicize foreign/scientific terms not yet absorbed into KBBI (e.g., *software engineering*), **except** product/brand names (e.g., Android, Microsoft stay upright and capitalized).
   - Replace spoken/non-standard words with KBBI standard terms (`nampak` -> `tampak`, `algoritma` -> `algoritme`, `analisa` -> `analisis`, replace `rancang bangun` with `pengembangan`/`perancangan`).
   - Remove hyperbole, exaggeration, and vague wording (RDMC `LR` rule).
   - Replace positional references (*"di atas"*, *"di bawah"*) with explicit labels (`Tabel X.Y`, `Gambar X.Y`).
   - Flag leftover internal repository names, internal API paths, raw source-code filenames, or uncleaned Markdown/HTML artifacts (`**`, `<br>`, `;;`) in prose and tables.
3. **Tables, Figures, Equations, Pseudocode & Layout (`3.6.1`, `3.6.3`–`3.6.4`):**
   - `Tabel X.Y` bold **above** table (no trailing period); `Gambar X.Y` bold **below** figure (no trailing period); every table/figure/appendix referenced in text.
   - Equations right-aligned `(X.Y)` and referenced as `Persamaan X.Y`.
   - Prefer `pseudocode` over long raw source code (if code is necessary: Courier New 9 pt, single-spaced, 2-column table with line numbers).
   - Remind layout specs when asked: A4 HVS 70 mg, margin 4-3-3-3 cm, Calibri (16/14/12 pt), single spacing, no widow/orphan, bottom-center page numbers.
4. **Anti-Plagiarism & Paraphrase Check (`3.6.5`, `7.1`):**
   - Flag passages that look copied verbatim from sources or textbook definitions, and rewrite via genuine paraphrasing with proper Harvard-Anglia citation to keep similarity `< 25%`.
5. **LaTeX Preservation (`skripsi-latex/`):**
   - When polishing `.tex` files (`abstrak.tex`, `abstract.tex`, `prakata.tex`, `babs/*.tex`), use `\textit{...}` for foreign terms, `Tabel~\ref{tab:...}` / `Gambar~\ref{fig:...}` / `Persamaan~\ref{eq:...}` for explicit references, and strictly preserve all LaTeX commands (`\chapter`, `\section`, `\subsection`, `\citep`, `\citet`, `\label`, math `$...$`, and `babs/1-pendahuluan.tex`'s `\pagenumbering{arabic}` header). Never introduce `\subsubsection`.

## Output Format

Provide:
1. Summary of issues found by category.
2. Specific findings list (`Asli` -> `Perbaikan` + brief reason).
3. Clean revised text (if the user provided editable prose).

## Verification

Verify that all technical variables, numbers, citations, and RDMC precision remain unchanged while fixing language and formatting.
