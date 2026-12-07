"""Hierarchical diagram renderer: Mermaid CLI (mmdc) -> Graphviz (dot) -> Pure-Python Pillow."""

from __future__ import annotations

import math
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path


class DiagramRenderer:
    """Render hypothesis models, flowcharts, Mermaid, or DOT diagrams to PNG images.

    Resolution hierarchy:
      1. External `mmdc` (Mermaid CLI)
      2. External `dot` (Graphviz)
      3. Pure-Python `Pillow` renderer (automatic fallback when CLI tools are unavailable)
    """

    def __init__(self, warnings: list[str] | None = None) -> None:
        self.warnings = warnings if warnings is not None else []
        self.counter = 0
        self.last_engines: list[str] = []

    def render(self, spec: dict, out_dir: str, name_hint: str = "diagram") -> str | None:
        """Render a diagram specification dict to a PNG file path inside out_dir."""
        if not isinstance(spec, dict):
            return None

        os.makedirs(out_dir, exist_ok=True)
        self.counter += 1
        out_png = os.path.join(out_dir, f"{name_hint}_{self.counter}.png")
        kind = spec.get("kind", "flowchart").lower()
        preferred = spec.get("engine", "auto").lower()

        mmd_code = self._to_mermaid(spec)
        dot_code = self._to_dot(spec)

        # Tier 1: Opsi 2a — Mermaid CLI (`mmdc`)
        if preferred in ("auto", "mmdc", "mermaid") and mmd_code and shutil.which("mmdc"):
            if self._run_mmdc(mmd_code, out_png):
                self.last_engines.append("mmdc")
                return out_png

        # Tier 2: Opsi 2b — Graphviz (`dot`)
        if preferred in ("auto", "dot", "graphviz") and dot_code and shutil.which("dot"):
            if self._run_dot(dot_code, out_png):
                self.last_engines.append("dot")
                return out_png

        # Tier 3: Opsi 1 — Pure Python Pillow fallback
        if preferred in ("auto", "pillow", "python") or preferred in ("mmdc", "mermaid", "dot", "graphviz"):
            if self._render_pillow(spec, kind, out_png):
                self.last_engines.append("pillow")
                return out_png

        self.warnings.append(
            f"Diagram '{spec.get('caption') or name_hint}' dilewati: pasang 'mmdc', 'graphviz' (dot), atau 'Pillow' (pip install Pillow)."
        )
        return None

    # ------------------------------------------------------------------
    # Tier 1 & 2: Mermaid / DOT synthesis + CLI execution
    # ------------------------------------------------------------------

    @staticmethod
    def _escape_label(text: str) -> str:
        return str(text).replace('"', "'").replace("\n", " ")

    def _to_mermaid(self, spec: dict) -> str:
        kind = spec.get("kind", "flowchart").lower()
        if kind == "mermaid":
            return str(spec.get("code", ""))
        if kind == "dot":
            return ""
        if kind == "hypothesis_model":
            ivs = spec.get("iv", [])
            meds = spec.get("mediators", [])
            dvs = spec.get("dv", [])
            hyps = spec.get("hypotheses", [])
            lines = ["flowchart LR"]
            node_ids: dict[str, str] = {}
            for idx, item in enumerate(ivs + meds + dvs):
                label = item if isinstance(item, str) else item.get("label", str(item))
                nid = (item.get("id") if isinstance(item, dict) else None) or f"N{idx}"
                node_ids[label] = nid
                node_ids[nid] = nid
                lines.append(f'  {nid}["{self._escape_label(label)}"]')
            for h in hyps:
                src = node_ids.get(h.get("from", ""), h.get("from", ""))
                dst = node_ids.get(h.get("to", ""), h.get("to", ""))
                lbl = self._escape_label(h.get("label", ""))
                edge = f'-->|"{lbl}"|' if lbl else "-->"
                if src and dst:
                    lines.append(f"  {src} {edge} {dst}")
            return "\n".join(lines)

        # flowchart
        direction = spec.get("direction", "TD").upper()
        steps = spec.get("steps", [])
        lines = [f"flowchart {direction}"]
        prev_id = None
        for idx, step in enumerate(steps):
            if isinstance(step, str):
                sid, lbl, nxts = f"S{idx}", step, []
            else:
                sid = step.get("id", f"S{idx}")
                lbl = step.get("label", sid)
                nxts = step.get("next", [])
            lines.append(f'  {sid}["{self._escape_label(lbl)}"]')
            if nxts:
                for nxt in nxts:
                    lines.append(f"  {sid} --> {nxt}")
            elif prev_id and isinstance(step, str):
                lines.append(f"  {prev_id} --> {sid}")
            elif prev_id and not isinstance(step, str) and "next" not in step:
                lines.append(f"  {prev_id} --> {sid}")
            prev_id = sid
        return "\n".join(lines)

    def _to_dot(self, spec: dict) -> str:
        kind = spec.get("kind", "flowchart").lower()
        if kind == "dot":
            return str(spec.get("code", ""))
        if kind == "mermaid":
            nodes, edges, direction = self._parse_mermaid_simple(str(spec.get("code", "")))
        elif kind == "hypothesis_model":
            ivs = spec.get("iv", [])
            meds = spec.get("mediators", [])
            dvs = spec.get("dv", [])
            hyps = spec.get("hypotheses", [])
            nodes = {}
            for idx, item in enumerate(ivs + meds + dvs):
                lbl = item if isinstance(item, str) else item.get("label", str(item))
                nid = (item.get("id") if isinstance(item, dict) else None) or f"N{idx}"
                nodes[nid] = lbl
                nodes.setdefault(lbl, lbl)
            edges = [(h.get("from", ""), h.get("to", ""), h.get("label", "")) for h in hyps]
            # Normalize edges to IDs when labels were given
            rev = {v: k for k, v in nodes.items() if k.startswith("N") or any(isinstance(i, dict) and i.get("id") == k for i in ivs + meds + dvs)}
            edges = [(rev.get(s, s), rev.get(d, d), l) for s, d, l in edges]
            direction = "LR"
        else:
            direction = spec.get("direction", "TD").upper()
            nodes, edges = self._extract_flowchart_graph(spec)

        rankdir = "LR" if direction in ("LR", "RL") else "TB"
        lines = [
            "digraph G {",
            f'  rankdir={rankdir}; graph [dpi=200, bgcolor="white", pad="0.25", nodesep="0.45", ranksep="0.75"];',
            '  node [shape=box, style="rounded,filled", fillcolor="#F8FAFC", color="#1E3A8A", fontname="Calibri", fontsize=11, margin="0.22,0.14"];',
            '  edge [color="#334155", fontname="Calibri", fontsize=10];',
        ]
        for nid, lbl in nodes.items():
            lines.append(f'  "{self._escape_label(nid)}" [label="{self._escape_label(lbl)}"];')
        for src, dst, lbl in edges:
            attr = f' [label=" {self._escape_label(lbl)} "]' if lbl else ""
            lines.append(f'  "{self._escape_label(src)}" -> "{self._escape_label(dst)}"{attr};')
        lines.append("}")
        return "\n".join(lines)

    @staticmethod
    def _run_mmdc(code: str, out_png: str) -> bool:
        mmdc = shutil.which("mmdc")
        if not mmdc:
            return False
        with tempfile.NamedTemporaryFile("w", suffix=".mmd", delete=False, encoding="utf-8") as tmp:
            tmp.write(code)
            tmp_path = tmp.name
        try:
            res = subprocess.run(
                [mmdc, "-i", tmp_path, "-o", out_png, "-s", "2", "-b", "white"],
                capture_output=True,
                timeout=45,
                check=False,
            )
            return res.returncode == 0 and os.path.exists(out_png)
        except Exception:
            return False
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    @staticmethod
    def _run_dot(code: str, out_png: str) -> bool:
        dot = shutil.which("dot")
        if not dot:
            return False
        with tempfile.NamedTemporaryFile("w", suffix=".dot", delete=False, encoding="utf-8") as tmp:
            tmp.write(code)
            tmp_path = tmp.name
        try:
            res = subprocess.run(
                [dot, "-Tpng", "-Gdpi=200", tmp_path, "-o", out_png],
                capture_output=True,
                timeout=30,
                check=False,
            )
            return res.returncode == 0 and os.path.exists(out_png)
        except Exception:
            return False
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    # ------------------------------------------------------------------
    # Tier 3: Pure-Python Pillow fallback renderer
    # ------------------------------------------------------------------

    @staticmethod
    def _load_font(size: int, bold: bool = False):
        from PIL import ImageFont

        candidates = (
            [r"C:\Windows\Fonts\calibrib.ttf", r"C:\Windows\Fonts\arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
            if bold
            else [r"C:\Windows\Fonts\calibri.ttf", r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
        )
        for path in candidates:
            if os.path.exists(path):
                return ImageFont.truetype(path, size=size)
        return ImageFont.load_default(size=size)

    def _render_pillow(self, spec: dict, kind: str, out_png: str) -> bool:
        try:
            from PIL import Image, ImageDraw
        except ImportError:
            return False

        if kind == "hypothesis_model":
            return self._pillow_hypothesis_model(spec, out_png, Image, ImageDraw)
        if kind in ("mermaid", "dot"):
            nodes, edges, direction = (
                self._parse_mermaid_simple(str(spec.get("code", "")))
                if kind == "mermaid"
                else self._parse_dot_simple(str(spec.get("code", "")))
            )
            return self._pillow_layered_flow(nodes, edges, direction, out_png, Image, ImageDraw)

        nodes, edges = self._extract_flowchart_graph(spec)
        direction = spec.get("direction", "TD").upper()
        return self._pillow_layered_flow(nodes, edges, direction, out_png, Image, ImageDraw)

    @staticmethod
    def _extract_flowchart_graph(spec: dict) -> tuple[dict[str, str], list[tuple[str, str, str]]]:
        nodes: dict[str, str] = {}
        edges: list[tuple[str, str, str]] = []
        steps = spec.get("steps", [])
        prev_id = None
        for idx, step in enumerate(steps):
            if isinstance(step, str):
                sid, lbl, nxts = f"S{idx}", step, []
            else:
                sid = step.get("id", f"S{idx}")
                lbl = step.get("label", sid)
                nxts = step.get("next", [])
            nodes[sid] = lbl
            if nxts:
                for n in nxts:
                    if isinstance(n, dict):
                        edges.append((sid, n.get("to", ""), n.get("label", "")))
                    else:
                        edges.append((sid, str(n), ""))
            elif prev_id and (isinstance(step, str) or "next" not in step):
                edges.append((prev_id, sid, ""))
            prev_id = sid
        return nodes, edges

    @staticmethod
    def _parse_mermaid_node(token: str) -> tuple[str, str] | None:
        m = re.match(
            r'^\s*([A-Za-z0-9_]+)(?:\s*(?:\[\("([^"]+)"\)\]|\[([^\]]+)\]|\("([^"]+)"\)|\(([^)]+)\)|\{([^}]+)\}))?\s*$',
            token,
        )
        if not m:
            return None
        nid = m.group(1)
        raw_lbl = next((g for g in m.groups()[1:] if g is not None), nid)
        lbl = raw_lbl.strip().strip('"').strip("'")
        return nid, (lbl or nid)

    @classmethod
    def _parse_mermaid_simple(cls, code: str) -> tuple[dict[str, str], list[tuple[str, str, str]], str]:
        nodes: dict[str, str] = {}
        edges: list[tuple[str, str, str]] = []
        direction = "TD"
        m_dir = re.search(r"(?:flowchart|graph)\s+(TD|TB|LR|RL)", code, re.IGNORECASE)
        if m_dir:
            direction = m_dir.group(1).upper()

        edge_split = re.compile(r'\s*-+>\s*(?:\|"?([^"|]+)"?\|\s*)?')
        for raw_line in code.splitlines():
            line = raw_line.strip().rstrip(";")
            if not line or line.startswith(("%%", "flowchart", "graph", "style", "classDef")):
                continue
            parts = edge_split.split(line)
            if len(parts) >= 3:
                for idx in range(0, len(parts) - 2, 2):
                    left = cls._parse_mermaid_node(parts[idx])
                    right = cls._parse_mermaid_node(parts[idx + 2])
                    elbl = (parts[idx + 1] or "").strip()
                    if left and right:
                        nodes.setdefault(left[0], left[1])
                        nodes.setdefault(right[0], right[1])
                        edges.append((left[0], right[0], elbl))
                continue
            single = cls._parse_mermaid_node(line)
            if single:
                nodes[single[0]] = single[1]
        return nodes, edges, direction

    @staticmethod
    def _parse_dot_simple(code: str) -> tuple[dict[str, str], list[tuple[str, str, str]], str]:
        nodes: dict[str, str] = {}
        edges: list[tuple[str, str, str]] = []
        direction = "LR" if re.search(r'rankdir\s*=\s*"?LR"?', code, re.IGNORECASE) else "TD"
        for m in re.finditer(r'["\']?([A-Za-z0-9_]+)["\']?\s*\[[^\]]*label\s*=\s*"([^"]+)"', code):
            if "->" not in code[max(0, m.start() - 25):m.start()]:
                nodes[m.group(1)] = m.group(2)
        for m in re.finditer(r'["\']?([A-Za-z0-9_]+)["\']?\s*->\s*["\']?([A-Za-z0-9_]+)["\']?(?:\s*\[[^\]]*label\s*=\s*"([^"]+)"[^\]]*\])?', code):
            s, d, lbl = m.group(1), m.group(2), (m.group(3) or "").strip()
            nodes.setdefault(s, s)
            nodes.setdefault(d, d)
            edges.append((s, d, lbl))
        return nodes, edges, direction

    @staticmethod
    def _draw_arrow(draw, x1: float, y1: float, x2: float, y2: float, color: str, width: int = 3, label: str = "", font=None) -> None:
        draw.line([(x1, y1), (x2, y2)], fill=color, width=width)
        angle = math.atan2(y2 - y1, x2 - x1)
        head_len = 14
        p1 = (x2 - head_len * math.cos(angle - math.pi / 7), y2 - head_len * math.sin(angle - math.pi / 7))
        p2 = (x2 - head_len * math.cos(angle + math.pi / 7), y2 - head_len * math.sin(angle + math.pi / 7))
        draw.polygon([(x2, y2), p1, p2], fill=color)
        if label and font is not None:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            bbox = draw.textbbox((0, 0), label, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            pad_x, pad_y = 10, 4
            draw.rounded_rectangle(
                [mx - tw / 2 - pad_x, my - th / 2 - pad_y, mx + tw / 2 + pad_x, my + th / 2 + pad_y],
                radius=8,
                fill="#FFFFFF",
                outline="#CBD5E1",
                width=2,
            )
            draw.text((mx - tw / 2, my - th / 2 - 2), label, fill="#0F172A", font=font)

    def _pillow_hypothesis_model(self, spec: dict, out_png: str, Image, ImageDraw) -> bool:
        def norm(items):
            res = []
            for idx, it in enumerate(items):
                if isinstance(it, str):
                    res.append((it, it))
                else:
                    lbl = it.get("label", f"V{idx}")
                    res.append((it.get("id", lbl), lbl))
            return res

        ivs = norm(spec.get("iv", []))
        meds = norm(spec.get("mediators", []))
        dvs = norm(spec.get("dv", []))
        columns = [c for c in (ivs, meds, dvs) if c]
        if not columns:
            return False

        font = self._load_font(22, bold=True)
        font_edge = self._load_font(18, bold=True)
        box_w, box_h = 300, 92
        col_gap = 200
        row_gap = 40
        pad = 60

        max_rows = max(len(c) for c in columns)
        width = pad * 2 + len(columns) * box_w + max(0, len(columns) - 1) * col_gap
        height = max(320, pad * 2 + max_rows * box_h + max(0, max_rows - 1) * row_gap)

        img = Image.new("RGB", (width, height), "white")
        draw = ImageDraw.Draw(img)

        centers: dict[str, tuple[float, float, float, float]] = {}
        for ci, col in enumerate(columns):
            col_h = len(col) * box_h + max(0, len(col) - 1) * row_gap
            y_start = (height - col_h) / 2
            x0 = pad + ci * (box_w + col_gap)
            for ri, (nid, lbl) in enumerate(col):
                y0 = y_start + ri * (box_h + row_gap)
                x1, y1 = x0 + box_w, y0 + box_h
                draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill="#EFF6FF" if ci < len(columns) - 1 else "#ECFDF5", outline="#1E3A8A" if ci < len(columns) - 1 else "#047857", width=3)
                wrapped = "\n".join(textwrap.wrap(lbl, width=22))
                draw.multiline_text(((x0 + x1) / 2, (y0 + y1) / 2), wrapped, fill="#0F172A", font=font, anchor="mm", align="center")
                centers[nid] = (x0, y0, x1, y1)
                centers[lbl] = (x0, y0, x1, y1)

        for h in spec.get("hypotheses", []):
            src_box = centers.get(h.get("from", ""))
            dst_box = centers.get(h.get("to", ""))
            if src_box and dst_box:
                self._draw_arrow(
                    draw,
                    src_box[2] + 2,
                    (src_box[1] + src_box[3]) / 2,
                    dst_box[0] - 4,
                    (dst_box[1] + dst_box[3]) / 2,
                    color="#1E293B",
                    width=3,
                    label=h.get("label", ""),
                    font=font_edge,
                )

        img.save(out_png)
        return True

    def _pillow_layered_flow(
        self,
        nodes: dict[str, str],
        edges: list[tuple[str, str, str]],
        direction: str,
        out_png: str,
        Image,
        ImageDraw,
    ) -> bool:
        if not nodes:
            return False

        # Compute topological layers via BFS longest-path rank
        order = list(nodes.keys())
        indeg = {n: 0 for n in order}
        adj: dict[str, list[str]] = {n: [] for n in order}
        for s, d, _ in edges:
            if s in nodes and d in nodes:
                adj[s].append(d)
                indeg[d] += 1

        rank = {n: 0 for n in order}
        queue = [n for n in order if indeg[n] == 0] or [order[0]]
        seen = 0
        while queue and seen < len(order) * 4:
            cur = queue.pop(0)
            seen += 1
            for nxt in adj[cur]:
                if rank[nxt] < rank[cur] + 1:
                    rank[nxt] = rank[cur] + 1
                    queue.append(nxt)

        max_rank = max(rank.values())
        layers: list[list[str]] = [[] for _ in range(max_rank + 1)]
        for n in order:
            layers[rank[n]].append(n)

        font = self._load_font(20, bold=True)
        font_edge = self._load_font(17, bold=False)
        horizontal = direction in ("LR", "RL")
        box_w, box_h = (250, 88) if horizontal else (460, 84)
        gap_x, gap_y = (130, 36) if horizontal else (40, 62)
        pad = 50

        max_per_layer = max(len(l) for l in layers)
        if horizontal:
            width = pad * 2 + len(layers) * box_w + max(0, len(layers) - 1) * gap_x
            height = max(240, pad * 2 + max_per_layer * box_h + max(0, max_per_layer - 1) * gap_y)
        else:
            width = max(560, pad * 2 + max_per_layer * box_w + max(0, max_per_layer - 1) * gap_x)
            height = pad * 2 + len(layers) * box_h + max(0, len(layers) - 1) * gap_y

        img = Image.new("RGB", (width, height), "white")
        draw = ImageDraw.Draw(img)
        coords: dict[str, tuple[float, float, float, float]] = {}

        for li, layer in enumerate(layers):
            if horizontal:
                x0 = pad + li * (box_w + gap_x)
                col_h = len(layer) * box_h + max(0, len(layer) - 1) * gap_y
                y_start = (height - col_h) / 2
                for ri, nid in enumerate(layer):
                    y0 = y_start + ri * (box_h + gap_y)
                    coords[nid] = (x0, y0, x0 + box_w, y0 + box_h)
            else:
                y0 = pad + li * (box_h + gap_y)
                row_w = len(layer) * box_w + max(0, len(layer) - 1) * gap_x
                x_start = (width - row_w) / 2
                for ci, nid in enumerate(layer):
                    x0 = x_start + ci * (box_w + gap_x)
                    coords[nid] = (x0, y0, x0 + box_w, y0 + box_h)

        for nid, (x0, y0, x1, y1) in coords.items():
            draw.rounded_rectangle([x0, y0, x1, y1], radius=12, fill="#F8FAFC", outline="#1E3A8A", width=3)
            wrap_w = 20 if horizontal else 36
            wrapped = "\n".join(textwrap.wrap(nodes[nid], width=wrap_w))
            draw.multiline_text(((x0 + x1) / 2, (y0 + y1) / 2), wrapped, fill="#0F172A", font=font, anchor="mm", align="center")

        for s, d, lbl in edges:
            if s not in coords or d not in coords:
                continue
            sx0, sy0, sx1, sy1 = coords[s]
            dx0, dy0, dx1, dy1 = coords[d]
            if horizontal:
                self._draw_arrow(draw, sx1 + 2, (sy0 + sy1) / 2, dx0 - 4, (dy0 + dy1) / 2, "#334155", 3, lbl, font_edge)
            else:
                self._draw_arrow(draw, (sx0 + sx1) / 2, sy1 + 2, (dx0 + dx1) / 2, dy0 - 4, "#334155", 3, lbl, font_edge)

        img.save(out_png)
        return True
