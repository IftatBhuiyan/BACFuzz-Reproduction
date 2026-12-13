#!/usr/bin/env python3
"""Generate dependency-free SVG figures for the BACFuzz quad poster."""

from __future__ import annotations

from html import escape
from pathlib import Path


OUT = Path(__file__).parents[1] / "deliverables" / "quad-chart-images"
W, H = 1800, 1200

NAVY = "#102A43"
BLUE = "#147DCC"
CYAN = "#18A4E0"
TEAL = "#16A394"
GOLD = "#E59B24"
RED = "#D9534F"
PURPLE = "#7656B6"
INK = "#243B53"
MUTED = "#627D98"
GRID = "#D9E2EC"
PAPER = "#F7FAFC"
WHITE = "#FFFFFF"


def base(title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<defs>",
        '<filter id="shadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#102A43" flood-opacity="0.12"/></filter>',
        '<marker id="arrow" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto"><path d="M0,0 L12,6 L0,12 z" fill="#147DCC"/></marker>',
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
        f'<rect x="0" y="0" width="{W}" height="18" fill="{CYAN}"/>',
        text(90, 92, title, 52, NAVY, 700),
        text(90, 142, subtitle, 24, MUTED, 400),
    ]


def text(x: float, y: float, value: str, size: int, color: str = INK, weight: int = 400,
         anchor: str = "start") -> str:
    return (
        f'<text x="{x}" y="{y}" font-family="Inter, Arial, sans-serif" '
        f'font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">'
        f'{escape(value)}</text>'
    )


def rect(x: float, y: float, width: float, height: float, fill: str = WHITE,
         stroke: str = GRID, radius: int = 24, shadow: bool = False) -> str:
    filt = ' filter="url(#shadow)"' if shadow else ""
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2"{filt}/>'
    )


def line(x1: float, y1: float, x2: float, y2: float, color: str = GRID,
         width: int = 2, arrow: bool = False, dash: str | None = None) -> str:
    marker = ' marker-end="url(#arrow)"' if arrow else ""
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
        f'stroke-width="{width}"{marker}{dashed}/>'
    )


def pill(parts: list[str], x: float, y: float, width: float, label: str, color: str) -> None:
    parts.append(rect(x, y, width, 48, fill=color, stroke=color, radius=24))
    parts.append(text(x + width / 2, y + 32, label, 20, WHITE, 700, "middle"))


def finish(parts: list[str], name: str) -> None:
    parts.append(text(1710, 1150, "BACFuzz reproduction · Dec. 13, 2026", 18, MUTED, 500, "end"))
    parts.append("</svg>")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text("\n".join(parts) + "\n", encoding="utf-8")


def pipeline() -> None:
    p = base(
        "BACFuzz reproduction pipeline",
        "How role-specific traffic becomes a permission-aware finding",
    )
    stages = [
        ("1", "MainDriver", "Browse each role", "Capture valid HTTP requests", BLUE),
        ("2", "Role corpus", "Requests grouped by role", "Shared parameter dictionary", CYAN),
        ("3", "DeepSeek analysis", "Label reference parameters", "Avoid tokens and nonces", PURPLE),
        ("4", "ActiveChecker", "BFLA: cross-role replay", "BOLA: reference mutation", GOLD),
        ("5", "SQL oracle", "Observe backend DML", "Match request to effect", TEAL),
        ("6", "Human validation", "Check intended permission", "Clean before / after replay", RED),
    ]
    box_w, box_h = 470, 250
    coords = [(90, 235), (665, 235), (1240, 235), (1240, 630), (665, 630), (90, 630)]
    for idx, ((num, heading, one, two, color), (x, y)) in enumerate(zip(stages, coords)):
        p.append(rect(x, y, box_w, box_h, shadow=True))
        p.append(f'<circle cx="{x + 54}" cy="{y + 58}" r="30" fill="{color}"/>')
        p.append(text(x + 54, y + 67, num, 24, WHITE, 700, "middle"))
        p.append(text(x + 98, y + 68, heading, 31, NAVY, 700))
        p.append(text(x + 42, y + 132, one, 23, INK, 500))
        p.append(text(x + 42, y + 176, two, 23, MUTED, 400))
        if idx < 2:
            p.append(line(x + box_w + 20, y + box_h / 2, coords[idx + 1][0] - 20, y + box_h / 2, BLUE, 6, True))
        elif idx == 2:
            p.append(line(x + box_w / 2, y + box_h + 24, x + box_w / 2, coords[3][1] - 24, BLUE, 6, True))
        elif idx in (3, 4):
            next_x = coords[idx + 1][0]
            p.append(line(x - 20, y + box_h / 2, next_x + box_w + 20, y + box_h / 2, BLUE, 6, True))

    p.append(rect(90, 1000, 1620, 82, fill="#E8F5FB", stroke="#B8E2F4", radius=18))
    p.append(text(900, 1052, "SQL evidence is necessary for effect — permission evidence is necessary for a vulnerability claim.", 25, NAVY, 700, "middle"))
    finish(p, "01_bacfuzz_pipeline.svg")


def reference_coverage() -> None:
    p = base(
        "DeepSeek reference-parameter coverage",
        "Saved-corpus reanalysis · 1,776 eligible requests · 0 model-call failures",
    )
    data = [
        ("CVE-2023-43663", 64), ("CVE-2023-46449", 2), ("CVE-2024-3139", 5),
        ("CVE-2024-40480", 3), ("CVE-2024-55232", 9), ("CVE-2024-7658", 30),
        ("CVE-2024-9082", 12), ("CVE-2025-0802", 6), ("CVE-2025-0843", 8),
        ("CVE-2025-3537", 0),
    ]
    x0, chart_w = 470, 1120
    y0, row_h = 235, 76
    for tick in range(0, 65, 10):
        x = x0 + chart_w * tick / 64
        p.append(line(x, y0 - 24, x, y0 + row_h * len(data) - 18, GRID, 2, False, "6 8"))
        p.append(text(x, y0 - 48, str(tick), 18, MUTED, 500, "middle"))
    for i, (label, value) in enumerate(data):
        y = y0 + i * row_h
        p.append(text(x0 - 30, y + 34, label, 22, INK, 600, "end"))
        p.append(rect(x0, y + 4, chart_w, 42, fill="#E9F2F8", stroke="#E9F2F8", radius=12))
        width = chart_w * value / 64
        if width:
            p.append(rect(x0, y + 4, width, 42, fill=CYAN if value < 30 else BLUE, stroke="none", radius=12))
        p.append(text(x0 + max(width + 16, 16), y + 34, str(value), 21, NAVY, 700))

    p.append(rect(90, 1015, 1620, 92, fill=WHITE, stroke=GRID, radius=18, shadow=True))
    p.append(text(300, 1073, "139", 36, BLUE, 700, "middle"))
    p.append(text(410, 1068, "files with references", 22, INK, 600))
    p.append(text(870, 1073, "264", 36, PURPLE, 700, "middle"))
    p.append(text(980, 1068, "reference occurrences", 22, INK, 600))
    p.append(text(1400, 1073, "10 / 10", 36, TEAL, 700, "middle"))
    p.append(text(1515, 1068, "targets analysed", 22, INK, 600))
    finish(p, "02_deepseek_reference_coverage.svg")


def checker_alerts() -> None:
    p = base(
        "Updated checker alerts by target",
        "DeepSeek-reanalysed corpora · 29 alerts total · zero checker tracebacks",
    )
    data = [
        ("CVE-2023-43663", 2, 1), ("CVE-2023-46449", 3, 3), ("CVE-2024-3139", 1, 0),
        ("CVE-2024-40480", 4, 0), ("CVE-2024-55232", 2, 0), ("CVE-2024-7658", 2, 0),
        ("CVE-2024-9082", 1, 1), ("CVE-2025-0802", 4, 0), ("CVE-2025-0843", 2, 0),
        ("CVE-2025-3537", 3, 0),
    ]
    x0, unit = 490, 165
    y0, row_h = 240, 78
    for tick in range(7):
        x = x0 + tick * unit
        p.append(line(x, y0 - 24, x, y0 + row_h * len(data) - 18, GRID, 2, False, "6 8"))
        p.append(text(x, y0 - 48, str(tick), 18, MUTED, 500, "middle"))
    for i, (label, bfla, bola) in enumerate(data):
        y = y0 + i * row_h
        p.append(text(x0 - 34, y + 35, label, 22, INK, 600, "end"))
        if bfla:
            p.append(rect(x0, y + 5, bfla * unit, 44, fill=BLUE, stroke=BLUE, radius=10))
            p.append(text(x0 + bfla * unit / 2, y + 35, str(bfla), 21, WHITE, 700, "middle"))
        if bola:
            bx = x0 + bfla * unit
            p.append(rect(bx, y + 5, bola * unit, 44, fill=PURPLE, stroke=PURPLE, radius=10))
            p.append(text(bx + bola * unit / 2, y + 35, str(bola), 21, WHITE, 700, "middle"))
        p.append(text(x0 + (bfla + bola) * unit + 18, y + 35, f"{bfla + bola} total", 19, MUTED, 600))

    pill(p, 1170, 1005, 190, "BFLA 24", BLUE)
    pill(p, 1380, 1005, 180, "BOLA 5", PURPLE)
    p.append(text(90, 1040, "Alert ≠ confirmed vulnerability", 28, RED, 700))
    p.append(text(90, 1080, "Permission and backend-effect review determine what can be claimed.", 22, MUTED, 500))
    finish(p, "03_checker_alerts_by_target.svg")


def verification_outcomes() -> None:
    p = base(
        "What the 29 alerts actually mean",
        "Candidate review after permission, source, SQL-effect, and clean-replay checks",
    )
    data = [
        ("Clean verified", 4, TEAL, "Unauthorized request changed protected database state"),
        ("Earlier validated", 1, BLUE, "CVE-2025-0802: permission-aware SQL evidence"),
        ("Known case, incomplete", 6, GOLD, "Endpoint observed; ownership, type, or effect still incomplete"),
        ("Likely non-policy effect", 4, RED, "Session, analytics, or logging SQL—not protected operation"),
        ("Additional unconfirmed", 14, PURPLE, "Plausible alert without enough permission/effect proof"),
    ]
    total = sum(value for _, value, _, _ in data)
    x, y, bar_w = 90, 250, 1620
    cursor = x
    for label, value, color, _ in data:
        width = bar_w * value / total
        p.append(rect(cursor, y, width, 92, fill=color, stroke=color, radius=0))
        if width > 100:
            p.append(text(cursor + width / 2, y + 57, str(value), 29, WHITE, 700, "middle"))
        cursor += width
    p.append(text(90, 380, "29 reviewed alerts", 25, NAVY, 700))
    p.append(text(1710, 380, "Only 4 have new clean before/after proof", 25, TEAL, 700, "end"))

    card_w, card_h = 500, 190
    positions = [(90, 455), (650, 455), (1210, 455), (370, 705), (930, 705)]
    for (label, value, color, desc), (cx, cy) in zip(data, positions):
        p.append(rect(cx, cy, card_w, card_h, fill=WHITE, stroke=GRID, radius=22, shadow=True))
        p.append(f'<rect x="{cx}" y="{cy}" width="14" height="{card_h}" rx="7" fill="{color}"/>')
        p.append(text(cx + 42, cy + 60, str(value), 42, color, 700))
        p.append(text(cx + 112, cy + 58, label, 26, NAVY, 700))
        p.append(text(cx + 42, cy + 112, desc, 19, MUTED, 500))
        if len(desc) > 58:
            # The supplied descriptions are intentionally short; this branch keeps future edits safe.
            pass

    p.append(rect(90, 970, 1620, 120, fill="#EAF8F5", stroke="#BEE8DF", radius=20))
    p.append(text(900, 1020, "Safe claim", 22, TEAL, 700, "middle"))
    p.append(text(900, 1062, "Four clean reproductions + one earlier permission-aware validation", 30, NAVY, 700, "middle"))
    finish(p, "04_validation_outcomes.svg")


def main() -> None:
    pipeline()
    reference_coverage()
    checker_alerts()
    verification_outcomes()


if __name__ == "__main__":
    main()
