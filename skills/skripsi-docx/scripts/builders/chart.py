"""Deterministic publication-grade matplotlib chart renderer for Bab 4 visuals."""

from __future__ import annotations

import csv
import math
import os
from typing import Any

# Fixed colorblind-safe academic palette (shared across all chart types)
PALETTE: list[str] = [
    "#1F4E79",  # deep navy
    "#2E75B6",  # medium blue
    "#C55A11",  # burnt orange
    "#548235",  # muted green
    "#7030A0",  # royal purple
    "#BF9000",  # ochre gold
    "#595959",  # slate gray
    "#2F5597",  # steel blue
]

LIKERT_COLORS: list[str] = [
    "#C0392B",  # 1 = Sangat Tidak Setuju
    "#E67E22",  # 2 = Tidak Setuju
    "#BDC3C7",  # 3 = Netral
    "#5DADE2",  # 4 = Setuju
    "#1F4E79",  # 5 = Sangat Setuju
]

LIKERT_DEFAULT_LABELS: list[str] = [
    "1 - STS",
    "2 - TS",
    "3 - N",
    "4 - S",
    "5 - SS",
]

DPI = 300
PNG_METADATA = {"Software": "riset-loh-ya"}

ACADEMIC_THEME: dict[str, Any] = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Calibri", "DejaVu Sans", "Arial"],
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.titlepad": 10,
    "axes.labelsize": 10,
    "axes.labelcolor": "#1A1A1A",
    "axes.edgecolor": "#404040",
    "axes.linewidth": 0.8,
    "axes.facecolor": "#FFFFFF",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#BFBFBF",
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "grid.alpha": 0.35,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "xtick.color": "#262626",
    "ytick.color": "#262626",
    "legend.fontsize": 8.5,
    "legend.frameon": True,
    "legend.facecolor": "#FFFFFF",
    "legend.edgecolor": "#D9D9D9",
    "figure.facecolor": "#FFFFFF",
    "savefig.facecolor": "#FFFFFF",
    "savefig.dpi": DPI,
    "path.simplify": False,
    "svg.hashsalt": "riset-loh-ya",
}


def _to_float_list(values: list[Any]) -> list[float]:
    out: list[float] = []
    for v in values:
        if v is None or v == "":
            continue
        try:
            fv = float(str(v).replace(",", "."))
            if math.isfinite(fv):
                out.append(fv)
        except ValueError:
            continue
    return out


def _read_csv_rows(csv_path: str) -> list[dict[str, str]]:
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _rankdata(arr):
    """Average-tie ranking in pure numpy (no scipy required)."""
    import numpy as np

    a = np.asarray(arr, dtype=float)
    order = np.argsort(a, kind="mergesort")
    sorted_a = a[order]
    n = len(a)
    ranks = np.empty(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and sorted_a[j + 1] == sorted_a[i]:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        ranks[order[i : j + 1]] = avg_rank
        i = j + 1
    return ranks


def _corr_matrix(cols: list[list[float]], method: str = "pearson"):
    """Compute deterministic Pearson or Spearman correlation matrix using pure numpy."""
    import numpy as np

    k = len(cols)
    mat = np.eye(k, dtype=float)
    m = method.lower()
    for i in range(k):
        for j in range(i + 1, k):
            xi = np.asarray(cols[i], dtype=float)
            xj = np.asarray(cols[j], dtype=float)
            n = min(len(xi), len(xj))
            xi, xj = xi[:n], xj[:n]
            valid = np.isfinite(xi) & np.isfinite(xj)
            xi, xj = xi[valid], xj[valid]
            if len(xi) < 2:
                r = float("nan")
            else:
                if m == "spearman":
                    xi = _rankdata(xi)
                    xj = _rankdata(xj)
                std_i = float(np.std(xi, ddof=1))
                std_j = float(np.std(xj, ddof=1))
                if std_i == 0.0 or std_j == 0.0:
                    r = 0.0
                else:
                    r = float(np.corrcoef(xi, xj)[0, 1])
            mat[i, j] = r
            mat[j, i] = r
    return mat


def _p_stars(p: float | None) -> str:
    if p is None or not math.isfinite(p):
        return ""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return ""


class ChartRenderer:
    """Render deterministic 300 DPI statistical charts sharing one immutable academic theme.

    Supported `kind` values:
      - `boxplot`
      - `correlation_heatmap` (alias: `heatmap`)
      - `regression` (alias: `scatter_regression`)
      - `bar` (single or grouped, vertical or horizontal)
      - `histogram`
      - `likert`
    """

    SUPPORTED_KINDS = (
        "boxplot",
        "correlation_heatmap",
        "heatmap",
        "regression",
        "scatter_regression",
        "bar",
        "histogram",
        "likert",
    )

    def __init__(self, warnings: list[str] | None = None) -> None:
        self.warnings = warnings if warnings is not None else []
        self.counter = 0

    def render(self, spec: dict, out_dir: str, name_hint: str = "chart") -> str | None:
        """Render a chart specification dict to a deterministic 300 DPI PNG inside out_dir."""
        if not isinstance(spec, dict):
            return None

        try:
            import matplotlib

            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            import numpy as np
        except ImportError:
            self.warnings.append(
                f"Chart '{spec.get('caption') or spec.get('title') or name_hint}' dilewati: "
                "pasang matplotlib (pip install matplotlib)."
            )
            return None

        os.makedirs(out_dir, exist_ok=True)
        self.counter += 1
        out_png = str(spec.get("output_path") or os.path.join(out_dir, f"{name_hint}_{self.counter}.png"))
        kind = str(spec.get("kind", "bar")).strip().lower()
        seed = int(spec.get("seed", 42))
        rng = np.random.default_rng(seed)

        with plt.rc_context(ACADEMIC_THEME):
            fig = None
            try:
                if kind == "boxplot":
                    fig = self._render_boxplot(plt, np, rng, spec)
                elif kind in ("correlation_heatmap", "heatmap"):
                    fig = self._render_correlation_heatmap(plt, np, spec)
                elif kind in ("regression", "scatter_regression"):
                    fig = self._render_regression(plt, np, spec)
                elif kind == "bar":
                    fig = self._render_bar(plt, np, spec)
                elif kind == "histogram":
                    fig = self._render_histogram(plt, np, spec)
                elif kind == "likert":
                    fig = self._render_likert(plt, np, spec)
                else:
                    self.warnings.append(
                        f"Jenis chart tidak dikenal: '{kind}'. Gunakan salah satu dari {self.SUPPORTED_KINDS}."
                    )
                    return None

                if fig is None:
                    self.warnings.append(f"Data chart '{kind}' kosong atau tidak valid.")
                    return None

                fig.tight_layout()
                fig.savefig(
                    out_png,
                    dpi=DPI,
                    format="png",
                    bbox_inches="tight",
                    pad_inches=0.12,
                    facecolor="#FFFFFF",
                    metadata=PNG_METADATA,
                )
                return out_png
            finally:
                if fig is not None:
                    plt.close(fig)

    # ------------------------------------------------------------------
    # Chart implementations
    # ------------------------------------------------------------------

    def _render_boxplot(self, plt, np, rng, spec: dict):
        groups: dict[str, list[float]] = {}
        if spec.get("csv"):
            rows = _read_csv_rows(str(spec["csv"]))
            gcol = str(spec["group_col"])
            vcol = str(spec["value_col"])
            for r in rows:
                g = str(r.get(gcol, "")).strip()
                vals = _to_float_list([r.get(vcol)])
                if g and vals:
                    groups.setdefault(g, []).extend(vals)
            ordered_keys = list(spec["order"]) if spec.get("order") else sorted(groups.keys())
            labels = [k for k in ordered_keys if k in groups]
            data = [groups[k] for k in labels]
        elif isinstance(spec.get("groups"), dict):
            raw_g = spec["groups"]
            ordered_keys = list(spec["order"]) if spec.get("order") else sorted(raw_g.keys())
            labels = [str(k) for k in ordered_keys if k in raw_g]
            data = [_to_float_list(raw_g[k]) for k in ordered_keys if k in raw_g]
        else:
            labels = [str(x) for x in spec.get("labels", [])]
            data = [_to_float_list(seq) for seq in spec.get("data", [])]

        pairs = [(lbl, d) for lbl, d in zip(labels, data) if len(d) > 0]
        if not pairs:
            return None
        labels = [p[0] for p in pairs]
        data = [p[1] for p in pairs]

        fig_w = float(spec.get("figsize", [max(5.5, 1.35 * len(labels) + 1.8), 4.2])[0])
        fig_h = float(spec.get("figsize", [6.4, 4.2])[1])
        fig, ax = plt.subplots(figsize=(fig_w, fig_h))

        bp = ax.boxplot(
            data,
            tick_labels=[f"{lbl}\n(n={len(d)})" for lbl, d in zip(labels, data)],
            patch_artist=True,
            showmeans=True,
            widths=0.52,
            medianprops={"color": "#1A1A1A", "linewidth": 1.6},
            meanprops={
                "marker": "D",
                "markerfacecolor": "#FFFFFF",
                "markeredgecolor": "#1A1A1A",
                "markersize": 5.5,
            },
            whiskerprops={"color": "#404040", "linewidth": 1.0},
            capprops={"color": "#404040", "linewidth": 1.0},
            flierprops={"marker": "o", "markersize": 4, "markerfacecolor": "#7F7F7F", "markeredgecolor": "none", "alpha": 0.6},
        )
        for idx, box in enumerate(bp["boxes"]):
            box.set_facecolor(PALETTE[idx % len(PALETTE)])
            box.set_alpha(0.75)
            box.set_edgecolor("#262626")
            box.set_linewidth(0.9)

        if spec.get("show_points", False):
            for idx, vals in enumerate(data, start=1):
                jitter = rng.uniform(-0.14, 0.14, size=len(vals))
                ax.scatter(
                    np.full(len(vals), idx, dtype=float) + jitter,
                    vals,
                    s=14,
                    color="#1A1A1A",
                    alpha=0.35,
                    zorder=3,
                    linewidths=0,
                )

        ax.xaxis.grid(False)
        if spec.get("title"):
            ax.set_title(str(spec["title"]))
        if spec.get("xlabel"):
            ax.set_xlabel(str(spec["xlabel"]))
        if spec.get("ylabel"):
            ax.set_ylabel(str(spec["ylabel"]))

        from matplotlib.lines import Line2D

        handles = [
            Line2D([0], [0], color="#1A1A1A", lw=1.6, label="Median"),
            Line2D([0], [0], marker="D", color="none", markerfacecolor="#FFFFFF", markeredgecolor="#1A1A1A", markersize=5.5, label="Mean"),
        ]
        ax.legend(handles=handles, loc="best")
        return fig

    def _render_correlation_heatmap(self, plt, np, spec: dict):
        method = str(spec.get("method", "pearson")).lower()
        p_matrix = spec.get("p_matrix")

        if spec.get("matrix") is not None:
            mat = np.asarray(spec["matrix"], dtype=float)
            labels = [str(x) for x in spec.get("labels", [f"V{i+1}" for i in range(mat.shape[0])])]
        elif spec.get("csv"):
            rows = _read_csv_rows(str(spec["csv"]))
            cols_names = [str(c) for c in spec.get("columns", [])]
            if not cols_names and rows:
                cols_names = sorted(rows[0].keys())
            labels = [str(x) for x in spec.get("labels", cols_names)]
            col_data = [_to_float_list([r.get(c) for r in rows]) for c in cols_names]
            mat = _corr_matrix(col_data, method=method)
        elif isinstance(spec.get("data"), dict):
            raw = spec["data"]
            labels = list(spec["order"]) if spec.get("order") else sorted(raw.keys())
            col_data = [_to_float_list(raw[k]) for k in labels]
            mat = _corr_matrix(col_data, method=method)
        else:
            return None

        n = mat.shape[0]
        if n == 0:
            return None

        lower_only = bool(spec.get("lower_triangle", False))
        plot_mat = mat.copy()
        mask = np.zeros_like(plot_mat, dtype=bool)
        if lower_only:
            mask[np.triu_indices(n, k=1)] = True
            plot_mat = np.ma.array(plot_mat, mask=mask)

        side = max(4.8, 0.92 * n + 1.8)
        fig_w, fig_h = spec.get("figsize", [side + 0.6, side])
        fig, ax = plt.subplots(figsize=(float(fig_w), float(fig_h)))
        ax.grid(False)

        cmap = plt.get_cmap("RdBu_r").copy()
        cmap.set_bad(color="#FFFFFF")
        im = ax.imshow(plot_mat, cmap=cmap, vmin=-1.0, vmax=1.0, aspect="equal")

        ax.set_xticks(np.arange(n))
        ax.set_yticks(np.arange(n))
        ax.set_xticklabels(labels, rotation=30, ha="right")
        ax.set_yticklabels(labels)
        for sp in ax.spines.values():
            sp.set_visible(False)

        ax.set_xticks(np.arange(-0.5, n, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, n, 1), minor=True)
        ax.grid(which="minor", color="#FFFFFF", linestyle="-", linewidth=1.2, alpha=1.0)
        ax.tick_params(which="minor", bottom=False, left=False)

        for i in range(n):
            for j in range(n):
                if mask[i, j]:
                    continue
                val = float(mat[i, j])
                if not math.isfinite(val):
                    txt = "N/A"
                    color = "#404040"
                else:
                    stars = ""
                    if p_matrix is not None:
                        try:
                            stars = _p_stars(float(p_matrix[i][j]))
                        except Exception:
                            stars = ""
                    txt = f"{val:.2f}{stars}"
                    color = "#FFFFFF" if abs(val) >= 0.55 else "#1A1A1A"
                ax.text(j, i, txt, ha="center", va="center", color=color, fontsize=8.5, fontweight="bold" if abs(val) >= 0.5 else "normal")

        cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label(f"Koefisien Korelasi ({method.capitalize()})", fontsize=9)
        cbar.outline.set_linewidth(0.6)

        if spec.get("title"):
            ax.set_title(str(spec["title"]))
        return fig

    def _render_regression(self, plt, np, spec: dict):
        if spec.get("csv"):
            rows = _read_csv_rows(str(spec["csv"]))
            x_raw = [r.get(str(spec["x_col"])) for r in rows]
            y_raw = [r.get(str(spec["y_col"])) for r in rows]
        else:
            x_raw = spec.get("x", [])
            y_raw = spec.get("y", [])

        pairs = []
        for xv, yv in zip(x_raw, y_raw):
            fx = _to_float_list([xv])
            fy = _to_float_list([yv])
            if fx and fy:
                pairs.append((fx[0], fy[0]))
        if len(pairs) < 2:
            return None

        x = np.asarray([p[0] for p in pairs], dtype=float)
        y = np.asarray([p[1] for p in pairs], dtype=float)
        n = len(x)

        slope, intercept = np.polyfit(x, y, 1)
        y_hat = intercept + slope * x
        ss_res = float(np.sum((y - y_hat) ** 2))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

        fig_w, fig_h = spec.get("figsize", [6.4, 4.4])
        fig, ax = plt.subplots(figsize=(float(fig_w), float(fig_h)))

        ax.scatter(x, y, color=PALETTE[0], alpha=0.72, s=34, edgecolors="#FFFFFF", linewidths=0.5, label="Observasi", zorder=3)

        x_line = np.linspace(float(np.min(x)), float(np.max(x)), 200)
        y_line = intercept + slope * x_line
        ax.plot(x_line, y_line, color=PALETTE[2], linewidth=2.0, label="Garis Regresi OLS", zorder=4)

        if bool(spec.get("show_ci", True)) and n > 2:
            s_err = math.sqrt(max(0.0, ss_res / (n - 2)))
            x_mean = float(np.mean(x))
            sxx = float(np.sum((x - x_mean) ** 2))
            if sxx > 0:
                se_line = s_err * np.sqrt((1.0 / n) + ((x_line - x_mean) ** 2) / sxx)
                t_crit = 1.96 if n > 30 else 2.09
                ax.fill_between(
                    x_line,
                    y_line - t_crit * se_line,
                    y_line + t_crit * se_line,
                    color=PALETTE[2],
                    alpha=0.16,
                    linewidth=0,
                    label="95% CI",
                    zorder=2,
                )

        sign = "+" if intercept >= 0 else "-"
        stats_lines = [
            f"y = {slope:.3f}x {sign} {abs(intercept):.3f}",
            f"R² = {r2:.3f}",
            f"n = {n}",
        ]
        ax.text(
            0.03,
            0.96,
            "\n".join(stats_lines),
            transform=ax.transAxes,
            va="top",
            ha="left",
            fontsize=8.5,
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFFFF", "edgecolor": "#D9D9D9", "alpha": 0.92},
        )

        if spec.get("title"):
            ax.set_title(str(spec["title"]))
        ax.set_xlabel(str(spec.get("xlabel", "X")))
        ax.set_ylabel(str(spec.get("ylabel", "Y")))
        ax.legend(loc="lower right")
        return fig

    def _render_bar(self, plt, np, spec: dict):
        labels = [str(x) for x in spec.get("labels", [])]
        horizontal = bool(spec.get("horizontal", False))
        series = spec.get("series")

        if isinstance(series, dict) and series:
            if not labels:
                return None
            keys = list(spec["order"]) if spec.get("order") else sorted(series.keys())
            vals_mat = [_to_float_list(series[k]) for k in keys]
            n_grp = len(labels)
            n_ser = len(keys)
            x = np.arange(n_grp, dtype=float)
            width = min(0.8 / max(n_ser, 1), 0.34)
            fig_w, fig_h = spec.get("figsize", [max(6.2, 1.15 * n_grp + 1.8), 4.2])
            fig, ax = plt.subplots(figsize=(float(fig_w), float(fig_h)))

            for si, (k, vals) in enumerate(zip(keys, vals_mat)):
                offset = (si - (n_ser - 1) / 2.0) * width
                errs = None
                if isinstance(spec.get("errors"), dict) and k in spec["errors"]:
                    errs = _to_float_list(spec["errors"][k])[: len(vals)]
                color = PALETTE[si % len(PALETTE)]
                if horizontal:
                    bars = ax.barh(x + offset, vals[:n_grp], height=width, xerr=errs, color=color, edgecolor="#262626", linewidth=0.6, label=str(k), capsize=3)
                    for b in bars:
                        w = b.get_width()
                        ax.text(w, b.get_y() + b.get_height() / 2, f" {w:.2f}" if isinstance(w, float) and not w.is_integer() else f" {int(w)}", va="center", ha="left", fontsize=7.8)
                else:
                    bars = ax.bar(x + offset, vals[:n_grp], width=width, yerr=errs, color=color, edgecolor="#262626", linewidth=0.6, label=str(k), capsize=3)
                    for b in bars:
                        h = b.get_height()
                        ax.text(b.get_x() + b.get_width() / 2, h, f"{h:.2f}" if not float(h).is_integer() else f"{int(h)}", ha="center", va="bottom", fontsize=7.8)

            if horizontal:
                ax.set_yticks(x)
                ax.set_yticklabels(labels)
                ax.yaxis.grid(False)
            else:
                ax.set_xticks(x)
                ax.set_xticklabels(labels)
                ax.xaxis.grid(False)
            ax.legend(loc="best")
        else:
            values = _to_float_list(spec.get("values", []))
            if not labels or not values:
                return None
            n = min(len(labels), len(values))
            labels, values = labels[:n], values[:n]
            errs = _to_float_list(spec["errors"])[:n] if spec.get("errors") else None
            x = np.arange(n, dtype=float)
            fig_w, fig_h = spec.get("figsize", [max(5.8, 1.0 * n + 1.8), 4.0])
            fig, ax = plt.subplots(figsize=(float(fig_w), float(fig_h)))
            colors = [PALETTE[i % len(PALETTE)] for i in range(n)] if spec.get("multi_color", False) else PALETTE[0]
            if horizontal:
                bars = ax.barh(x, values, xerr=errs, color=colors, edgecolor="#262626", linewidth=0.6, height=0.58, capsize=3)
                ax.set_yticks(x)
                ax.set_yticklabels(labels)
                ax.yaxis.grid(False)
                for b in bars:
                    w = b.get_width()
                    ax.text(w, b.get_y() + b.get_height() / 2, f" {w:.2f}" if not float(w).is_integer() else f" {int(w)}", va="center", ha="left", fontsize=8.2)
            else:
                bars = ax.bar(x, values, yerr=errs, color=colors, edgecolor="#262626", linewidth=0.6, width=0.58, capsize=3)
                ax.set_xticks(x)
                ax.set_xticklabels(labels)
                ax.xaxis.grid(False)
                for b in bars:
                    h = b.get_height()
                    ax.text(b.get_x() + b.get_width() / 2, h, f"{h:.2f}" if not float(h).is_integer() else f"{int(h)}", ha="center", va="bottom", fontsize=8.2)

        if spec.get("title"):
            ax.set_title(str(spec["title"]))
        if spec.get("xlabel"):
            ax.set_xlabel(str(spec["xlabel"]))
        if spec.get("ylabel"):
            ax.set_ylabel(str(spec["ylabel"]))
        return fig

    def _render_histogram(self, plt, np, spec: dict):
        if spec.get("csv"):
            rows = _read_csv_rows(str(spec["csv"]))
            vals = _to_float_list([r.get(str(spec["column"])) for r in rows])
        else:
            vals = _to_float_list(spec.get("values", []))
        if len(vals) < 2:
            return None

        arr = np.asarray(vals, dtype=float)
        bins = int(spec.get("bins", 10))
        show_normal = bool(spec.get("show_normal", True))
        mean = float(np.mean(arr))
        sd = float(np.std(arr, ddof=1))
        med = float(np.median(arr))

        fig_w, fig_h = spec.get("figsize", [6.2, 4.1])
        fig, ax = plt.subplots(figsize=(float(fig_w), float(fig_h)))

        ax.hist(arr, bins=bins, density=show_normal, color=PALETTE[1], alpha=0.72, edgecolor="#262626", linewidth=0.7, label="Distribusi Data")

        if show_normal and sd > 0:
            xs = np.linspace(float(np.min(arr)), float(np.max(arr)), 240)
            pdf = (1.0 / (sd * math.sqrt(2.0 * math.pi))) * np.exp(-0.5 * ((xs - mean) / sd) ** 2)
            ax.plot(xs, pdf, color=PALETTE[2], linewidth=2.0, label="Kurva Normal")

        ax.axvline(mean, color=PALETTE[0], linestyle="-", linewidth=1.4, label=f"Mean ({mean:.2f})")
        ax.axvline(med, color=PALETTE[3], linestyle="--", linewidth=1.4, label=f"Median ({med:.2f})")

        ax.text(
            0.97,
            0.95,
            f"n = {len(arr)}\nMean = {mean:.2f}\nSD = {sd:.2f}\nMedian = {med:.2f}",
            transform=ax.transAxes,
            va="top",
            ha="right",
            fontsize=8.2,
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFFFF", "edgecolor": "#D9D9D9", "alpha": 0.92},
        )

        if spec.get("title"):
            ax.set_title(str(spec["title"]))
        ax.set_xlabel(str(spec.get("xlabel", "Nilai")))
        ax.set_ylabel(str(spec.get("ylabel", "Densitas" if show_normal else "Frekuensi")))
        ax.legend(loc="upper left")
        return fig

    def _render_likert(self, plt, np, spec: dict):
        items = [str(x) for x in spec.get("items", [])]
        counts = spec.get("counts", [])
        if not items or not counts:
            return None

        scale_labels = [str(x) for x in spec.get("scale_labels", LIKERT_DEFAULT_LABELS)]
        mat = np.asarray([[float(v) for v in row] for row in counts], dtype=float)
        if mat.ndim != 2 or mat.shape[0] != len(items):
            return None

        row_sums = mat.sum(axis=1, keepdims=True)
        row_sums[row_sums == 0] = 1.0
        pct = (mat / row_sums) * 100.0
        n_levels = mat.shape[1]

        fig_w, fig_h = spec.get("figsize", [7.2, max(3.6, 0.58 * len(items) + 1.8)])
        fig, ax = plt.subplots(figsize=(float(fig_w), float(fig_h)))

        y = np.arange(len(items), dtype=float)
        left = np.zeros(len(items), dtype=float)
        for lv in range(n_levels):
            vals = pct[:, lv]
            color = LIKERT_COLORS[lv] if lv < len(LIKERT_COLORS) else PALETTE[lv % len(PALETTE)]
            lbl = scale_labels[lv] if lv < len(scale_labels) else str(lv + 1)
            ax.barh(y, vals, left=left, height=0.62, color=color, edgecolor="#FFFFFF", linewidth=0.8, label=lbl)
            for ri, v in enumerate(vals):
                if v >= 8.0:
                    txt_color = "#FFFFFF" if color in ("#C0392B", "#1F4E79", "#E67E22") else "#1A1A1A"
                    ax.text(left[ri] + v / 2.0, ri, f"{v:.0f}%", ha="center", va="center", color=txt_color, fontsize=8.0, fontweight="bold")
            left += vals

        ax.set_yticks(y)
        ax.set_yticklabels(items)
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xlabel("Persentase Responden (%)")
        ax.yaxis.grid(False)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=min(n_levels, 5))

        if spec.get("title"):
            ax.set_title(str(spec["title"]))
        return fig
