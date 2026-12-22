---
name: skripsi-init
description: >-
  Initializes a persistent, context-preserving workspace structure for quantitative S1
  thesis (skripsi) writing outside chat history (AGENTS.md, profil-mahasiswa.md,
  matakuliah.md, checklist-tahap.md, saran-dosen.md, kontrak-riset.md, bank-referensi.md,
  log-data-hasil.md, naskah/, referensi/, data/, and analisis/). Use ONLY when the user
  explicitly invokes /skripsi-init or asks to initialize/set up the thesis workspace files.
---

# Skripsi Workspace Initializer (`/skripsi-init`)

Use this skill to scaffold a persistent Markdown workspace so that student identity, completed courses, RDMC contracts, lecturer feedback, references, raw/processed datasets, analysis scripts, and statistical results survive across chat sessions.

## Templates to Copy

All templates live in `./resources/`:
- [AGENTS.md](./resources/AGENTS.md) -> `<workspace>/AGENTS.md`
- [CLAUDE.md](./resources/CLAUDE.md) -> `<workspace>/CLAUDE.md`
- [profil-mahasiswa.md](./resources/profil-mahasiswa.md) -> `<workspace>/profil-mahasiswa.md`
- [matakuliah.md](./resources/matakuliah.md) -> `<workspace>/matakuliah.md`
- [checklist-tahap.md](./resources/checklist-tahap.md) -> `<workspace>/checklist-tahap.md`
- [saran-dosen.md](./resources/saran-dosen.md) -> `<workspace>/saran-dosen.md`
- [kontrak-riset.md](./resources/kontrak-riset.md) -> `<workspace>/kontrak-riset.md`
- [bank-referensi.md](./resources/bank-referensi.md) -> `<workspace>/bank-referensi.md`
- [log-data-hasil.md](./resources/log-data-hasil.md) -> `<workspace>/log-data-hasil.md`
- [gitignore.template](./resources/gitignore.template) -> `<workspace>/.gitignore`

## Initialization Steps

1. **Check Existing Files First (Non-Destructive):**
   - Inspect the workspace root before writing. **Never overwrite** existing user files (`AGENTS.md`, `CLAUDE.md`, `profil-mahasiswa.md`, `matakuliah.md`, `saran-dosen.md`, `kontrak-riset.md`, `bank-referensi.md`, etc.) unless the user explicitly asks to reset them.
2. **Create Root Context Files:**
   - Write `AGENTS.md`, `CLAUDE.md`, `profil-mahasiswa.md`, `matakuliah.md`, `checklist-tahap.md`, `saran-dosen.md`, `kontrak-riset.md`, `bank-referensi.md`, `log-data-hasil.md`, and `.gitignore` (from `gitignore.template`, only if missing).
   - If the user already provided biodata or a *Rekap Studi* in the same prompt/session, immediately fill `profil-mahasiswa.md` and extract **only the course list** (`Nama Mata Kuliah` + `(W)/(P)` if present—**no grades/NxK/IPK**) into `matakuliah.md`, then sync summary identity/electives into `AGENTS.md`.
3. **Create `naskah/` Chapter Files:**
   - Create directory `naskah/` with skeleton Markdown files (only if missing), each starting with a non-printing HTML comment version header (`<!-- versi: v0.1 | dibuat: YYYY-MM-DD | diperbarui: YYYY-MM-DD | status: Draf Awal -->`):
     - `naskah/bagian-awal.md` (Judul 10–15 kata, Abstrak ID & EN 200–300 kata, 5–7 Kata Kunci)
     - `naskah/bab-01-pendahuluan.md`
     - `naskah/bab-02-landasan-kepustakaan.md`
     - `naskah/bab-03-metodologi.md`
     - `naskah/bab-04-hasil.md`
     - `naskah/bab-05-pembahasan.md`
     - `naskah/bab-06-penutup.md`
4. **Create `referensi/`, `instrumen/`, `data/`, `analisis/`, `audit-tahap/`, `output/`, and `versi/` Folders:**
   - `referensi/digunakan/README.md` — stores PDFs actively cited in the manuscript (`Status Pakai = DIGUNAKAN`).
   - `referensi/cadangan/README.md` — stores newly downloaded Open Access PDFs, manually downloaded paywalled PDFs, and previously cited (now unused) backup PDFs (`Status Pakai = TIDAK DIGUNAKAN`; never deleted, kept safely for fallback). Use tidy naming (`NamaBelakang_Tahun_KataKunci.pdf`).
   - `instrumen/README.md` — stores `/skripsi-survey` deliverables (cover letter + questionnaire drafts, trifold booklet, Google Form `.gs` script, WhatsApp templates, and instrument blueprint).
   - `data/pra-riset/README.md` — stores preliminary `LB03` evidence (mini pre-survey, early informant notes, baseline logs) separate from main `M04` data.
   - `data/mentah/README.md` — stores unmodified raw main survey/dataset exports (`M04`; ignored by Git by default for respondent privacy).
   - `data/terolah/README.md` — stores cleaned/scored datasets ready for statistical analysis.
   - `analisis/README.md` — stores Python/R/SPSS/JASP scripts and calculation outputs.
   - `analisis/gambar/README.md` — stores Bab 4 statistical charts (`Gambar 4.x`: boxplot, correlation map, regression plot) and diagrams.
   - `audit-tahap/README.md` — stores per-stage RDMC comparison reports (`tahap-01-topik.md` s.d. `tahap-10-plagiasi-docx.md`) mapping exact draft lines (`Lxx–Lyy`) + verbatim evidence quotes before the user approval gate.
   - `output/README.md` — stores the **latest main** rendered `.docx` and PDF deliverables using stable filenames (`Proposal_Skripsi.docx`, `Skripsi_Final.docx`, etc. — do not append version/date suffixes here).
   - `versi/README.md` — stores dated version/milestone snapshots (`<Target>_v<X.Y>_<YYYY-MM-DD>.<ext>`, e.g., `Proposal_v1.0_2027-01-15.docx`, `bab-01_v1.1_2026-12-28.md`) paired with Git commits/tags (`v0.1-praproposal`, `v1.0-proposal`, `v2.0-skripsi`) and the **Riwayat Versi** table in `checklist-tahap.md`.
5. **LaTeX Project Detection (`skripsi-latex/`):**
   - Check if `skripsi-latex/template.tex` (or `template.tex` + `skripsi-filkom.cls` in CWD) exists. If present, note it in `AGENTS.md` and inform the user they can sync metadata, chapters, `referensi.bib`, diagrams, and PDF builds anytime via `/skripsi-latex`.
6. **Plugin Readiness Check (`Scientific Literature`):**
   - Check if `literature-search-openalex`, `paper-finder`, and `citation-checker` are available in the active environment.
   - If **present**: confirm `Scientific Literature` is active and ready to search/download Open Access papers directly into `referensi/`.
   - If **missing in Antigravity**: call `search_marketplace` for `antigravity-plugins-official/plugin/scientific-literature` and prompt the user with `<plugin-card>` to add it (fallback to web search if declined).
   - If running in **Claude Code** or **OpenAI Codex CLI**: skip `search_marketplace` and use built-in web search or direct OpenAlex/CrossRef/arXiv API queries + official `https://doi.org/...` links for paper discovery & downloads.
7. **Prompt User for Biodata & Rekap Studi (Mandatory Final Prompt if Incomplete):**
   - Ask the user to:
     1. Complete their biodata (`Nama`, `NIM`, `Prodi`, dll.) directly in `profil-mahasiswa.md` **or** reply with those details in chat *(defaults to **solo** research; if working as a 2–3+ researcher team on 1 study, also fill the optional **Daftar Tim Peneliti** table in `profil-mahasiswa.md`)*.
     2. Share their **Rekap Studi** (PDF or pasted text) so the agent can populate `matakuliah.md` (**strictly course names only**, plus `W`/`P` if available—no grades or GPA).
   - Once biodata & courses are ready, smoothly point the user to **`/skripsi-topic`** to start discovering or validating their topic (supports blank canvas, existing topic without data, or existing topic + data).

## Verification

After running, list all created/preserved files and confirm:
- `AGENTS.md` uses uppercase `AGENTS.md` (auto-loaded by Antigravity & Codex CLI) and `CLAUDE.md` exists referencing `@AGENTS.md` (auto-loaded by Claude Code).
- `.gitignore`, `profil-mahasiswa.md`, and `matakuliah.md` exist (`matakuliah.md` contains only course entries, no grades/GPA).
- `naskah/`, `referensi/digunakan/`, `referensi/cadangan/`, `instrumen/`, `data/pra-riset/`, `data/mentah/`, `data/terolah/`, `analisis/`, `analisis/gambar/`, `audit-tahap/`, `output/`, and `versi/` exist.
- No existing files were accidentally overwritten.
