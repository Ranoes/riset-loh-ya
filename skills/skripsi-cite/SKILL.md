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
3. **1-to-1 Synchronization, Folder Sync (`digunakan/` <-> `cadangan/`) & Integrity Check:**
   - Scan manuscript files (e.g., `naskah/*.md`, `skripsi-latex/babs/*.tex`, or user-supplied text) and local files inside `referensi/digunakan/` and `referensi/cadangan/`, then update `bank-referensi.md`:
     - **Status Pakai & Automatic Folder Relocation (Never Delete PDFs):**
       - **`DIGUNAKAN`:** Mark every work cited in the manuscript as `DIGUNAKAN` (with exact chapter/section locations, e.g., `Bab 1, Bab 2 (LR02)`). If its PDF is still in `referensi/cadangan/`, **move it to `referensi/digunakan/`** and update the `Path` column in `bank-referensi.md`. **Only `DIGUNAKAN` entries may appear in the final `Daftar Referensi (RF)`.**
       - **`TIDAK DIGUNAKAN`:** If a previously used work is **no longer cited** in any manuscript file (e.g., after revisions/deletions), mark it `TIDAK DIGUNAKAN`, remove it from final `Daftar Referensi (RF)`, **never delete its PDF**—move it from `referensi/digunakan/` back into `referensi/cadangan/` for safekeeping, update `bank-referensi.md`, and report the relocated unused references to the user.
     - **Status Unduh:** Mark works with a local PDF/text in `referensi/digunakan/` or `referensi/cadangan/` as `SUDAH DIUNDUH` (record exact path). Mark missing works as `BELUM DIUNDUH` (with DOI/OpenAlex/URL), or **`PERLU UNDUH MANUAL (PAYWALL)`** when auto-download fails due to a paywall or CAPTCHA.
   - Report any in-text citation missing from `RF`, any newly unused `RF` entry moved to `referensi/cadangan/`, and any factual/evaluative statement lacking a citation as `[CITATION NEEDED]`.
   - **Never fabricate citations, DOIs, URLs, years, or page numbers.** Ask the user for missing bibliographic metadata.
   - **LaTeX (`skripsi-latex/referensi.bib`) Synchronization:** When `skripsi-latex/referensi.bib` is present in the workspace, also keep `.tex` citations (`\citep{key}`, `\citet{key}`, `\citep[p.~XX]{key}`, `\citealt{key}`) and `referensi.bib` 1-to-1 with `DIGUNAKAN` entries in `bank-referensi.md` (use `skripsi-latex/scripts/latex_tool.py bib sync-check --bank bank-referensi.md`, and remove template samples `Bloggs1950` / `anggariawan:2014` once real entries are added).
4. **`Scientific Literature` Plugin Integration (Search, Auto-Download, Paywall DOI & Fact-Check):**
   - Check if `paper-finder`, `citation-checker`, `citation-check-viewer`, `literature-search-openalex`, `literature-search-arxiv`, and `literature-search-europepmc` are available.
   - **If installed:**
     - **Search:** Locate relevant papers (prioritizing reputable/Q1 venues, last 5 years + foundational classics) via `literature-search-openalex` / `arxiv` / `europepmc`, and log candidates into `bank-referensi.md` with initial `Status Pakai = TIDAK DIGUNAKAN`.
     - **Auto-Download Open Access:** Use `paper-finder` (`--download_dir "<workspace>/referensi/cadangan"`) to download `BELUM DIUNDUH` open-access PDFs with tidy names (`NamaBelakang_Tahun_KataKunci.pdf`), then update `Status Unduh = SUDAH DIUNDUH` from `referensi/cadangan/logs.json`. *(New downloads always land in `referensi/cadangan/` until actually cited in the manuscript, then move to `referensi/digunakan/` during Step 3 sync.)*
     - **Paywall / CAPTCHA Protocol (Zero Bypass):** Never bypass paywalls or CAPTCHAs. When a paper cannot be downloaded automatically, set `Status Unduh = PERLU UNDUH MANUAL (PAYWALL)` in `bank-referensi.md` and present a concise list to the user containing: `REF-ID`, short citation, **official DOI link (`https://doi.org/...`)**, and suggested save path (`referensi/cadangan/NamaBelakang_Tahun_KataKunci.pdf`) so the user can download legally via institutional/library access. Once placed there, detect it on the next sync and mark `SUDAH DIUNDUH`.
     - **Fact-Check:** When asked to verify reference metadata or whether cited PDFs support attributed claims, run `citation-checker` + `citation-check-viewer` (keeping Harvard-Anglia formatting rules from this skill).
   - **If not installed (Antigravity):** call `search_marketplace` for `antigravity-plugins-official/plugin/scientific-literature` and prompt the user with `<plugin-card>` to add it (fallback to web search + presenting official DOI links for manual download into `referensi/cadangan/` if declined).
   - **On Claude Code or OpenAI Codex CLI:** skip `search_marketplace` and verify bibliography metadata / locate Open Access PDFs via built-in web search/fetch or OpenAlex/CrossRef/arXiv REST APIs, downloading Open Access PDFs into `referensi/cadangan/` and presenting official `https://doi.org/...` links whenever paywalled (never bypass paywalls/CAPTCHAs).

## Verification

Before delivering output, verify 1-to-1 parity between in-text citations and `RF`, `DIGUNAKAN` PDFs sit in `referensi/digunakan/` while `TIDAK DIGUNAKAN` backup PDFs sit in `referensi/cadangan/` (none deleted), any paywalled/failed downloads list their official DOI links for manual retrieval, alphabetical order in `RF`, chronological order in multi-source in-text citations, and zero fabricated sources.
