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
- [profil-mahasiswa.md](./resources/profil-mahasiswa.md) -> `<workspace>/profil-mahasiswa.md`
- [matakuliah.md](./resources/matakuliah.md) -> `<workspace>/matakuliah.md`
- [checklist-tahap.md](./resources/checklist-tahap.md) -> `<workspace>/checklist-tahap.md`
- [saran-dosen.md](./resources/saran-dosen.md) -> `<workspace>/saran-dosen.md`
- [kontrak-riset.md](./resources/kontrak-riset.md) -> `<workspace>/kontrak-riset.md`
- [bank-referensi.md](./resources/bank-referensi.md) -> `<workspace>/bank-referensi.md`
- [log-data-hasil.md](./resources/log-data-hasil.md) -> `<workspace>/log-data-hasil.md`

## Initialization Steps

1. **Check Existing Files First (Non-Destructive):**
   - Inspect the workspace root before writing. **Never overwrite** existing user files (`AGENTS.md`, `profil-mahasiswa.md`, `matakuliah.md`, `saran-dosen.md`, `kontrak-riset.md`, `bank-referensi.md`, etc.) unless the user explicitly asks to reset them.
2. **Create Root Context Files:**
   - Write `AGENTS.md`, `profil-mahasiswa.md`, `matakuliah.md`, `checklist-tahap.md`, `saran-dosen.md`, `kontrak-riset.md`, `bank-referensi.md`, and `log-data-hasil.md` from `./resources/`.
   - If the user already provided biodata or a *Rekap Studi* in the same prompt/session, immediately fill `profil-mahasiswa.md` and extract **only the course list** (`Nama Mata Kuliah` + `(W)/(P)` if present—**no grades/NxK/IPK**) into `matakuliah.md`, then sync summary identity/electives into `AGENTS.md`.
3. **Create `naskah/` Chapter Files:**
   - Create directory `naskah/` with skeleton Markdown files (only if missing):
     - `naskah/bagian-awal.md` (Judul 10–15 kata, Abstrak ID & EN 200–300 kata, 5–7 Kata Kunci)
     - `naskah/bab-01-pendahuluan.md`
     - `naskah/bab-02-landasan-kepustakaan.md`
     - `naskah/bab-03-metodologi.md`
     - `naskah/bab-04-hasil.md`
     - `naskah/bab-05-pembahasan.md`
     - `naskah/bab-06-penutup.md`
4. **Create `referensi/`, `data/`, `analisis/`, and `audit-tahap/` Folders:**
   - `referensi/README.md` — explains local PDF naming (`NamaBelakang_Tahun_KataKunci.pdf` or `paper-finder` output) and manual storage for paywalled papers.
   - `data/mentah/README.md` — stores unmodified raw survey/dataset exports.
   - `data/terolah/README.md` — stores cleaned/scored datasets ready for analysis.
   - `analisis/README.md` — stores Python/R/SPSS/JASP scripts, calculation outputs, and `gambar/` charts (`Gambar 4.x`) for Bab 4.
   - `audit-tahap/README.md` — stores per-stage RDMC comparison reports (`tahap-01-topik.md` s.d. `tahap-10-plagiasi-docx.md`) mapping exact draft lines (`Lxx–Lyy`) + verbatim evidence quotes before the user approval gate.
5. **LaTeX Project Detection (`skripsi-latex/`):**
   - Check if `skripsi-latex/template.tex` (or `template.tex` + `skripsi-filkom.cls` in CWD) exists. If present, note it in `AGENTS.md` and inform the user they can sync metadata, chapters, `referensi.bib`, diagrams, and PDF builds anytime via `/skripsi-latex`.
6. **Plugin Readiness Check (`Scientific Literature`):**
   - Check if `literature-search-openalex`, `paper-finder`, and `citation-checker` are available in the active environment.
   - If **present**: confirm `Scientific Literature` is active and ready to search/download Open Access papers directly into `referensi/`.
   - If **missing**: call `search_marketplace` for `antigravity-plugins-official/plugin/scientific-literature` and prompt the user with `<plugin-card>` to add it (fallback to `search_web` if declined).
7. **Prompt User for Biodata & Rekap Studi (Mandatory Final Prompt if Incomplete):**
   - Ask the user to:
     1. Complete their biodata (`Nama`, `NIM`, `Prodi`, dll.) directly in `profil-mahasiswa.md` **or** reply with those details in chat.
     2. Share their **Rekap Studi** (PDF or pasted text) so the agent can populate `matakuliah.md` (**strictly course names only**, plus `W`/`P` if available—no grades or GPA).

## Verification

After running, list all created/preserved files and confirm:
- `AGENTS.md` uses uppercase `AGENTS.md` (auto-loaded by Antigravity on every new chat).
- `profil-mahasiswa.md` and `matakuliah.md` exist (`matakuliah.md` contains only course entries, no grades/GPA).
- `naskah/`, `referensi/`, `data/mentah/`, `data/terolah/`, `analisis/`, and `audit-tahap/` exist.
- No existing files were accidentally overwritten.
