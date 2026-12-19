---
name: skripsi-humanize
description: >-
  Rewrites stiff or template-like AI-sounding Indonesian thesis prose into natural,
  varied, authentic academic Indonesian while preserving RDMC logic, KBBI formal
  standards (FILKOM UB v3.0), exact variables, numbers, and Harvard-Anglia citations.
  Use when the user invokes /skripsi-humanize or asks to make thesis text sound
  more natural, less robotic, or less AI-generated.
---

# Skripsi Natural Academic Humanizer (`/skripsi-humanize`)

Use this skill to remove robotic/AI writing patterns and make thesis drafts read like natural, clear, formal Indonesian academic prose—**without** weakening RDMC precision, altering statistical numbers, or breaking FILKOM KBBI rules.

## Reference Sources

Read as needed before rewriting:
- Formal KBBI & formatting rules: Section 4 in [filkom-companion.md](../research-design-canvas/references/filkom-companion.md)
- Workspace state (if present): `kontrak-riset.md` (locked variable names), `log-data-hasil.md` (verified numbers), and `saran-dosen.md` (advisor tone/direction).

## Anti-AI Pattern Checklist

When rewriting the user's text, actively eliminate these common AI-isms:
1. **Cliché Openers & Empty Fillers:** Remove generic openers (*"Di era digital yang berkembang pesat..."*, *"Dalam lanskap teknologi modern..."*, *"Penting untuk dicatat bahwa..."*, *"Hal ini menunjukkan bahwa..."* when repeated). Start directly with the specific research context, object, or finding.
2. **Repetitive Paragraph Transitions:** Break formulaic chains (*"Selain itu..."*, *"Lebih lanjut..."*, *"Di samping itu..."*, *"Secara keseluruhan..."* at the start of consecutive sentences/paragraphs). Connect ideas through logical cause-effect or contrast instead of mechanical connectors.
3. **Uniform Sentence Rhythm & Over-Parallelism:** Vary sentence length naturally (alternate direct, concise sentences with analytical ones). Convert unnecessary bulleted lists or rigid 3-item parallel structures inside narrative paragraphs into cohesive prose.
4. **Vague Boosters & Hyperbole:** Replace hollow adjectives (*"sangat krusial"*, *"memberikan wawasan mendalam"*, *"berperan signifikan secara luas"*) with concrete, scope-bounded specifics from `LB02`/`LR`/`log-data-hasil.md`.

## Strict Preservation Rules

- **RDMC Integrity:** Never reintroduce prohibited RDMC phrasing (do not change quantitative `LB04` questions into qualitative *"Bagaimana..."*, do not turn `LB06` benefits into *"menambah pengetahuan"*, and do not add textbook tutorials to `LR`).
- **Exact Identifiers & Data:** Keep all variable names (`kontrak-riset.md`), statistical results (`log-data-hasil.md`), and Harvard-Anglia citations 100% unchanged.
- **FILKOM KBBI Standards:** Maintain separated prepositions (`di atas`, `ke dalam`), italicized non-product foreign terms (*software engineering* vs `Android`; use `\textit{...}` in `.tex` files), standard KBBI words (`tampak`, `algoritme`, `analisis`), and explicit `Tabel X.Y`/`Gambar X.Y` (or `Tabel~\ref{...}`/`Gambar~\ref{...}`) references.
- **LaTeX Preservation (`skripsi-latex/`):** When humanizing `.tex` drafts directly, preserve every LaTeX command, environment, `\citep`/`\citet`, `\label`/`\ref`, math block, and the `skripsi-filkom.cls` 3-level heading limit (no `\subsubsection`).
- **Honest Scope:** Remind the user (when relevant) that humanizing improves natural readability, while no automated rewrite guarantees passing third-party AI detectors—a quick personal read-through in their own voice is still recommended.

## Output Format

1. Brief list of the main AI-like patterns removed.
2. Rewritten natural academic text.
3. Any `[CITATION NEEDED]` or factual gap noticed (never invent facts).

## Verification

Verify that the revised text has varied sentence openings, zero cliché fillers, intact RDMC logic, intact numbers/citations, and full KBBI compliance.
