---
name: skripsi-export
description: >-
  Converts a completed RDMC research design (KLB, KLR, M01-M05, RF) into a structured
  FILKOM UB S1 thesis/proposal chapter outline or draft (Bab 1-3 plus Bab Hasil,
  Pembahasan, and Penutup, excluding Jadwal Penelitian). Use when the user invokes
  /skripsi-export or asks to turn their RDMC canvas into thesis chapters.
---

# Skripsi RDMC-to-Chapters Exporter (`/skripsi-export`)

Use this skill **after** the user's RDMC sections (`KLB`, `KLR`, `M01`–`M05`, `RF`) are complete to transform them into a compliant **FILKOM UB Nonimplementatif-Analitik** thesis/proposal chapter structure—strictly **without** adding *Jadwal Penelitian* or relaxing RDMC rules.

## Reference Sources

Read before generating chapters or outlines:
- [canvas-rubric.md](../research-design-canvas/references/canvas-rubric.md)
- Section 5 in [filkom-companion.md](../research-design-canvas/references/filkom-companion.md)
- [q1-rigor-s1.md](../research-design-canvas/references/q1-rigor-s1.md) (additive Q1-rigor, S1-feasible standards)

## Conversion Workflow

1. **Pre-Export Integrity Check:**
   - Read `profil-mahasiswa.md`, `kontrak-riset.md`, `saran-dosen.md`, `bank-referensi.md`, and `log-data-hasil.md` if present in the workspace (output to `naskah/bab-01`..`bab-06` and `naskah/bagian-awal.md` when workspace files are initialized).
   - Verify `LB01`–`LB06`, `LR01`–`LR06`, `M01`–`M05`, and `RF` are consistent (identical variable names/counts, Harvard-Anglia citations, no RDMC red flags). If critical gaps exist, warn the user before exporting.
2. **Map to Bab 1: Pendahuluan (Urutan & Posisi mengikuti RDMC):**
   - `1.1 Latar Belakang`: Synthesize `LB01` + `LB02` (ruang lingkup/batasan objek-variabel-setting) + `LB03` into inverted-pyramid prose leading logically to the research questions. *(Do not add a separate `Batasan Masalah` subbab; keep tool/editor details in Bab 3.)*
   - `1.2 Rumusan Masalah`: Copy exact RDMC-compliant `LB04` questions (`CLB04-01`).
   - `1.3 Tujuan`: Map `LB05` (`CLB05-01`) cleanly.
   - `1.4 Manfaat`: Map `LB06` (`CLB06-01`, `CLB06-02`) strictly without circular knowledge claims.
   - `1.5 Sistematika Pembahasan`: Write concise chapter-by-chapter overview.
   - *(Tip: After exporting markdown chapters, use `/skripsi-latex` to sync into `skripsi-latex/babs/*.tex` and compile PDF, or `/skripsi-docx` to generate official `.docx` files for `praproposal`, `proposal`, `skripsi`, or `rdmc`.)*
3. **Map to Bab 2: Landasan Kepustakaan:**
   - Reorganize `KLR` (`LR01`–`LR06`) into thematic, ***concept-centric*** subsections (synthesizing prior research across dimensions/themes to prove the Q1 gap pattern + explicit theory-to-hypothesis bridge explaining *why* relationships are hypothesized—never *author-centric* paper-by-paper summaries).
   - Ensure no subsection has only a single sentence or single paragraph.
4. **Map to Bab 3: Metodologi Penelitian (No Schedule):**
   - Structure `M01`–`M05` plus FILKOM Nonimplementatif-Analitik additions: research type, operational variables & score types, hypothesis model & $H_0$/$H_a$, instruments & validity/reliability (including **AVE, CR, HTMT**, and **CMB/VIF** check plans for multi-item / SEM / PLS-SEM surveys), sampling & repeatable data collection + confounding variables (plus optional sensitivity/subgroup check), preprocessing + normality/assumption checks + inferential statistical tests with planned **effect-size metrics** ($R^2, f^2$, Cohen's $d$, $\eta^2$, $\beta$).
   - Ensure Bab 3 describes *how* and *why* the research is conducted—never actual collected results.
   - **Do NOT include Jadwal Penelitian.**
5. **Prepare Bab 4–Penutup Structure (If requested for full thesis):**
   - **Bab 4 Hasil:** Ground all numbers strictly in `log-data-hasil.md` (or attached data & Q&A PDF) and include:
     1. Complete descriptive statistics table of collected data (processed tables, not raw dumps).
     2. Data analysis answering each research question (assumption/normality tests + inferential tests per `M05`, reporting **direction/*sign*, magnitude, and effect size** such as $R^2, f^2$, Cohen's $d$, $\eta^2$, $\beta$ alongside $p$-value, plus optional sensitivity/subgroup checks).
     3. Interpretation of analysis results directly answering the research questions (including non-significant or unexpected results).
     4. Mandatory statistical plot matched to test type: **boxplot** comparing groups (for *uji beda*), **correlation map** (for *uji korelasi*), or **linear/regression model plot** (for *uji pengaruh*).
   - **Bab 5 Pembahasan:** Explain **why** the results in (2) and (3)—including any non-significant/unexpected findings—occurred strictly from **empirical data and field/experiment observation facts** (triangulated with Bab 2 literature)—**never** personal researcher opinion and **never** circular reasoning (restating that the result occurred simply because the statistical test said so). Explicitly separate **Implikasi Teoretis** vs. **Implikasi Praktis/Manajerial**, and document **Kondisi Batas (*Boundary Conditions*)** and **Ancaman Validitas (*Threats to Validity*: Internal, Eksternal, Konstruk)**.
   - **Bab Penutup (`Kesimpulan` & `Saran` separated):** `Kesimpulan` directly answers `1.2 Rumusan Masalah` without introducing new information; `Saran` maps **1-to-1** to the specific limitations/threats to validity identified in Bab 5 (method/instrument/sample extensions—avoid generic *"tambah responden"* advice).
   - **Daftar Referensi:** Alphabetical Harvard-Anglia list (`RF`) containing **only** entries marked `DIGUNAKAN` in `bank-referensi.md`.
6. **Optional Direct Sync to `skripsi-latex/`:**
   - If `skripsi-latex/` exists in the workspace (or the user asks to write directly to LaTeX), invoke `/skripsi-latex` (`latex_tool.py sync-chapter` / `sync-all` or direct `.tex` edits) to populate `babs/1-pendahuluan.tex`..`6-penutup.tex`, `abstrak.tex`/`abstract.tex`, and `referensi.bib` while keeping `babs/1-pendahuluan.tex`'s Arabic page numbering header intact and avoiding `\subsubsection`.

## Verification

Confirm that:
- Zero RDMC rules were weakened during chapter conversion (e.g., `1.2 Rumusan Masalah` and `1.5 Manfaat` stay RDMC-compliant).
- No *Jadwal Penelitian* section was added.
- Heading capitalization, `Tabel X.Y`/`Gambar X.Y` placeholders, and Harvard-Anglia citations are clean.
- When exporting an initialized workspace stage (`naskah/bab-01`..`bab-06`), generate/update the matching **`audit-tahap/tahap-XX-*.md`** RDMC comparison file (baris & kutipan bukti) and stop at the **User Approval Gate** before starting the next stage.
