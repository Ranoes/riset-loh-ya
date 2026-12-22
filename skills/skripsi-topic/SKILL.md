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
- Q1-Rigor, S1-Feasible standards (4 gap patterns, optional mediator/moderator, title pattern): [q1-rigor-s1.md](../research-design-canvas/references/q1-rigor-s1.md)

## Workflow

First, silently read `AGENTS.md`, `profil-mahasiswa.md`, `matakuliah.md`, and `saran-dosen.md` if present in the workspace so existing profile, completed courses/electives, and lecturer guidance are respected without asking twice.

Choose the entry path that matches the user:

### Path A — Blank Canvas *(User has no topic idea yet)*

1. **Warm Onboarding (Zero Academic Jargon):**
   - Keep the opening friendly and light—do **not** jump straight into `LB02`, `IV`/`DV`, sample size math, or RDMC codes.
   - Ask only **3 approachable questions** (skipping anything already answered in workspace files):
     1. **Background & Bidang:** Program studi/bidang skripsi target (e.g., Prodi SI: `PSI`, `MDI`, `GI`, `TKMSI`; or `KC`, `RPL`, `MGM`, `KBJ`, `RPC`, `RSK`, `ITI`, `IK`), plus mata kuliah favorit atau pengalaman (magang, proyek, organisasi) yang paling dikuasai.
     2. **Ketertarikan Topik:** Fenomena atau bidang sehari-hari apa yang sedang bikin penasaran? *(mis. penggunaan AI, fintech/e-commerce, media sosial, game, pendidikan, kesehatan, keamanan siber, atau analitik bisnis)*
     3. **Gaya Kerja:** Lebih nyaman mengolah dataset yang sudah ada, menyebar survei/kuesioner ke pengguna, atau menguji/mengevaluasi langsung sebuah sistem/alat?
2. **Light Theme Inspiration (3–5 Broad Directions):**
   - Offer **3–5 broad theme directions** in everyday language (still avoiding heavy academic jargon) tailored to the user's background and interests.
   - Let the user pick **1 direction** that resonates or tweak it before narrowing down.
3. **Real-World Access & Problem Grounding (`LB02` -> `LB03`):**
   - Only after the user chooses a direction, ask what accessible setting, organization, community, internship site, or public dataset they can realistically reach within 2–4 weeks.
   - Translate their observation into a measurable phenomenon/problem with an initial evidence source (e.g., mini pre-survey, coordinator interview, system log, or official report) strictly inside `LB02` (`CLB03-02`, `CLB03-05`).

### Path B — Existing Idea / Dataset *(User already brings a topic and data)*

Skip Steps 1–2 of Path A and go directly to **Compatibility Screening** and the shared steps below.

### Path C — Existing Topic, No Data Yet *(User has a topic idea, but no preliminary evidence or main dataset yet)*

Distinguish two data layers before locking the topic: **Preliminary Evidence (`LB03` / `CLB03-02`)** proving the problem exists inside `LB02`, and **Main Research Data (`M04`)** used for inferential testing in Bab 4.

1. **Map the Topic to 1 of 3 S1-Feasible Acquisition Tracks:**
   - **Track A — Primary Survey / Questionnaire:** Gather `LB03` preliminary evidence via a quick mini pre-survey (10–20 respondents, 3–5 questions) or 2–3 short informant interviews inside `LB02`; collect `M04` main data with a validated instrument (anti-CMB & *attention check*) via `/skripsi-survey`.
   - **Track B — Secondary / Public Dataset:** Use legitimate open datasets (*Kaggle*, *UCI*, *Hugging Face*, *Satu Data Indonesia / BPS*, or Q1 paper replication packages) and descriptive summary stats / official domain reports for `LB03`. Strictly enforce `CLB04-05`: **variables must derive from the problem in `LB03`**, never from arbitrary columns that happen to exist in a CSV.
   - **Track C — Controlled Experiment / System Trial:** Gather `LB03` preliminary evidence via a small baseline run (5–10 initial trials or error logs); collect `M04` main data with a repeatable experiment protocol and confounding controls (`M04-02`).
2. **Data Feasibility Check (3 Points) & Plan B:**
   - Check (1) permission/bureaucracy barrier (corporate permit vs. directly accessible campus/community/public data), (2) whether target valid $N$ is realistically reachable within 2–4 weeks, and (3) a concrete **Plan B fallback** (alternative unit/population inside `LB02` or open dataset) if primary access is denied.
3. **Zero-Fabrication Rule:**
   - **Never invent** preliminary `LB03` numbers. Mark missing initial evidence explicitly as `[BUTUH BUKTI AWAL LB03: ...]`, and proactively draft a ready-to-use 3–5 item mini pre-survey (Track A/C) or a shortlist of candidate public datasets (Track B) so the user can collect real evidence before finalizing Bab 1.
   - Then proceed into **Shared Convergence Steps** below.

---

### Shared Convergence Steps (Both Paths)

4. **Compatibility Screening & Quick Literature Scan:**
   - Ensure the topic fits **Nonimplementatif-Analitik (Kuantitatif)** (or clearly flag if the user's idea is actually Implementatif/SDLC or qualitative, explaining why RDMC does not apply).
   - Search **5–10 recent baseline studies** (last 5 years) to verify novelty (no *perulangan mutlak*: differs in method, data, or testing mechanism) and locate candidate validated instruments:
     - If `literature-search-openalex` / `literature-search-arxiv` are available, use them to locate real baseline studies (and optionally download PDFs into `referensi/` via `paper-finder`, logging them in `bank-referensi.md` with `TIDAK DIGUNAKAN` + `SUDAH DIUNDUH`/`BELUM DIUNDUH`).
     - If `Scientific Literature` is not installed (Antigravity), prompt the user via `search_marketplace` for `antigravity-plugins-official/plugin/scientific-literature` (or fallback to web search).
     - On **Claude Code** or **OpenAI Codex CLI**, skip `search_marketplace` and search recent baseline studies directly using built-in web search or OpenAlex/CrossRef/arXiv APIs.
   - Check FILKOM **kelayakan & kecukupan**:
     - Supported by at least 1 relevant elective course.
     - Meets field-specific minimums (e.g., `PSI` >= 3 variables + instrument validity/reliability; `MDI` 5-year-recent variables + multi-level user sample + normality test).
     - If `TKMSI`, explicitly frame as **analitik berhipotesis** (not purely descriptive).
   - Map literature findings using the **4 Q1 Research Gap patterns** for `LR05` (`CLR05-01`) from [q1-rigor-s1.md](../research-design-canvas/references/q1-rigor-s1.md): *Conflicting Evidence*, *Black-Box/Mechanism*, *Boundary Condition*, or *Structural Limitation*.
5. **Present a 3-Option Decision Matrix:**
   - Present **3 curated candidate topics** (avoid overwhelming lists of 10+ raw ideas) in a compact comparison table:
     - **Opsi A (*Aman & Cepat*)**, **Opsi B (*Seimbang*)**, and **Opsi C (*Potensi Publikasi*)**.
     - Columns/rows: **Konteks (`LB02`) & Masalah (`LB03`)**, **Pola *Gap* Q1 (`LR05`)**, **Variabel (IV → DV) & Instrumen Tervalidasi**, **Akses Data & Estimasi $N$**, and **Risiko Utama**.
   - Let the user pick 1 option (or refine one).
6. **Pre-Lock Stress-Test (4 Checks) & RDMC Derivation:**
   - Before locking, run 4 quick feasibility checks on the chosen option:
     1. **Bukti `LB03`:** Where will initial problem evidence inside `LB02` come from?
     2. **Kelayakan Sampel `M04`:** Can the target valid $N$ realistically be collected in 2–4 weeks?
     3. **Asal Variabel `CLB04-05`:** Do all variables derive strictly from the problem rather than a pre-existing questionnaire?
     4. **Ketahanan Hasil:** If a hypothesis turns out non-significant ($p > 0,05$), is the finding still meaningful and explainable scientifically in Bab 5?
   - Once passed, derive and lock:
     - **Scope (`LB02`)** and measurable **Research Problem (`LB03`)** with evidence and urgency drawn strictly from inside `LB02` (`CLB03-02`, `CLB03-05`; never justify urgency with *"belum diteliti"* or prior-study gaps).
     - **Independent & Dependent Variables (`LB04` / `CLB04-05`)** derived from the problem—never from a questionnaire. Optionally include **1 mediator or moderator variable** (keeping total variables S1-feasible at 3–4) when justified by the problem and literature—it must still satisfy `CLB04-05`, `CLB04-06`, and full `M01`–`M05` traceability (score type, hypothesis diagram link, $H_0$/$H_a$, and inferential test).
     - Concrete **Measurement Instrument (`CLB04-06`)** and score category (`Single-item`, `Summed`, or `Net/difference`) for every variable.
     - Candidate **Quantitative Research Questions (`CLB04-01`)** avoiding qualitative *"Bagaimana..."*, boolean *"Apakah..."*, *"Seberapa efektif..."*, or engineering *"Bagaimana membangun..."*.
     - Compliant **Title** (10–15 words, no math formulas/symbols; prefer the two-part colon `:` pattern: *Konsep/Fenomena: Sudut Mekanisme atau Metode* when natural).

## Verification & Tahap 1 Gate

Before finalizing, confirm:
- No variable originates from a questionnaire instead of the problem.
- Every proposed question shows IV, DV, and relationship (difference, effect, or correlation).
- No RDMC rule is relaxed to fit a FILKOM example.
- **If working inside an initialized workspace:** record the topic/scope/variable/instrument justification against `LB02`–`LB04` + FILKOM field indicators into `audit-tahap/tahap-01-topik.md` and **ask for explicit user approval (ACC)** before moving to Tahap 2 (Bab 1).
