---
name: research-design-canvas
description: >-
  Guides drafting, reviewing, and validating quantitative undergraduate thesis (skripsi S1)
  and research proposals using the Research Design Model Canvas (Edisi Penelitian Kuantitatif).
  Use when the user asks to design, draft, structure, audit, or revise a quantitative research
  background (LB01-LB06), literature review (LR01-LR06), methodology (M01-M05), hypotheses,
  variables, or Harvard-Anglia references against the canvas checklist.
---

# Research Design Model Canvas (Edisi Penelitian Kuantitatif)

Use this skill to help the user draft, audit, or refine a quantitative research design (such as an S1 thesis / *skripsi*) strictly following the **Research Design Model Canvas** framework and its cross-section traceability checks.

## Reference Files

- **Full rubric, definitions, examples, and checklist codes:** Read [canvas-rubric.md](./references/canvas-rubric.md) before drafting or auditing specific sections.
- **Additive FILKOM UB v3.0 companion rules (non-overriding):** Read [filkom-companion.md](./references/filkom-companion.md) when mapping the research to FILKOM UB nonimplementatif-analitik field sufficiency indicators, sampling/normality prerequisites, title/abstract rules, formal Indonesian style, or full thesis chapter export (excluding schedule/admin SOPs).
- **Additive Q1-Rigor, S1-Feasible standards (non-overriding):** Read [q1-rigor-s1.md](./references/q1-rigor-s1.md) for the 4 Q1 *research gap* patterns, *concept-centric* synthesis, modern validity metrics (AVE/CR/HTMT/CMB), *effect size* reporting, *boundary conditions*, *threats to validity*, and 5-pillar abstracts—kept strictly feasible for S1 scope.
- **Blank fillable worksheet:** Copy [canvas-worksheet.md](./resources/canvas-worksheet.md) into the user's project when starting a new research document.

## Companion Sub-Skills (`skripsi-*`)

Standalone focused skills sharing these references can also be invoked directly by the user via `/...`:
- `skripsi-init` ([SKILL.md](../skripsi-init/SKILL.md)) — Initialize persistent thesis workspace (`AGENTS.md`, `profil-mahasiswa.md`, `matakuliah.md`, `checklist-tahap.md`, `saran-dosen.md`, `kontrak-riset.md`, `bank-referensi.md`, `log-data-hasil.md`, `naskah/`, `referensi/`, `data/`, `analisis/`).
- `skripsi-topic` ([SKILL.md](../skripsi-topic/SKILL.md)) — Topic discovery & RDMC problem->variable->instrument validation.
- `skripsi-audit` ([SKILL.md](../skripsi-audit/SKILL.md)) — Strict item-by-item RDMC + FILKOM checklist audit.
- `skripsi-cite` ([SKILL.md](../skripsi-cite/SKILL.md)) — Harvard-Anglia citation formatting & 1-to-1 `RF` sync.
- `skripsi-polish` ([SKILL.md](../skripsi-polish/SKILL.md)) — KBBI formal style, title/abstract, illustration & anti-plagiarism polish.
- `skripsi-humanize` ([SKILL.md](../skripsi-humanize/SKILL.md)) — Remove AI writing patterns for natural academic Indonesian prose.
- `skripsi-paraphrase` ([SKILL.md](../skripsi-paraphrase/SKILL.md)) — Deep idea-level paraphrasing & synthesis with Harvard-Anglia citations (<25% similarity).
- `skripsi-export` ([SKILL.md](../skripsi-export/SKILL.md)) — RDMC-to-thesis chapters conversion (Bab 1–6, no schedule).
- `skripsi-docx` ([SKILL.md](../skripsi-docx/SKILL.md)) — Generate `.docx` files from official templates (`praproposal` SA2-01A, `proposal` v3.0, `skripsi` v3.0, `rdmc` v2) synced with RDMC + Harvard-Anglia.
- `skripsi-latex` ([SKILL.md](../skripsi-latex/SKILL.md)) — Full control over the FILKOM UB `skripsi-latex` project (`template.tex`, front matter, `babs/1..6*.tex`, `referensi.bib`, `babs/images/`, audit, and `pdflatex`+`bibtex` build).
- `skripsi-survey` ([SKILL.md](../skripsi-survey/SKILL.md)) — Field-research respondent packet (2-page cover letter + Likert questionnaire, A4 landscape trifold booklet, Google Form `.gs`, and WhatsApp outreach templates).
- `skripsi-help` ([SKILL.md](../skripsi-help/SKILL.md)) — One-shot quick reference for commands, codes, and red flags.

## Persistent Context & `Scientific Literature` Plugin Integration

1. **Workspace Context Files (Read/Update When Present):**
   - If `checklist-tahap.md`, `saran-dosen.md`, `kontrak-riset.md`, `bank-referensi.md`, or `log-data-hasil.md` exist in the workspace, read relevant files first so locked variables, lecturer decisions, and statistical numbers stay consistent across sessions, and update progress/statuses after completing work.
2. **Literature Search & Download (`Scientific Literature` Plugin):**
   - Check if `literature-search-openalex`, `literature-search-arxiv`, `paper-finder`, and `paper-processing` are available.
   - **If available:** use `literature-search-openalex` / `literature-search-arxiv` to search prior studies (`LR`), `paper-finder` to download open-access PDFs into `referensi/`, and `paper-processing` (or file-reading tools) to extract synthesis into `bank-referensi.md`.
   - **If not installed (Antigravity):** call `search_marketplace` for `antigravity-plugins-official/plugin/scientific-literature` and prompt the user with `<plugin-card>` to add it before running literature search/downloads (fallback to web search if the user declines).
   - **On Claude Code or OpenAI Codex CLI:** skip `search_marketplace` and use built-in web search/fetch or query OpenAlex/CrossRef/arXiv APIs directly via Python/`curl`, downloading open-access PDFs into `referensi/cadangan/` and listing official DOI links when paywalled.
   - Track every reference in `bank-referensi.md` with both usage status (`DIGUNAKAN` / `TIDAK DIGUNAKAN`) and download status (`SUDAH DIUNDUH` / `BELUM DIUNDUH`).

## Modes of Operation

Determine which mode fits the user's request:

1. **Drafting from scratch (Interactive / Step-by-step with Mandatory Stage Gates):**
   - Advance strictly one stage at a time (`Tahap 1 Topik` -> `Tahap 2 Bab 1` -> `Tahap 3 Bab 2` -> `Tahap 4 Bab 3` -> `Tahap 5–10`). Do not jump ahead to methodology before the scope (`LB02`), measurable problem (`LB03`), and variables/research questions (`LB04`) are locked.
   - Ask targeted questions if the user has not specified the domain/scope, measurable phenomenon, independent/dependent variables, or measurement instruments.
   - **Stage Gate & Trace File:** When a stage finishes in an initialized workspace, save the **RDMC vs Draft line-by-line evidence comparison** into `audit-tahap/tahap-XX-*.md` (via `/skripsi-audit` format) and **wait for explicit user approval (ACC)** before starting the next stage.
2. **Auditing / Reviewing an existing draft:**
   - Read [canvas-rubric.md](./references/canvas-rubric.md) and evaluate the user's text item-by-item against every relevant checklist code (`CLB*`, `CLR*`, `M*`).
   - Output a clear pass/fail (`[x]` / `[ ]`) status per code, quote or cite the supporting sentence (or explain the exact gap), and provide concrete rewrites for failing items.
3. **Initializing a workspace worksheet:**
   - Copy [canvas-worksheet.md](./resources/canvas-worksheet.md) to a workspace file (e.g., `research-canvas.md`) and help the user fill it iteratively.

## Non-Negotiable Rules & Cross-Checks

Always enforce these invariants across the entire canvas:

1. **Strict Scope Containment (`LB02` -> `LB03` -> `M04`):**
   - Every problem, evidence, urgency claim (`CLB03-05`), and data collection setting (`M04`) must stay inside the scope defined in `LB02`.
   - Urgency cannot be justified merely because *"the study has never been done before"* (`CLB03-04`) or sourced from other studies/outside scope (`CLB03-05`).
   - Number of defined research problems (`CLB03-01`) must equal the number of supporting phenomena/evidence inside the scope (`CLB03-03`).
2. **Quantitative Research Questions (`LB04`):**
   - Must be specific, unambiguous questions showing **independent variables** (`CLB04-02`), **dependent variables** (`CLB04-03`), and their **relationship** (difference, effect/influence, or correlation).
   - Reject qualitative *"Bagaimana..."* (unless immediately followed by measurable variables), yes/no *"Apakah..."*, *"Seberapa efektif..."*, or researcher implementation problems (*"Bagaimana membangun/mendesain..."*).
   - Variables must derive logically from the research problem (`CLB03-01`), **never** from a questionnaire/instrument (`CLB04-05`), and every variable must have an identifiable measurement instrument (`CLB04-06`).
3. **Objectives (`LB05`) & Non-Circular Benefits (`LB06`):**
   - Each research question in `LB04` must map 1-to-1 to objectives (`CLB05-01`) covering variable measurement and inferential analysis, plus a specific benefit (`CLB04-07`).
   - Benefits (`CLB06`) must state how specific reader groups *use* the answer (e.g., decision-making)—**never** "to gain knowledge/insight", products/software/numbers, lists of vague recommendations, or graduation/project benefits (`CLB06-02`).
4. **Synthesis Over Textbook Copying (`LR01`–`LR06`):**
   - Formal, objective tone—no hyperbole or vague claims; cite every factual/evaluative claim.
   - No textbook definitions/formulas copied verbatim, no tool tutorials, and no unintegrated lists of prior papers. Synthesize prior findings to prove the research gap (`CLR05-01`) and connect it back to `LB04` (`CLR06-01`).
5. **Methodology & Inferential Traceability (`M01`–`M05`):**
   - Classify every variable's score type: *Single-item score*, *Summed score*, or *Net/difference score* (`M01-03`).
   - Map every variable (`M02-01`) and link (`M02-02`) to numbered $H_0$ or $H_a$ hypotheses (`M02-03`), instruments (`M03-01`), repeatable data collection + confounding variables (`M04-01`, `M04-02`), inferential statistical tests (`M05-01`), and back to `LB04` (`M05-02`).
   - Do not place "needs analysis" (*analisis kebutuhan*) inside `M05`; it belongs to instrument development.
6. **References & Citation Style (`RF` — Adaptasi Harvard-Anglia, Panduan Skripsi FILKOM UB v3.0):**
   - Use author–year in-text citations (e.g., `(Alif, 2013)`, `et al.` for 4+ authors, chronological order for multiple citations separated by `;`, and `p.`/`pp.` for direct quotes).
   - List only cited works in `RF` (never a bibliography), sorted alphabetically by first author's last name and year (`a, b` if same year), using Indonesian keywords (`dan`/`&`, `Dalam:`, `Tersedia di:`, `Diakses ...`, `disitasi dalam`).
   - Never fabricate citations; mark missing citations clearly as `[CITATION NEEDED]` for the user to supply.

## Verification Before Finalizing Output

Before delivering any completed or reviewed canvas section to the user, verify:
- Every checklist code in scope (`CLB*`, `CLR*`, `M*`) has an explicit status and supporting sentence mapping.
- Variable names, counts, and terminology are 100% identical across `LB04`, `LB05`, `LR03`, `M01`, `M02`, `M03`, `M04`, and `M05`.
- Compilation sections (`KLB` and `KLR`) flow smoothly as unified prose stitched from `LB01`–`LB06` and `LR01`–`LR06` respectively.
- Any applied rules from [filkom-companion.md](./references/filkom-companion.md) (sampling/normality checks, field thresholds, title/abstract limits, Indonesian formal style, and Bab 1–5 conversion) **only supplement** RDMC and never relax RDMC's stricter invariants (no schedule/SOP additions).
