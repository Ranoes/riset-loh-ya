---
name: skripsi-survey
description: >-
  Generates field-research respondent instruments and demo outreach packets derived from
  kontrak-riset.md and naskah/bab-01.md: a strict 2-page black-and-white Calibri cover
  letter + construct-blind Likert questionnaire (.docx), a 1-sheet A4 Landscape trifold
  demo booklet (.docx), a Google Apps Script (.gs) Form builder with demo-involvement
  control items and optional email, and neutral WhatsApp distribution templates. Use when
  the user invokes /skripsi-survey or asks to prepare respondent letters, printed/digital
  questionnaires, demo booklets, or respondent outreach messages.
---

# Skripsi Field Survey & Respondent Packet (`/skripsi-survey`)

Use this skill during field data collection (`Tahap 5` / pra-survei) to translate locked academic constructs (`kontrak-riset.md`, `profil-mahasiswa.md`, `naskah/bab-01.md`) into clear, non-jargon respondent deliverables.

## Core Principles (Non-Negotiable)

1. **Zero Jargon & Construct-Blind Questionnaire:**
   - Replace internal backend codenames (`RAG`, `vector DB`, repository names, endpoint paths) with neutral, user-facing terms understood by respondents (e.g., *Sistem Pembuat Bahan Ajar AI*).
   - Never expose construct codes (`Eff1`, `Trust2`, `M01`) or statistical hypothesis labels on respondent-facing items; number items sequentially (`1..N`).
   - Rewrite organization/partner benefits into non-technical, operational impact language.
2. **Dynamic Scope & Confounding Control:**
   - Keep printed sheets aligned with actual fieldwork access; if respondents differ in demo/trial exposure (e.g., full trial vs observation vs partial), add a **Bentuk Keterlibatan Demo/Uji Coba** control item in `Profil Responden` (usable for subgroup/sensitivity checks in `M04-02`).
3. **Optional Respondent Email:**
   - Mark any follow-up email field as optional (`setRequired(false)`) with a concise non-intrusive description (`Tidak wajib`) unless longitudinal follow-up is strictly required.
4. **Anti-CMB Procedural Controls & *Attention Check*:**
   - Separate independent-variable (IV) and dependent-variable (DV) items into distinct sections/blocks with neutral transition prompts to reduce *Common Method Bias* (CMB).
   - State anonymity and non-evaluative framing explicitly (*no right/wrong answers*; responses aggregated).
   - Include **1–2 neutral *attention-check* items** (e.g., instructing respondents to select a specific scale point) to screen out *straight-lining* or random responses during cleaning; record any excluded responses and reasons in `log-data-hasil.md`.

## Included Scripts & Resources

- **2-Page Respondent Cover Letter + Instrument Builder:** [build_survey_docx.py](./scripts/build_survey_docx.py)
  - Page 1: Institution Header, Research Title, **A. Tujuan Penelitian**, **B. Manfaat Penelitian**, **C. Profil Responden** table, and **D. Profil Peneliti** 5-row table (`Nama`, `NIM`, `Program Studi`, `Fakultas / Universitas`, `Surel Akademik` — supports solo or multi-researcher packets).
  - Page 2: Neutral usage scenario + 5-point Likert table (`[ ] 1` .. `[ ] 5`).
  - Example payload: [payload-survey-example.json](./resources/payload-survey-example.json)
- **1-Sheet A4 Landscape Trifold Booklet Builder:** [build_booklet_docx.py](./scripts/build_booklet_docx.py)
  - Produces a 2-page duplex A4 Landscape 3-column sheet (6 panels total: Page 1 Outer Cover/Back/Flap; Page 2 Inner Workflow/Features/Ethics & Quick-Scan).
  - Example payload: [payload-booklet-example.json](./resources/payload-booklet-example.json)
- **Google Form Script Template:** [google-form-template.gs](./resources/google-form-template.gs)
  - Ready-to-run `FormApp.create(...)` template featuring respondent consent note, control variables (experience + demo-involvement), sequential non-jargon Likert rows, optional feedback/email, and reduced-jargon description links.
- **WhatsApp Distribution Templates:** [wa-templates.md](./resources/wa-templates.md)
  - Separate messages for (a) site gatekeeper / coordinator and (b) forwardable respondent broadcast.

## Workflow

1. **Extract Locked Context:** Read `profil-mahasiswa.md`, `kontrak-riset.md`, and `naskah/bab-01.md` (if available). Verify every variable & questionnaire item maps 1-to-1 to `M01`–`M03`, while rewriting item wording into everyday domain language.
2. **Optional Reference Links (`gdrive`):** If the user wants hyperlinks inside the Google Form description (e.g., to the trifold PDF booklet or public reference standard overview), use the `gdrive` plugin/skill if installed to upload/share the PDFs first (or in Claude Code / Codex CLI, or if `gdrive` is unavailable, ask the user to upload the PDF manually and share the URL).
3. **Prepare JSON Payloads & Build `.docx`:**
   ```powershell
   python "<skill_dir>/scripts/build_survey_docx.py" --input <survey_payload.json> --output output/Surat_dan_Kuesioner_Responden.docx
   python "<skill_dir>/scripts/build_booklet_docx.py" --input <booklet_payload.json> --output output/Booklet_Demo_Lipat_1Lembar.docx
   ```
4. **Generate Form & WA Packet:** Populate `google-form-template.gs` (save into `instrumen/`, or `analisis/` if `instrumen/` does not exist) and provide ready-to-copy WA messages adapted from `wa-templates.md`.
5. **Verify Output Page Count:** On Windows with Word installed, confirm PDF export or print preview yields **exactly 2 pages** for both `.docx` deliverables before sharing or printing.
