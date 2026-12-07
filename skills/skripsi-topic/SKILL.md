---
name: skripsi-topic
description: >-
  Discovers, filters, and validates quantitative S1 thesis (skripsi) topics, variables, and
  measurement instruments for FILKOM UB Nonimplementatif-Analitik tracks while strictly
  enforcing RDMC problem-to-variable rules. Use when the user invokes /skripsi-topic or asks
  to brainstorm, select, or validate thesis topics, electives alignment, or research variables.
---

# Skripsi Topic & Variable Designer (`/skripsi-topic`)

Use this skill to help the user find, narrow, or validate a quantitative thesis topic that satisfies **both** RDMC logic (`LB02`–`LB04`) and FILKOM UB Nonimplementatif-Analitik sufficiency criteria—without overriding any RDMC invariant.

## Reference Sources

Read as needed before proposing or validating topics:
- RDMC rules (`LB02`–`LB04`, `M01`): [canvas-rubric.md](../research-design-canvas/references/canvas-rubric.md)
- FILKOM field thresholds & uniqueness checks: [filkom-companion.md](../research-design-canvas/references/filkom-companion.md)

## Workflow

1. **Gather Inputs (Ask only what is missing):**
   - Program studi & bidang skripsi target (e.g., Prodi SI: `PSI`, `MDI`, `GI`, `TKMSI`; or `KC`, `RPL`, `MGM`, `KBJ`, `RPC`, `RSK`, `ITI`, `IK`).
   - Completed/relevant elective courses (*mata kuliah pilihan*) or domain/case-study interests.
   - Any candidate topic, dataset, or phenomenon the user already has in mind.
2. **Screen Compatibility & Uniqueness:**
   - Read `AGENTS.md`, `profil-mahasiswa.md`, `matakuliah.md`, and `saran-dosen.md` if present in the workspace to respect existing profile, completed courses/electives, and lecturer guidance.
   - Ensure the topic fits **Nonimplementatif-Analitik (Kuantitatif)** (or clearly flag if the user's idea is actually Implementatif/SDLC or qualitative, explaining why RDMC does not apply).
   - Check prior literature to verify novelty (no *perulangan mutlak*: differs in method, data, or testing mechanism):
     - If `literature-search-openalex` / `literature-search-arxiv` are available, use them to locate real baseline studies and candidate instruments (and optionally download PDFs into `referensi/` via `paper-finder`, logging them in `bank-referensi.md` with `TIDAK DIGUNAKAN` + `SUDAH DIUNDUH`/`BELUM DIUNDUH`).
     - If `Scientific Literature` is not installed, prompt the user via `search_marketplace` for `antigravity-plugins-official/plugin/scientific-literature` (or fallback to `search_web`).
   - Check FILKOM **kelayakan & kecukupan**:
     - Supported by at least 1 relevant elective course.
     - Meets field-specific minimums (e.g., `PSI` >= 3 variables + instrument validity/reliability; `MDI` 5-year-recent variables + multi-level user sample + normality test).
     - If `TKMSI`, explicitly frame as **analitik berhipotesis** (not purely descriptive).
3. **Derive RDMC-Compliant Problem -> Variables -> Instruments:**
   - Lock **Scope (`LB02`)** first.
   - Define measurable **Research Problem (`LB03`)** from evidence inside `LB02` (never justify urgency with *"belum diteliti"*).
   - Derive **Independent & Dependent Variables (`LB04` / `CLB04-05`)** logically from the problem—never from a questionnaire.
   - Pair every variable with a concrete **Measurement Instrument (`CLB04-06`)** and score category (`Single-item`, `Summed`, or `Net/difference`).
   - Draft candidate **Quantitative Research Questions (`CLB04-01`)** avoiding qualitative *"Bagaimana..."*, boolean *"Apakah..."*, *"Seberapa efektif..."*, or engineering *"Bagaimana membangun..."*.
   - Draft a compliant **Title** (10–15 words, no math formulas/symbols).

## Verification & Tahap 1 Gate

Before finalizing, confirm:
- No variable originates from a questionnaire instead of the problem.
- Every proposed question shows IV, DV, and relationship (difference, effect, or correlation).
- No RDMC rule is relaxed to fit a FILKOM example.
- **If working inside an initialized workspace:** record the topic/scope/variable/instrument justification against `LB02`–`LB04` + FILKOM field indicators into `audit-tahap/tahap-01-topik.md` and **ask for explicit user approval (ACC)** before moving to Tahap 2 (Bab 1).
