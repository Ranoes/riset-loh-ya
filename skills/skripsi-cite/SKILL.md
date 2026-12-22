---
name: skripsi-cite
description: >-
  Formats, audits, and synchronizes in-text citations and reference lists (Daftar Referensi)
  using the Harvard-Anglia adaptation from Panduan Skripsi FILKOM UB v3.0. Use when the
  user invokes /skripsi-cite or asks to format, check, or fix citations and references.
---

# Skripsi Harvard-Anglia Citation Formatter & Auditor (`/skripsi-cite`)

Use this skill to format, audit, and synchronize in-text citations and `RF: Daftar Referensi` strictly according to the **Harvard-Anglia adaptation** in Panduan Skripsi FILKOM UB v3.0.

## Reference Source

Read the exact citation rules and templates before editing or checking:
- Section `RF` in [canvas-rubric.md](../research-design-canvas/references/canvas-rubric.md)

## Workflow

1. **Audit In-Text Citations:**
   - 1 author: `(Alif, 2013)` or `Sommerville (2011)`.
   - 2–3 authors: list all last names with `dan` or `&`, e.g., `(Rumbaugh, Jacobson, & Booch, 2005)`.
   - 4+ authors: first author + `et al.`, e.g., `(Berndtsson, et al., 2008)`.
   - Multiple citations together: sort **chronologically** (oldest first), separated by `;`, e.g., `(John, 2012; Ali, 2013; Suhartono, 2014)`.
   - Direct quotes / specific pages: require quotation marks and `p.` / `pp.` (`(Broughton, 2002, p. 564)`).
   - Secondary citations: cite both works in text (`(Hardiman, 1999 disitasi dalam Alfian, 2004, p.25)`), but list **only** the actually read source (`Alfian`) in Daftar Referensi.
   - Tables/figures from external sources: add `Sumber: ...` or `Sumber: Diadaptasi dari ...` below the table/figure and include in Daftar Referensi.
2. **Audit & Format Daftar Referensi (`RF`):**
   - Must be a **Daftar Referensi** (only works cited in text), **never** a bibliography of unread works.
   - Sort **alphabetically** by first author's last name, then publication year (`a`, `b` suffixes for same author + same year).
   - Apply Indonesian keywords (`dan`/`&`, `Dalam:`, `Tersedia melalui:`, `Tersedia di:`, `[Diakses ...]`, `[online]`, `[e-journal]`, `[e-book]`). When compiling clean digital/`.docx` manuscripts with clickable URLs/DOIs, omitting trailing `[Diakses <tanggal>]` suffixes is acceptable if preferred by the advisor—keep URL formatting consistent across all entries.
3. **1-to-1 Synchronization, Download Tracking & Integrity Check (`bank-referensi.md` & `referensi/`):**
   - Scan manuscript files (e.g., `naskah/*.md`, `skripsi-latex/babs/*.tex`, or user-supplied text) and local files in `referensi/`, then update `bank-referensi.md`:
     - **Status Pakai:** Mark cited works as `DIGUNAKAN` (with exact chapter/section locations, e.g., `Bab 1, Bab 2 (LR02)`) and uncited/archived works as `TIDAK DIGUNAKAN`. **Only `DIGUNAKAN` entries may appear in the final `Daftar Referensi (RF)`.**
     - **Status Unduh:** Mark works with a local PDF/text in `referensi/` as `SUDAH DIUNDUH` (record path), and missing works as `BELUM DIUNDUH` (record DOI/OpenAlex/URL, or `Perlu Unduh Manual` if behind a paywall/CAPTCHA).
   - Report any in-text citation missing from `RF` and any `RF` entry with `Status Pakai = TIDAK DIGUNAKAN`.
   - Report any factual/evaluative statement lacking a citation as `[CITATION NEEDED]`.
   - **Never fabricate citations, DOIs, URLs, years, or page numbers.** Ask the user for missing bibliographic metadata.
   - **LaTeX (`skripsi-latex/referensi.bib`) Synchronization:** When `skripsi-latex/referensi.bib` is present in the workspace, also keep `.tex` citations (`\citep{key}`, `\citet{key}`, `\citep[p.~XX]{key}`, `\citealt{key}`) and `referensi.bib` 1-to-1 with `DIGUNAKAN` entries in `bank-referensi.md` (use `skripsi-latex/scripts/latex_tool.py bib sync-check --bank bank-referensi.md`, and remove template samples `Bloggs1950` / `anggariawan:2014` once real entries are added).
4. **`Scientific Literature` Plugin Integration (Download & Fact-Check):**
   - Check if `paper-finder`, `citation-checker`, `citation-check-viewer`, and `literature-search-openalex` are available.
   - **If installed:**
     - Use `paper-finder` (`--download_dir "<workspace>/referensi"`) to fetch `BELUM DIUNDUH` open-access papers, then update `Status Unduh` from `referensi/logs.json`.
     - When asked to verify reference metadata or fact-check whether cited PDFs actually support attributed claims, run `citation-checker` + `citation-check-viewer` (while keeping Harvard-Anglia formatting rules from this skill).
   - **If not installed:** call `search_marketplace` for `antigravity-plugins-official/plugin/scientific-literature` and prompt the user with `<plugin-card>` to add it (fallback to `search_web` + manual download into `referensi/` if declined).

## Verification

Before delivering output, verify 1-to-1 parity between in-text citations and `RF`, `DIGUNAKAN`/`TIDAK DIGUNAKAN` and `SUDAH DIUNDUH`/`BELUM DIUNDUH` statuses match `naskah/` and `referensi/`, alphabetical order in `RF`, chronological order in multi-source in-text citations, and zero fabricated sources.
