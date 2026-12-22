---
name: skripsi-audit
description: >-
  Performs a strict, item-by-item RDMC checklist audit (CLB01-01 through M05-02) plus
  additive FILKOM UB v3.0 quantitative checks on existing thesis drafts or proposals.
  Use when the user invokes /skripsi-audit or asks to review, grade, check, or find
  logical flaws in Latar Belakang, Literature Review, or Metodologi drafts.
---

# Skripsi RDMC Audit (`/skripsi-audit`)

Use this skill to perform a rigorous diagnostic audit on a user's thesis stage/draft (`naskah/bab-01`..`bab-06`, `skripsi-latex/babs/*.tex`, canvas worksheet, or `kontrak-riset.md`) against RDMC and complementary FILKOM checks—and, when operating inside a thesis workspace stage, generate the **per-stage RDMC comparison file (`audit-tahap/tahap-XX-*.md`)** for the mandatory user approval gate. Do not overwrite draft prose files unless explicitly asked.

## Reference Sources

Always read before auditing:
- Full RDMC checklist & examples: [canvas-rubric.md](../research-design-canvas/references/canvas-rubric.md)
- Additive FILKOM checks (sampling, normality, field thresholds): [filkom-companion.md](../research-design-canvas/references/filkom-companion.md)
- Additive Q1-Rigor, S1-Feasible checks (gap patterns, AVE/CR/HTMT/CMB, effect size, threats to validity): [q1-rigor-s1.md](../research-design-canvas/references/q1-rigor-s1.md)
- Per-stage Markdown comparison template: [audit-tahap-template.md](./resources/audit-tahap-template.md)

## Audit Procedure

1. **Identify Scope & Load Workspace State:**
   - Determine which sections are present (`LB01`–`LB06`, `KLB`, `LR01`–`LR06`, `KLR`, `M01`–`M05`, `RF`, `naskah/bab-01`..`bab-06`, or `skripsi-latex/babs/*.tex`) and note any missing sections. When auditing LaTeX files, also run `/skripsi-latex`'s `latex_tool.py audit` to catch broken `\citep`/`\ref` keys, `\subsubsection` class breaks, or leftover template placeholders.
   - If present in the workspace, read `kontrak-riset.md`, `saran-dosen.md`, `bank-referensi.md`, and `log-data-hasil.md` to catch contradictions with locked variables, lecturer decisions, reference statuses (`TIDAK DIGUNAKAN` / `BELUM DIUNDUH`), or recorded statistical results.
2. **Check RDMC Red Flags First:**
   - `LB02`/`LB03`: Scope leaks; urgency justified by *"belum diteliti"*; mismatch between number of problems and number of evidence items (`CLB03-03`).
   - `LB04`: Qualitative *"Bagaimana..."*, yes/no *"Apakah..."*, *"Seberapa efektif..."*, or engineering *"Bagaimana membangun/mendesain..."*; variables derived from instruments rather than problems (`CLB04-05`); missing concrete instruments (`CLB04-06`).
   - `LB05`/`LB06`: Missing 1-to-1 mapping from questions to objectives (`CLB05-01`) and benefits (`CLB04-07`); circular *"menambah pengetahuan"* or product/number/vague-recommendation benefits (`CLB06-02`).
   - `LR01`–`LR06`: Hyperbole/vague claims; uncited factual or evaluative claims; textbook definition/formula copying; tool tutorials; unintegrated *author-centric* paper lists (*"Menurut A... Menurut B..."*) lacking *concept-centric* synthesis and one of the 4 Q1 gap patterns (*Conflicting Evidence*, *Mechanism*, *Boundary Condition*, or *Structural Limitation*).
   - `M01`–`M05`: Missing score types (`Single-item`, `Summed`, `Net/difference`); variables/links missing from hypothesis model or $H_0$/$H_a$; non-repeatable data collection or missing confounding variables (`M04-02`); *"analisis kebutuhan"* mistakenly placed in `M05`; hypotheses not mapped to inferential statistical tests (`M05-01`).
   - Cross-check variable names and counts across `LB04`, `LB05`, `LR03`, and `M01`–`M05`.
   - **Field-Scope Consistency (`LB02`–`LB03`–`M04`):** Whenever fieldwork, pilot demos, or population access narrows (e.g., to a single education level, organizational unit, or subset of features), verify that `LB02` (Ruang Lingkup), `LB03` (Bukti & Urgensi), `M04` (Subjek & Sampling), and `M04-02` (Variabel Pengganggu) stay synchronized so generalization claims never exceed observed empirical scope.
   - **Internal Artifact & Jargon Leakage Check:** Flag internal source-code repository names, unexposed developer endpoints, raw implementation file names, or non-user-facing technical codenames leaking into academic prose—especially when the instrument targets non-technical respondents (teachers/staff/end-users).
3. **Apply Additive FILKOM & Bab 4–5 Advisor Checks (Non-Overriding):**
   - Verify sampling strategy/size justification (`M04`), instrument validity/reliability (`M03`), and preprocessing/normality testing (`M05`) where applicable. For multi-item Likert / SEM / PLS-SEM designs, additionally check modern validity reporting: **AVE ($\ge 0,50$), Composite Reliability (CR $\ge 0,70$), HTMT ($< 0,85/0,90$)**, and **Common Method Bias (CMB / full-collinearity VIF / Harman)** when single-source self-report data are used.
   - Flag any field-specific shortfall from [filkom-companion.md](../research-design-canvas/references/filkom-companion.md) (no schedule checks). Do **not** penalize S1 drafts for omitting S3-scale requirements (multi-study, multi-year panels, or grand theory invention).
   - **When auditing Bab 4–5 (Full Thesis):** Verify all 5 mandatory empirical items plus S1-feasible Q1-rigor checks: (1) complete descriptive statistics table, (2) inferential analysis answering research questions **reporting direction (*sign*), magnitude, and effect size** ($R^2, f^2$, Cohen's $d$, $\eta^2$, $\beta$, plus CI where available) alongside $p$-value (and optional sensitivity/subgroup check using `M04-02`), (3) clear interpretation answering research questions (including non-significant/unexpected findings), (4) test-matched plot (**boxplot** for *uji beda*, **correlation map** for *uji korelasi*, **linear/regression plot** for *uji pengaruh*), and (5) **Bab 5 non-circular causal explanation** grounded in **experiment/data-collection observation facts** (flag personal researcher opinion without evidence and flag circular restatements of test statistics!), plus separated **Theoretical vs. Practical Implications**, **Boundary Conditions**, **Threats to Validity** (*Internal, External, Construct*), and **1-to-1 Limitations -> Future Research** mapping.
   - If the user wants claim-level fact-checking against downloaded PDFs in `referensi/`, use `citation-checker` + `citation-check-viewer` if installed (or prompt `Scientific Literature` via `search_marketplace` if missing).
4. **Produce Structured Report & Save Per-Stage Trace File (`audit-tahap/`):**
   - Summary verdict (`LOLOS AUDIT RDMC` / `PERLU REVISI` / `MAJOR LOGIC BREAK`).
   - Checklist comparison table with `Kode RDMC / Aturan`, `Kriteria Checklist`, `Baris / Lokasi di Draf` (exact file + line range `Lxx–Lyy`), `Kutipan Kalimat / Bukti Pendukung` (verbatim quote from the written draft), `Status` (`[v]` Pass / `[o]` Fail / `[-]` N/A), and `Catatan`.
   - Concrete **Before -> After** rewrite suggestions for every failing item.
   - **If `checklist-tahap.md` or `audit-tahap/` exists in the workspace (Staged Mode):**
     1. Save the full line-by-line comparison table using [audit-tahap-template.md](./resources/audit-tahap-template.md) to **`audit-tahap/tahap-XX-*.md`** (`tahap-01-topik.md`, `tahap-02-bab-01.md`, `tahap-03-bab-02.md`, `tahap-04-bab-03.md`, `tahap-05-data-analisis.md`, `tahap-06-bab-04.md`, `tahap-07-bab-05.md`, `tahap-08-bab-06.md`, `tahap-09-finalisasi.md`, or `tahap-10-plagiasi-docx.md`).
     2. **STOP at the Approval Gate:** explicitly ask the user to review the comparison & RDMC proof and confirm approval (**ACC lanjut ke tahap berikutnya** or request revisions). Never start the next stage before user approval.

## Verification

Before finalizing, verify every reported pass/fail quotes verbatim text from the user's actual draft with accurate line references (`Lxx–Lyy`) and cites exact checklist codes (`CLB*`, `CLR*`, `M*`, or FILKOM Bab 4–6 criteria).
