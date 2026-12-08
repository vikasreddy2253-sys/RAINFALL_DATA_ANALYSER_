"""
Tiny chart helpers that draw SVG charts in pure Python.
The server sends finished SVG inside the HTML page, so no JavaScript library is needed.
"""

import math
from html import escape
from typing import List, Optional

from markupsafe import Markup

W, H = 640, 300
LEFT, RIGHT, TOP, BOTTOM = 52, 16, 16, 44


def _nice_max(value: float) -> float:
    if value <= 0:
        return 1.0
    mag = 10 ** math.floor(math.log10(value))
    for m in (1, 2, 2.5, 5, 10):
        if value <= m * mag:
            return m * mag
    return 10 * mag


def _frame(top: float):
    """Gridlines and y-axis labels. Returns (svg_parts, y_function)."""
    plot_h = H - TOP - BOTTOM
    y = lambda v: TOP + plot_h - v / top * plot_h
    parts = []
    for i in range(5):
        v = top * i / 4
        parts.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="grid"/>')
        parts.append(f'<text x="{LEFT - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{v:.0f}</text>')
    return parts, y


def bar_chart(labels: List[str], values: List[float], highlight: Optional[int] = None,
              unit: str = "mm") -> Markup:
    top = _nice_max(max(values) if values else 1)
    parts, y = _frame(top)
    n = len(values)
    slot = (W - LEFT - RIGHT) / n
    bw = slot * 0.62
    for i, (lab, v) in enumerate(zip(labels, values)):
        x = LEFT + i * slot + (slot - bw) / 2
        cls = "bar hi" if i == highlight else "bar"
        parts.append(
            f'<rect x="{x:.1f}" y="{y(v):.1f}" width="{bw:.1f}" height="{y(0) - y(v):.1f}" rx="5" class="{cls}">'
            f"<title>{escape(lab)}: {v:.0f} {unit}</title></rect>"
        )
        parts.append(f'<text x="{x + bw / 2:.1f}" y="{H - 22}" text-anchor="middle">{escape(lab)}</text>')
    return Markup(f'<svg viewBox="0 0 {W} {H}" role="img" class="chart">{"".join(parts)}</svg>')


def line_chart(xs: List[int], ys: List[float], average: Optional[float] = None) -> Markup:
    top = _nice_max(max(ys + ([average] if average else [])))
    parts, y = _frame(top)
    n = len(xs)
    px = lambda i: LEFT + (W - LEFT - RIGHT) * (i / (n - 1) if n > 1 else 0.5)
    if average:
        parts.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{y(average):.1f}" y2="{y(average):.1f}" class="avg"/>')
        parts.append(f'<text x="{W - RIGHT}" y="{y(average) - 6:.1f}" text-anchor="end" class="avgtxt">average {average:.0f} mm</text>')
    points = " ".join(f"{px(i):.1f},{y(v):.1f}" for i, v in enumerate(ys))
    parts.append(f'<polyline points="{points}" class="line"/>')
    for i, (xv, v) in enumerate(zip(xs, ys)):
        parts.append(f'<circle cx="{px(i):.1f}" cy="{y(v):.1f}" r="4.5" class="dot"><title>{xv}: {v:.0f} mm</title></circle>')
        parts.append(f'<text x="{px(i):.1f}" y="{H - 22}" text-anchor="middle">{xv}</text>')
    return Markup(f'<svg viewBox="0 0 {W} {H}" role="img" class="chart">{"".join(parts)}</svg>')
