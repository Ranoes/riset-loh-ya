---
name: skripsi-docx
description: >-
  Generates formatted .docx files for Praproposal (SA2-01A), Proposal Skripsi, Final
  Skripsi, and filled Research Design Model Canvas (RDMC v2) directly from the official
  FILKOM UB v3.0 and RDMC templates, enforcing RDMC Bab 1-3 rules, Harvard-Anglia
  references, and FILKOM Bab 4-6 structure. Use when the user invokes /skripsi-docx or
  asks to export, build, or render .docx files for praproposal, proposal, skripsi, or RDMC.
---

# Skripsi Official `.docx` Generator (`/skripsi-docx`)

Use this skill to compile workspace research files (`profil-mahasiswa.md`, `kontrak-riset.md`, `bank-referensi.md`, `log-data-hasil.md`, `naskah/*.md`) or user-provided drafts into ready-to-submit **`.docx`** files built directly on top of the official templates in the workspace.

## Templates & OOP Builder Architecture

- CLI entrypoint: [build_docx.py](./scripts/build_docx.py) (registry `BUILDERS` memanggil class builder sesuai `doc_type`)
- OOP builders per template (`builders/`):
  - [base.py](./scripts/builders/base.py) (`BaseDocxBuilder` & `AcademicTemplateBuilder`)
  - [omml.py](./scripts/builders/omml.py) (`latex_to_omml_element`: Office XSLT + konverter pure-Python MathML -> `<m:oMath>` untuk persamaan Word native)
  - [diagram.py](./scripts/builders/diagram.py) (`DiagramRenderer`: hierarki `mmdc` -> `dot` -> fallback `Pillow`)
  - [chart.py](./scripts/builders/chart.py) (`ChartRenderer`: `matplotlib` deterministik 300 DPI dengan tema akademik tunggal & PRNG seed tetap)
  - [render_chart.py](./scripts/render_chart.py) (CLI standalone untuk membuat grafik Bab 4 ke `analisis/gambar/` atau `babs/images/`, termasuk snippet `--latex`)
  - [praproposal.py](./scripts/builders/praproposal.py) (`PraproposalBuilder`)
  - [proposal.py](./scripts/builders/proposal.py) (`ProposalBuilder`)
  - [skripsi.py](./scripts/builders/skripsi.py) (`SkripsiBuilder`)
  - [rdmc.py](./scripts/builders/rdmc.py) (`RdmcBuilder`)
- JSON payload schema example: [payload-example.json](./resources/payload-example.json)
- Python requirements: [requirements.txt](./requirements.txt) (`python-docx`, `lxml`, `Pillow`, `latex2mathml`, `matplotlib`)
- Official templates bundled in `./resources/templates/` (overridden if matching filenames exist in the active workspace CWD or `--template`):
  - `Research Design Model Canvas v2.docx` -> output e.g. `output/RDMC_Filled.docx`
  - `template_SA2-01A.odt` *(logo/layout reference)* -> output `output/SA2-01A_Praproposal.docx`
  - `Template-ProposalSkripsi-v3.0.docx` -> output e.g. `output/Proposal_Skripsi.docx`
  - `Template-Skripsi-v3.0.docx` -> output e.g. `output/Skripsi_Final.docx`

## Strict Sync Rules Enforced During `.docx` Build

1. **Bab 1–3 follow RDMC strictly:**
   - **Rumusan Masalah**, **Masalah & Urgensi**, **Urutan & Posisi Bab 1** (`1.1 Latar Belakang` [with `LB02` scope inside] -> `1.2 Rumusan Masalah` [`LB04`] -> `1.3 Tujuan` [`LB05`] -> `1.4 Manfaat` [`LB06`] -> `1.5 Sistematika Pembahasan`, omitting separate `Batasan Masalah`), **Kajian Penelitian Terdahulu** (mandatory `LR01`–`LR06` gap synthesis), and **Komponen Wajib Metodologi** (`M01`–`M05` score categories, $H_0$/$H_a$, instruments, repeatable + confounding, inferential tests) all follow RDMC.
   - **No Jadwal Penelitian** is added to Bab 3.
2. **Gaya Sitasi & Daftar Referensi (`RF`):** Follow **adaptasi Harvard-Anglia (FILKOM UB v3.0)**—alphabetical, cited-only (`DIGUNAKAN` entries only), replacing the IEEE sample list even inside `rdmc.docx`.
3. **Bab 4–6 (`skripsi` mode):** Follow FILKOM UB v3.0 (`BAB 4 HASIL`, `BAB 5 PEMBAHASAN`, `BAB 6 PENUTUP`) grounded strictly in `log-data-hasil.md` and Bab 1–3 RDMC.
4. **Praproposal (`SA2-01A`) limits:** Automatically warns if `Latar Belakang` > 500 words, `Landasan Kepustakaan` > 250 words, or `Metode` > 250 words, and strips the leftover sample comment from `template_SA2-01A.odt`.

## Workflow

1. **Gather & Validate Content:**
   - Read available workspace files (`profil-mahasiswa.md`, `kontrak-riset.md`, `bank-referensi.md`, `log-data-hasil.md`, `naskah/*.md`).
   - Run `/skripsi-audit` and `/skripsi-cite` checks mentally or explicitly if any RDMC/Harvard-Anglia gaps remain before rendering.
2. **Prepare JSON Payload:**
   - Read [payload-example.json](./resources/payload-example.json) and write a JSON file (e.g., to scratch directory or `output/payload.json`) mapping all sections for the requested `doc_type` (`praproposal`, `proposal`, `skripsi`, or `rdmc`).
   - Support structured blocks in section arrays: strings (paragraphs with `*italic*` only for foreign terms/titles—stray `**bold**` in prose is automatically stripped to match FILKOM template rules; inline `$...$`/`$$...$$` rendered to native Word OMML equations; `[label](url)` and bare `https://...` rendered as clickable `<w:hyperlink>` runs), `numbered_list` & `alphabet_list` (automatic `<w:startOverride w:val="1">` reset per list block), `bullet_list`, `table` (`caption` above using `Caption`, `headers` using `Table Column Title` + `w:tblHeader` repeat across pages, `rows` using `Table Content` + `w:cantSplit`, optional `col_widths_cm`, optional `source` using `Sub Caption`), `figure` (`path`, `width_cm`, `caption` below, optional `source`), `chart` (`kind`: `boxplot` | `correlation_heatmap` | `regression` | `bar` | `histogram` | `likert`, rendered deterministically via `matplotlib` with immutable `ACADEMIC_THEME`, fixed `seed=42`, sorted labels unless `order` is provided, and 300 DPI PNG metadata stripped of timestamps), `diagram` (`kind`: `hypothesis_model` | `flowchart` | `mermaid` | `dot`, rendered hierarchically via `mmdc` -> `dot` -> pure-Python `Pillow`), and `equation` (`text`, `number`, native Word `<m:oMath>`). Supports chapters (`Heading 1`) -> sections (`Heading 2`) -> subsections (`Heading 3`) -> subsubsections (`Heading 4`) plus `lampiran` with `sections`/`subsections` (automatic non-chapter caption numbering `Tabel/Gambar L1.x` so `STYLEREF 1 \s` never errors).
3. **Run Builder Script:**
   Ensure dependencies are installed (`pip install -r "<skill_dir>/requirements.txt"`), then run using the resolved directory of this skill (`<skill_dir>`: the active `skripsi-docx` folder inside an installed Antigravity plugin, `${CLAUDE_PLUGIN_ROOT}/skills/skripsi-docx` / `~/.claude/skills/skripsi-docx` in Claude Code, or `~/.codex/skills/skripsi-docx` / `~/.agents/skills/skripsi-docx` in Codex CLI):
   ```powershell
   python "<skill_dir>/scripts/build_docx.py" <praproposal|proposal|skripsi|rdmc> --input <payload.json> --output <output.docx> [--update-fields]
   ```
   *(Optional `--update-fields` invokes Windows Microsoft Word COM via `pywin32` or PowerShell fallback to auto-refresh Daftar Isi / Daftar Tabel / Daftar Gambar immediately after build; cached TOC field separators are already localized to `;`/`,` according to the host OS.)*
4. **Verify Output:**
   - Check command exit code `0` and any word-count warnings (for `praproposal`).
   - Run a quick Python `docx.Document(<output.docx>)` check confirming non-empty paragraphs/tables, presence of `DAFTAR REFERENSI` / expected chapter headings, clickable hyperlinks / OMML equations when expected, and zero leftover template instructional text (`Subbab Dua Satu`, `Ranoes Cops`, IEEE sample references) or literal HTML/Markdown leaks (`<br>`, `;;`, leftover `**`).
   - If `--update-fields` was not used, remind the user to open in Microsoft Word and press `Ctrl+A` then `F9` to refresh page numbers in Daftar Isi / Daftar Tabel / Daftar Gambar.
