# Reference: `skripsi-filkom.cls` & `skripsi-latex` Project Structure

This reference documents the exact layout, macros, packages, and quirks of the FILKOM UB `skripsi-latex` template (`skripsi-filkom.cls` + `template.tex`).

## 1. File Map

| File | Role | Critical Notes |
| :--- | :--- | :--- |
| `template.tex` | Main document & metadata preamble | Holds `\title`, `\nama`, `\nim`, supervisors, `\kadep`, `\include{...}` list, and bibliography setup. |
| `skripsi-filkom.cls` | Custom document class (`article` base, 12pt) | Loads geometry (A4, L=35mm, R=30mm, T=40mm, B=30mm), Carlito font (Calibri-compatible), `natbib`, `longtable`, `fancyvrb`, `titlesec`. |
| `prakata.tex` | Acknowledgements | Preserves `\newpage`, centered `PRAKATA`, `\addcontentsline`. |
| `abstrak.tex` | Indonesian abstract | Uses `\pnama`, `\ptitle`, `\ppembimbingsatu`, `\ppembimbingdua`, ends with `Kata kunci:`. Target 200–300 words, 5–7 keywords. |
| `abstract.tex` | English abstract | Uses `\pnama`, `\ptitleen`, `\ppembimbingsatu`, `\ppembimbingdua`, ends with `Keywords:`. Target 200–300 words, 5–7 keywords. |
| `babs/1-pendahuluan.tex` | Bab 1 Pendahuluan | **MUST start with** `\newpage \pagenumbering{arabic} \setcounter{page}{1} \setstretch{1.15}` before `\chapter{Pendahuluan}`. |
| `babs/2-landasan-pustaka.tex` | Bab 2 Landasan Kepustakaan | Uses `\chapter{Landasan Kepustakaan}`, `\section`, `\subsection`. |
| `babs/3-metodologi.tex` | Bab 3 Metodologi Penelitian | Follow RDMC `M01`–`M05` + FILKOM sampling/normality. No *Jadwal Penelitian*. |
| `babs/4-hasil.tex` | Bab 4 Hasil | Ground all values strictly in `log-data-hasil.md`. Comment out in `template.tex` for Proposal mode. |
| `babs/5-pembahasan.tex` | Bab 5 Pembahasan | Critical interpretation linking Bab 4 results back to Bab 2 & hypotheses. Comment out for Proposal mode. |
| `babs/6-penutup.tex` | Bab 6 Penutup | Separate `\section{Kesimpulan}` and `\section{Saran}`. Comment out for Proposal mode. |
| `babs/images/` | Figures & rendered diagrams | Reference via `\includegraphics[width=0.8\textwidth]{babs/images/<file>}`. |
| `referensi.bib` | BibTeX database | Author–year entries cited via `natbib` (`\citep`, `\citet`, `\citealt`). Only `DIGUNAKAN` entries belong in the final thesis. |
| `lampiran.tex` | Appendices | Uses `\myappendix{Judul}` (A, B, ...) and `\subappendix{Subjudul}` (A.1, A.2, ...). |
| `logo-ub.png` | UB emblem for cover page | Referenced by `\maketitle` in `skripsi-filkom.cls`. |

## 2. Metadata Macros in `template.tex`

```latex
\title{Judul Skripsi Bahasa Indonesia (10-15 Kata)}
\titleen{Thesis Title in English}

\nama{Nama Lengkap Mahasiswa}
\nim{225150400111001}

\prodi{Sistem Informasi}
\departemen{Sistem Informasi}
\fakultas{Fakultas Ilmu Komputer}
\universitas{Universitas Brawijaya}
\tahun{2026}

\tanggalujian{10 Juli 2026}
\pembimbingsatu{Nama Pembimbing I, S.Kom., M.Kom.}
\nikpembimbingsatu{NIP 198001012005011001}

% Pembimbing tunggal -> kosongkan kedua macro di bawah; pembimbing dua -> isi keduanya
\pembimbingdua{}
\nikpembimbingdua{}

% Proposal -> kosongkan \kadep & \nipkadep; Naskah akhir -> isi keduanya
\kadep{}
\nipkadep{}
```

## 3. Critical `skripsi-filkom.cls` Quirks & Gotchas

1. **Heading Level Remapping (Lines 112–115 of `skripsi-filkom.cls`):**
   ```latex
   \let\chapter\section
   \let\section\subsection
   \let\subsection\subsubsection
   \let\subsubsection\subsubsubsection
   ```
   - Because `skripsi-filkom.cls` inherits from `article`, `\chapter` maps to `article`'s `\section` (formatted as `BAB 1 PENDAHULUAN`), `\section` -> `1.1`, and `\subsection` -> `1.1.1`.
   - **`\subsubsubsection` is NOT defined!** Calling `\subsubsection{...}` causes a fatal `Undefined control sequence` compile error. Always stay within 3 levels (`\chapter`, `\section`, `\subsection`), or use `\paragraph{Judul}` for a 4th-level run-in heading.

2. **Arabic Page Numbering Reset:**
   - `template.tex` sets `\pagenumbering{roman}` for front matter.
   - `babs/1-pendahuluan.tex` resets to Arabic numerals via:
     ```latex
     \newpage
     \pagenumbering{arabic}
     \setcounter{page}{1}
     \setstretch{1.15}
     ```
   - Never delete these four lines when rewriting `babs/1-pendahuluan.tex`.

3. **TOC Label Mismatch in Default `template.tex`:**
   - Line 72 sets `\renewcommand{\refname}{\centering\LARGE\MakeUppercase{Daftar Referensi}}`, while line 73 has `\addcontentsline{toc}{section}{Daftar Pustaka}`.
   - Use `latex_tool.py set-meta --fix-toc-refname` (or edit line 73) so TOC says `Daftar Referensi` consistently with FILKOM UB v3.0 & RDMC `RF`.

4. **Required LaTeX Packages (`skripsi-filkom.cls`):**
   `babel` (with `english,indonesian`), `multicol`, `blindtext`, `ragged2e`, `titlesec`, `indentfirst`, `setspace`, `enumitem`, `csquotes`, `longtable`, `nowidow`, `graphicx`, `chngcntr`, `caption`, `tocloft`, `parskip`, `natbib`, `bibentry`, `beramono` (package `bera`), `fontenc`, `fancyvrb`, `lipsum`, `etoolbox`, `xspace`, `xstring`, `ifthen`, `appendix`, `carlito`, `geometry`.
   - On MiKTeX, install any missing ones with:
     ```powershell
     miktex packages install csquotes nowidow bera appendix carlito
     ```

5. **BibTeX & Citation Style (`natbib` + `apalike`):**
   - Use `\citep{key}` for `(Penulis, 2023)` and `\citet{key}` for `Penulis (2023)`.
   - Use `\citep[p.~45]{key}` for direct quotes with page numbers.
   - Use `\citealt{key}` inside custom parentheses such as secondary citations: `(Hardiman, 1999 disitasi dalam \citealt[p.~25]{alfian2004})`.
   - For multi-source citations, order keys chronologically (oldest first): `\citep{john2012,ali2013,suhartono2014}`.
   - Note: `skripsi-filkom.cls` loads `\usepackage{bibentry}` and `\nobibliography*`, so full inline bibliography previews work with `\bibentry{key}` if ever needed.

## 4. Standard LaTeX Snippets for `skripsi-filkom.cls`

### Table (Caption Above + Optional Source Below)
```latex
\begin{table}[ht]
  \centering
  \caption{Ringkasan variabel penelitian dan instrumen pengukuran}
  \label{tab:variabel}
  \renewcommand{\arraystretch}{1.2}
  \begin{tabular}{cllc}
    \hline
    No & Variabel & Instrumen & Tipe Skor \\
    \hline
    1 & Kualitas Layanan & SERVQUAL & \textit{Summed score} \\
    \hline
    \multicolumn{4}{l}{\footnotesize{Sumber: Diadaptasi dari \citep{parasuraman1988}}} \\
  \end{tabular}
\end{table}
```

### Multi-Page Table (`longtable`)
```latex
\begin{longtable}{clp{7cm}}
  \caption{Matriks sintesis penelitian terdahulu} \label{tab:sintesis} \\
  \hline
  No & Penulis & Temuan Utama \\
  \hline
  \endfirsthead
  \caption{Matriks sintesis penelitian terdahulu (lanjutan)} \\
  \hline
  No & Penulis & Temuan Utama \\
  \hline
  \endhead
  \hline
  \endfoot
  1 & \citet{smith2022} & Ringkasan temuan... \\
  \hline
\end{longtable}
```

### Figure (Caption Below)
```latex
\begin{figure}[ht]
  \centering
  \includegraphics[width=0.8\textwidth]{babs/images/model_hipotesis.png}
  \caption{Model hipotesis penelitian}
  \label{fig:model-hipotesis}
\end{figure}
```

### Equation (Numbered Automatically as `(X.Y)` or `(N)`)
```latex
\begin{equation}
  Y = \beta_0 + \beta_1 X_1 + \beta_2 X_2 + \varepsilon
  \label{eq:regresi}
\end{equation}
```
Refer to it in prose as `Persamaan~\ref{eq:regresi}`.

### Numbered & Alphabetical Lists
```latex
\begin{enumerate}
  \item Poin utama pertama:
  \begin{enumerate}[label=\alph*.]
    \item Subpoin pertama
    \item Subpoin kedua
  \end{enumerate}
\end{enumerate}
```

### Source Code / Pseudocode (`fancyvrb`)
```latex
\noindent\textbf{\textit{Algoritme 1: Perhitungan Skor Komposit}}
\begin{Verbatim}[numbers=left,xleftmargin=5mm,fontsize=\small]
for i in range(n):
    score[i] = sum(items[i]) / len(items[i])
\end{Verbatim}
```
