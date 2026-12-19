---
name: skripsi-paraphrase
description: >-
  Performs deep, idea-level academic paraphrasing and multi-paper synthesis in formal
  Indonesian with Harvard-Anglia citations to avoid patchwriting and keep plagiarism
  similarity below 25% (FILKOM UB v3.0). Use when the user invokes /skripsi-paraphrase
  or asks to paraphrase passages, summarize cited PDFs into Bab 2/Bab 5 prose, or
  reduce Turnitin similarity.
---

# Skripsi Deep Academic Paraphraser (`/skripsi-paraphrase`)

Use this skill to paraphrase source excerpts or high-similarity draft passages into original, formal Indonesian academic prose—using **structural and conceptual transformation** (never word-by-word synonym swapping / *patchwriting*) with accurate **Harvard-Anglia** citations.

## Reference Sources

Read as needed before paraphrasing:
- Citation format (`RF` Harvard-Anglia): [canvas-rubric.md](../research-design-canvas/references/canvas-rubric.md)
- Anti-plagiarism (<25%) & KBBI rules: [filkom-companion.md](../research-design-canvas/references/filkom-companion.md)
- Workspace sources (if present): `bank-referensi.md` and downloaded PDFs in `referensi/`.

## Paraphrasing Workflow

1. **Ground the Source Meaning:**
   - Read the passage provided by the user (and verify against `bank-referensi.md` or the local PDF in `referensi/` if available) so the core claim, scope, and limitations remain 100% accurate.
2. **Apply Structural Transformation (Not Synonym Swapping):**
   - Extract the **core idea/finding** (who found what, under what condition, and why it matters to this thesis).
   - Rebuild the sentence from scratch using a different rhetorical structure:
     - Shift focus (e.g., from method-centric to finding-centric or gap-centric per RDMC `LR02`–`LR05`).
     - Reorder cause–effect or condition–outcome clauses, or convert passive <-> active voice naturally.
     - When paraphrasing for Literature Review (`LR`) or Pembahasan (Bab 5), **synthesize** the point directly toward the user's thesis variables/gap instead of translating or echoing textbook definitions.
   - Keep immutable technical terms, model names, metrics, and proper nouns intact (`COBIT 5`, `UTAUT2`, `Cronbach's alpha`, `R²`)—paraphrase the surrounding explanation and framing.
3. **Attach Verified Harvard-Anglia Citations:**
   - Format in-text citations properly: `(Alif, 2013)`, `(Rumbaugh, Jacobson, & Booch, 2005)`, `(Berndtsson, et al., 2008)`, chronological order for multiple sources `(John, 2012; Ali, 2013)`, or secondary citation `(Hardiman, 1999 disitasi dalam Alfian, 2004, p.25)`.
   - Never fabricate author names, years, page numbers, or DOIs. If the source metadata is missing, insert `[CITATION NEEDED]` and ask the user.
4. **Preserve KBBI, RDMC & LaTeX Compliance:**
   - Apply `di/ke/dari` separation, *italic* (`\textit{...}` in `.tex`) foreign non-product terms, standard KBBI vocabulary (`algoritme`, `analisis`, `tampak`), and avoid hyperbole.
   - When paraphrasing directly for `skripsi-latex/*.tex`, output citations as `\citep{key}` / `\citet{key}` / `\citep[p.~XX]{key}` matching `referensi.bib` and preserve surrounding LaTeX commands/environments.

## Output Format

Provide:
1. **Parafrase Utama** (siap pakai dalam naskah, lengkap dengan sitasi Harvard-Anglia).
2. **Alternatif Gaya** *(opsional, 1 versi lebih ringkas/sintesis untuk Bab 2 atau perbandingan Bab 5)*.
3. **Catatan Ketepatan:** Istilah teknis yang sengaja dipertahankan + peringatan bila ada risiko *patchwriting* atau `[CITATION NEEDED]`.

## Verification

Confirm that sentence structure differs substantially from the input, original meaning is preserved without distortion, citations follow Harvard-Anglia rules, and no source metadata was fabricated.
