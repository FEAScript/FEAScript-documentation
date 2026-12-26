# ════════════════════════════════════════════════════════════════
#  FEAScript Documentation
#  Finite Element Simulation in JavaScript
#  https://docs.feascript.com
#  CC BY 4.0 License © 2024–2027 FEAScript
# ════════════════════════════════════════════════════════════════

"""Generate the geometry and mesh figures of the verification pages.

The figures follow the style of the other figures in static/assets (see figure_style.py): boundaries colored by the
type of their condition, boundary names in muted 12 px, dashed dimension lines with arrows, and thin mesh edges on
the domain fill.

Gmsh meshes are read from the tests of FEAScript-core, so the script expects both repositories side by side:

    python3 scripts/generate-verification-figures.py [path/to/FEAScript-core/tests/meshes]

The figures are written to static/assets/verification/.
"""

import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MESHES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "FEAScript-core", "tests", "meshes")
OUTPUT = os.path.join(ROOT, "static", "assets", "verification")

from figure_style import *  # noqa: F401,F403 (shared drawing helpers)


# ── Heat conduction ─────────────────────────────────────────────────────────


def nafems_t4():
    frame = Frame(240, 330, 260)
    x0, y0 = frame(0, 0)
    x1, y1 = frame(0.6, 1.0)
    xe, ye = frame(0.6, 0.2)
    xm = (x0 + x1) / 2
    body = [rectangle(frame, 0.6, 1.0)] + rectangle_edges(frame, 0.6, 1.0, (HEAT, ZERO, GOLD, GOLD))
    body += label(xm, y0, f"{italic('T')} = 100 °C", bname("bottom"), "bottom")
    body += label(x0, (y0 + y1) / 2, "Insulated", '"left" (no condition)', "left")
    body += label(
        xm, y1, f"Convection, {italic('h')} = 750 W/(m²·K), {italic('T')}{sub('∞')} = 0 °C", bname("top"), "top"
    )
    body += label(x1, (y0 + y1) / 2, "Convection", bname("right"), "right")
    body += [text(xm, (y0 + y1) / 2 + 5, f"{italic('k')} = 52 W/(m·K)")]
    body += [dot(xe, ye, 4), text(xe - 10, ye + 5, "E", anchor="end"), text(xe - 10, ye + 21, "(0.6, 0.2)", 12, "#666", "end")]
    body += origin(frame)
    body += dimension(x0, y0 + 70, x1, y0 + 70, "0.6 m", offset_y=20)
    body += dimension(x0 - 70, y0, x0 - 70, y1, "1.0 m", offset_x=-10, rotate=-90)
    return svg(640, 440, body, "NAFEMS T4: 0.6 m x 1.0 m plate, point E at (0.6, 0.2)")


def nafems_t4_mesh():
    frame = Frame(240, 330, 260)
    x0, y0 = frame(0, 0)
    x1, _ = frame(0.6, 1.0)
    body = structured_mesh(frame, 0.6, 1.0, 12, 20) + [rectangle(frame, 0.6, 1.0, filled=False)]
    xe, ye = frame(0.6, 0.2)
    body += [dot(xe, ye, 4), text(xe + 10, ye + 5, "E", anchor="start")]
    body += [text((x0 + x1) / 2, y0 + 26, "12 × 20 quadratic quadrilaterals (25 × 41 nodes)")]
    return svg(640, 380, body, "NAFEMS T4: 12 x 20 structured quadratic mesh")


TPLP302_POINTS = [
    ("E", 0.05, 0.05),
    ("F", 0.05, 0.10),
    ("G", 0.05, 0.15),
    ("H", 0.10, 0.05),
    ("I", 0.10, 0.10),
    ("J", 0.10, 0.15),
    ("K", 0.10, 0.20),
]


def strip_frame():
    """The 0.2 m x 2 m strip, drawn at 1000 px/m up to y = 0.3 m, broken, and closed by the top edge at y = 2 m."""
    frame = Frame(220, 450, 1000)
    x0, y0 = frame(0, 0)
    x1, y_cut = frame(0.2, 0.3)
    y_resume, y_top = y_cut - 30, y_cut - 70
    return frame, x0, y0, x1, y_cut, y_resume, y_top


def zigzag(x0, x1, y):
    step = (x1 - x0) / 8
    points = " ".join(f"{fmt(x0 + i * step)},{fmt(y + (4 if i % 2 else -4))}" for i in range(9))
    return f'<polyline points="{points}" fill="none" stroke="#000" stroke-width="1"/>'


def strip_outline(x0, y0, x1, y_cut, y_resume, y_top, filled=True):
    areas = [
        f'<rect x="{fmt(x0)}" y="{fmt(y_cut)}" width="{fmt(x1 - x0)}" height="{fmt(y0 - y_cut)}" fill="{AREA}"/>',
        f'<rect x="{fmt(x0)}" y="{fmt(y_top)}" width="{fmt(x1 - x0)}" height="{fmt(y_resume - y_top)}" fill="{AREA}"/>',
    ] if filled else []
    return areas + [
        f'<polyline points="{fmt(x0)},{fmt(y_cut)} {fmt(x0)},{fmt(y0)} {fmt(x1)},{fmt(y0)} {fmt(x1)},{fmt(y_cut)}" '
        'fill="none" stroke="#000" stroke-width="2" stroke-linejoin="round"/>',
        f'<polyline points="{fmt(x0)},{fmt(y_resume)} {fmt(x0)},{fmt(y_top)} {fmt(x1)},{fmt(y_top)} {fmt(x1)},{fmt(y_resume)}" '
        'fill="none" stroke="#000" stroke-width="2" stroke-linejoin="round"/>',
        zigzag(x0 - 6, x1 + 6, y_cut),
        zigzag(x0 - 6, x1 + 6, y_resume),
    ]


def tplp302():
    frame, x0, y0, x1, y_cut, y_resume, y_top = strip_frame()
    xm = (x0 + x1) / 2
    body = strip_outline(x0, y0, x1, y_cut, y_resume, y_top)
    body += [edge([(x0, y_cut), (x0, y0)], COLD), edge([(x1, y0), (x1, y_cut)], COLD), edge([(x0, y0), (x1, y0)], HOT)]
    body += [edge([(x0, y_resume), (x0, y_top + 2)], COLD), edge([(x1, y_resume), (x1, y_top + 2)], COLD)]
    body += [edge([(x0, y_top), (x1, y_top)], ZERO)]
    body += label(xm, y0, f"{italic('T')} = 100 °C", bname("bottom"), "bottom")
    body += label(x0, (y0 + y_cut) / 2, f"{italic('T')} = 0 °C", bname("left"), "left")
    body += label(xm, y_top, "Insulated", '"top" (no condition)', "top")
    body += label(x1, (y0 + y_cut) / 2, f"{italic('T')} = 0 °C", bname("right"), "right")
    for name, x, y in TPLP302_POINTS:
        px, py = frame(x, y)
        body += [dot(px, py), text(px + 7, py - 5, name, 13, anchor="start")]
    body += origin(frame)
    body += dimension(x0, y0 + 70, x1, y0 + 70, "0.2 m", offset_y=20)
    body += dimension(x0 - 70, y0, x0 - 70, y_top, "2 m", offset_x=-10, rotate=-90)
    body += [text(x1 + 70, (y_cut + y_resume) / 2 + 5, "not to scale", 12, "#666", "start")]
    return svg(640, 560, body, "Code_Aster TPLP302: 0.2 m x 2 m strip, broken above y = 0.3 m, points E to K")


def tplp302_mesh():
    frame, x0, y0, x1, y_cut, y_resume, y_top = strip_frame()
    lines = []
    for i in range(1, 8):
        x, _ = frame(0.025 * i, 0)
        lines.append(f'<line x1="{fmt(x)}" y1="{fmt(y0)}" x2="{fmt(x)}" y2="{fmt(y_cut)}"/>')
        lines.append(f'<line x1="{fmt(x)}" y1="{fmt(y_resume)}" x2="{fmt(x)}" y2="{fmt(y_top)}"/>')
    for j in range(1, 12):
        _, y = frame(0, 0.025 * j)
        lines.append(f'<line x1="{fmt(x0)}" y1="{fmt(y)}" x2="{fmt(x1)}" y2="{fmt(y)}"/>')
    lines.append(f'<line x1="{fmt(x0)}" y1="{fmt(y_top + 25)}" x2="{fmt(x1)}" y2="{fmt(y_top + 25)}"/>')
    body = strip_outline(x0, y0, x1, y_cut, y_resume, y_top)
    body += [f"<g {MESH_STYLE}>"] + ["  " + line for line in lines] + ["</g>"]
    body += strip_outline(x0, y0, x1, y_cut, y_resume, y_top, filled=False)
    for name, x, y in TPLP302_POINTS:
        px, py = frame(x, y)
        body += [dot(px, py)]
    body += [text((x0 + x1) / 2, y0 + 26, "8 × 80 quadratic quadrilaterals, element size 0.025 m")]
    return svg(640, 500, body, "Code_Aster TPLP302: 8 x 80 structured quadratic mesh, broken above y = 0.3 m")


LSHAPE = [(0, 0), (0.4, 0), (0.4, 0.4), (0.8, 0.4), (0.8, 0.8), (0, 0.8)]
TPLP01_POINTS = [(0.2, y) for y in (0, 0.2, 0.4, 0.6, 0.8)] + [(0.4, y) for y in (0, 0.2, 0.4, 0.6, 0.8)]
TPLP01_POINTS += [(0.6, y) for y in (0.4, 0.6, 0.8)]


def tplp01():
    frame = Frame(170, 400, 400)
    body = [outline([frame(x, y) for x, y in LSHAPE], filled=True)]
    body += [edge([frame(0, 0), frame(0.4, 0), frame(0.4, 0.4), frame(0.8, 0.4)], ZERO), edge([frame(0.8, 0.8), frame(0, 0.8)], ZERO)]
    body += [edge([frame(0, 0.8), frame(0, 0)], HOT), edge([frame(0.8, 0.4), frame(0.8, 0.8)], COLD)]
    body += label(*frame(0, 0.4), f"{italic('T')} = 10 °C", bname("left"), "left")
    body += label(*frame(0.8, 0.6), f"{italic('T')} = 0 °C", bname("right"), "right")
    body += label(*frame(0.4, 0.8), "Insulated", bname("insulated"), "top")
    body += label(*frame(0.2, 0), "Insulated", bname("insulated"), "bottom")
    bx, by = frame(0.4, 0.2)
    body += [text(bx + 14, by + 5, "Insulated", anchor="start"), text(bx + 14, by + 21, bname("insulated"), 12, "#666", "start")]
    for x, y in TPLP01_POINTS:
        body += [dot(*frame(x, y))]
    for name, (x, y), (dx, dy) in [
        ("A", (0, 0), (-12, 16)),
        ("B", (0.4, 0), (12, 16)),
        ("C", (0.4, 0.4), (12, 16)),
        ("D", (0.8, 0.4), (12, 16)),
        ("E", (0.8, 0.8), (12, -6)),
        ("F", (0, 0.8), (-12, -6)),
    ]:
        px, py = frame(x, y)
        body += [text(px + dx, py + dy, name, 13, "#666")]
    body += dimension(*frame(0, 0)[:1], frame(0, 0)[1] + 70, frame(0.8, 0)[0], frame(0, 0)[1] + 70, "0.8 m", offset_y=20)
    body += dimension(frame(0.8, 0)[0] + 80, frame(0, 0.4)[1], frame(0.8, 0)[0] + 80, frame(0, 0.8)[1], "0.4 m", offset_x=14, rotate=90)
    return svg(680, 520, body, "Code_Aster TPLP01: L-shaped domain, re-entrant corner C, 13 reference points")


def tplp01_meshes():
    body = []
    for x0, file_name, title in [
        (40, "lshape_triang_quadratic.msh", "618 quadratic triangles"),
        (360, "lshape_quad_quadratic.msh", "321 quadratic quadrilaterals"),
    ]:
        frame = Frame(x0, 320, 300)
        body += gmsh_mesh(frame, read_gmsh(os.path.join(MESHES, file_name)))
        body += [outline([frame(x, y) for x, y in LSHAPE])]
        body += [text(x0 + 120, 352, title)]
        body += [text(x0 + 120, 370, file_name, 12, "#666")]
    return svg(680, 390, body, "Code_Aster TPLP01: Gmsh meshes read from lshape_triang_quadratic.msh and lshape_quad_quadratic.msh")


def lshape_source():
    frame = Frame(170, 400, 400)
    body = [outline([frame(x, y) for x, y in LSHAPE], filled=True)]
    body += [edge([frame(x, y) for x, y in LSHAPE + LSHAPE[:1]], COLD)]
    zero = f"{italic('T')} = 0 °C"
    body += label(*frame(0, 0.4), zero, bname("left"), "left")
    body += label(*frame(0.8, 0.6), zero, bname("right"), "right")
    body += label(*frame(0.4, 0.8), zero, bname("insulated"), "top")
    body += label(*frame(0.2, 0), zero, bname("insulated"), "bottom")
    bx, by = frame(0.4, 0.2)
    body += [text(bx + 14, by + 5, zero, anchor="start"), text(bx + 14, by + 21, bname("insulated"), 12, "#666", "start")]
    px, py = frame(0.2, 0.6)
    body += [dot(px, py, 4), text(px + 10, py + 5, "(0.2, 0.6)", 12, "#666", "start")]
    px, py = frame(0.4, 0.4)
    body += [text(px, py - 24, f"{italic('k')} = 1 W/(m·K), {italic('Q')} = 1000 W/m³")]
    body += dimension(frame(0, 0)[0], frame(0, 0)[1] + 70, frame(0.8, 0)[0], frame(0, 0)[1] + 70, "0.8 m", offset_y=20)
    body += dimension(frame(0.8, 0)[0] + 80, frame(0, 0.4)[1], frame(0.8, 0)[0] + 80, frame(0, 0.8)[1], "0.4 m", offset_x=14, rotate=90)
    return svg(680, 520, body, "L-shaped domain with a uniform heat source and T = 0 on the whole boundary")


def unit_square(comment, conditions, colors, inside):
    """The unit square with a condition on each side (bottom, left, top, right) and lines of text inside."""
    frame = Frame(230, 290, 220)
    x0, y0 = frame(0, 0)
    x1, y1 = frame(1, 1)
    body = [rectangle(frame, 1, 1)] + rectangle_edges(frame, 1, 1, colors)
    middles = {"bottom": ((x0 + x1) / 2, y0), "left": (x0, (y0 + y1) / 2), "top": ((x0 + x1) / 2, y1), "right": (x1, (y0 + y1) / 2)}
    for (side, middle), condition in zip(middles.items(), conditions):
        body += label(*middle, condition, bname(side), side)
    body += [text((x0 + x1) / 2, (y0 + y1) / 2 - 10 + 24 * k, line) for k, line in enumerate(inside)]
    body += dimension(x0, y0 + 60, x1, y0 + 60, "1", offset_y=20)
    body += dimension(x0 - 70, y0, x0 - 70, y1, "1", offset_x=-10, rotate=-90)
    return svg(680, 390, body, comment)


def heat_manufactured():
    return unit_square(
        "Manufactured solution of heat conduction: unit square with T = 0 on the boundary",
        [f"{italic('T')} = 0"] * 4,
        (COLD,) * 4,
        [f"{italic('k')} = 1 + {italic('x')}", f"{italic('T')} = sin(π{italic('x')}) sin(π{italic('y')})"],
    )


def varying_coefficients():
    body = [text(40, 40, "1D", 16, anchor="start", weight="bold")]
    frame = Frame(60, 150, 260)
    xa, y = frame(0, 0)
    xb, _ = frame(1, 0)
    body += [f'<line x1="{fmt(xa)}" y1="{fmt(y)}" x2="{fmt(xb)}" y2="{fmt(y)}" stroke="#000" stroke-width="2"/>']
    body += [dot(frame(i / 8, 0)[0], y, 4, filled=False) for i in range(9)]
    body += [end_dot(xa, y, INK), end_dot(xb, y, INK)]
    body += [text(xa, y - 25, f"{italic('T')}(0)"), text(xa, y - 43, bname("left"), 12, "#666")]
    body += [text(xb, y - 25, f"{italic('T')}(1)"), text(xb, y - 43, bname("right"), 12, "#666")]
    body += dimension(xa, y + 35, xb, y + 35, "1", offset_y=20)
    body += [text((xa + xb) / 2, y + 85, "8 elements", 13, "#666")]

    body += [text(400, 40, "2D", 16, anchor="start", weight="bold")]
    frame = Frame(450, 230, 160)
    body += structured_mesh(frame, 1, 1, 4, 3) + [rectangle(frame, 1, 1, filled=False)]
    body += rectangle_edges(frame, 1, 1, (ZERO, COLD, ZERO, HOT))
    x0, y0 = frame(0, 0)
    x1, y1 = frame(1, 1)
    body += label(x0, (y0 + y1) / 2, f"{italic('T')} = 0", bname("left"), "left")
    body += label(x1, (y0 + y1) / 2, f"{italic('T')} = 1", bname("right"), "right")
    body += label((x0 + x1) / 2, y0, "Insulated", bname("bottom"), "bottom")
    body += label((x0 + x1) / 2, y1, "Insulated", bname("top"), "top")
    body += [text((x0 + x1) / 2, y0 + 70, "4 × 3 quadratic quadrilaterals, case 1", 13, "#666")]
    return svg(720, 320, body, "Spatially varying coefficients: 1D domain [0, 1] and 2D unit square, case 1")


# ── Creeping flow ───────────────────────────────────────────────────────────


def couette():
    frame = Frame(150, 290, 100)
    x0, y0 = frame(0, 0)
    x1, y1 = frame(4, 2)
    body = [rectangle(frame, 4, 2)] + rectangle_edges(frame, 4, 2, (INK, ZERO, FLOW, ZERO))
    body += ['<g stroke="#000" stroke-width="1">']
    body += [f'  <line x1="{fmt(x)}" y1="{fmt(y0)}" x2="{fmt(x - 12)}" y2="{fmt(y0 + 12)}"/>' for x in range(int(x0) + 12, int(x1) + 1, 16)]
    body += ["</g>"]
    body += [f'<line x1="{fmt(x1 - 120)}" y1="{fmt(y1 - 34)}" x2="{fmt(x1 - 20)}" y2="{fmt(y1 - 34)}" stroke="#000" stroke-width="2" marker-end="url(#arrow)"/>']
    body += label((x0 + x1) / 2, y1, f"Moving wall, {italic('u')} = 1, {italic('v')} = 0", bname("top"), "top")
    body += [text((x0 + x1) / 2, y0 + 30, f"Fixed wall, {italic('u')} = {italic('v')} = 0"), text((x0 + x1) / 2, y0 + 46, bname("bottom"), 12, "#666")]
    body += label(x0, (y0 + y1) / 2, "Stress-free", bname("left"), "left")
    body += label(x1, (y0 + y1) / 2, "Stress-free", bname("right"), "right")
    xp, _ = frame(1.2, 0)
    body += [f'<line x1="{fmt(xp)}" y1="{fmt(y0)}" x2="{fmt(xp)}" y2="{fmt(y1)}" stroke="#000" stroke-width="1"/>']
    body += [f'<line x1="{fmt(xp)}" y1="{fmt(y0)}" x2="{fmt(xp + 100)}" y2="{fmt(y1)}" stroke="#000" stroke-width="1" stroke-dasharray="4 3"/>']
    for k in range(1, 5):
        y_model = 0.4 * k
        _, py = frame(0, y_model)
        length = 100 * y_model / 2
        if length > 8:
            body += [f'<line x1="{fmt(xp)}" y1="{fmt(py)}" x2="{fmt(xp + length)}" y2="{fmt(py)}" stroke="{FLOW}" stroke-width="2" marker-end="url(#arrow-flow)"/>']
    body += [text(xp + 140, (y0 + y1) / 2 + 5, f"{italic('u')} = {italic('y')} / 2", anchor="start")]
    body += [text(xp + 140, (y0 + y1) / 2 + 25, f"{italic('μ')} = 1", anchor="start")]
    body += dimension(x0, y0 + 80, x1, y0 + 80, "4 m", offset_y=20)
    body += dimension(x0 - 80, y0, x0 - 80, y1, "2 m", offset_x=-10, rotate=-90)
    return svg(720, 420, body, "Couette flow: 4 m x 2 m channel with a moving top wall")


def mesh_panels(panels, columns, comment, panel_width=190, scale=45):
    rows = math.ceil(len(panels) / columns)
    gap_x, panel_height = 40, 2 * scale + 60
    width = columns * panel_width + (columns + 1) * gap_x - columns * (panel_width - 4 * scale)
    width = 40 + columns * (4 * scale + gap_x)
    body = []
    for index, (title, subtitle, mesh) in enumerate(panels):
        row, column = divmod(index, columns)
        x0 = 40 + column * (4 * scale + gap_x)
        y0 = 30 + row * panel_height + 2 * scale
        frame = Frame(x0, y0, scale)
        if isinstance(mesh, tuple):
            body += structured_mesh(frame, 4, 2, *mesh)
        else:
            body += gmsh_mesh(frame, read_gmsh(os.path.join(MESHES, mesh)))
        body += [rectangle(frame, 4, 2, filled=False)]
        body += [text(x0 + 2 * scale, y0 + 22, title, 13)]
        body += [text(x0 + 2 * scale, y0 + 38, subtitle, 12, "#666")]
    return svg(width, 30 + rows * panel_height, body, comment)


def couette_meshes():
    return mesh_panels(
        [
            ("4 × 2 Q2-Q1 quadrilaterals", "structured", (4, 2)),
            ("Q2-Q1 quadrilaterals", "rect_quad_quadratic.msh", "rect_quad_quadratic.msh"),
            ("P2-P1 triangles", "rect_triang_quadratic.msh", "rect_triang_quadratic.msh"),
        ],
        3,
        "Couette flow meshes: structured 4 x 2, and Gmsh rect_quad_quadratic.msh and rect_triang_quadratic.msh",
    )


def poiseuille():
    frame = Frame(130, 200, 160)
    x0, y0 = frame(0, 0)
    x1, y1 = frame(3, 0.5)
    body = [rectangle(frame, 3, 0.5)] + rectangle_edges(frame, 3, 0.5, (INK, FLOW, INK, ZERO))
    body += label((x0 + x1) / 2, y1, "No slip", bname("top"), "top")
    body += label((x0 + x1) / 2, y0, "No slip", bname("bottom"), "bottom")
    body += label(x0, (y0 + y1) / 2, f"{italic('u')} = 1", bname("left"), "left")
    body += label(x1, (y0 + y1) / 2, "Stress-free", bname("right"), "right")
    profiles = [(x0, [0.5] * 5), (frame(2.2, 0)[0], [6 * t * (1 - t) / 2 for t in (0.1, 0.3, 0.5, 0.7, 0.9)])]
    for xp, lengths in profiles:
        for t, length in zip((0.1, 0.3, 0.5, 0.7, 0.9), lengths):
            _, py = frame(0, 0.5 * t)
            body += [f'<line x1="{fmt(xp)}" y1="{fmt(py)}" x2="{fmt(xp + 90 * length)}" y2="{fmt(py)}" stroke="{FLOW}" stroke-width="2" marker-end="url(#arrow-flow)"/>']
    xd, _ = frame(2, 0)
    body += [f'<line x1="{fmt(xd)}" y1="{fmt(y0)}" x2="{fmt(xd)}" y2="{fmt(y1)}" stroke="#000" stroke-width="1" stroke-dasharray="4 3"/>']
    body += [text(xd - 8, (y0 + y1) / 2 + 5, f"compared from {italic('x')} = 4{italic('H')}", 12, "#666", "end")]
    body += dimension(x0, y0 + 60, x1, y0 + 60, f"{italic('L')} = 3", offset_y=20)
    body += dimension(x0 - 60, y0, x0 - 60, y1, f"{italic('H')} = 0.5", offset_x=-10, rotate=-90)
    return svg(720, 300, body, "Poiseuille flow: 3 x 0.5 channel with a uniform inlet and a stress-free outlet")


def varying_viscosity():
    velocity = f"{italic('u')} = {italic('x')}, {italic('v')} = −{italic('y')}"
    return unit_square(
        "Creeping flow with the viscosity 1 + x: unit square with the exact velocity on the boundary",
        [velocity] * 4,
        (FLOW,) * 4,
        [f"{italic('μ')} = 1 + {italic('x')}", f"{italic('p')} = 2{italic('x')}"],
    )


def channel_cylinder():
    frame = Frame(110, 210, 290)
    x0, y0 = frame(0, 0)
    x1, y1 = frame(2, 0.4)
    xc, yc = frame(0.6, 0.2)
    body = [rectangle(frame, 2, 0.4)] + rectangle_edges(frame, 2, 0.4, (INK, FLOW, INK, ZERO))
    body += [f'<circle cx="{fmt(xc)}" cy="{fmt(yc)}" r="{fmt(0.05 * 290)}" fill="#fff" stroke="#000" stroke-width="4"/>']
    body += label((x0 + x1) / 2, y1, "No slip", bname("walls"), "top")
    body += label((x0 + x1) / 2, y0, "No slip", bname("walls"), "bottom")
    body += label(x0, (y0 + y1) / 2, f"{italic('u')} = 1 m/s", bname("inlet"), "left")
    body += label(x1, (y0 + y1) / 2, "Stress-free", bname("outlet"), "right")
    for t in (0.1, 0.3, 0.5, 0.7, 0.9):
        _, py = frame(0, 0.4 * t)
        body += [f'<line x1="{fmt(x0)}" y1="{fmt(py)}" x2="{fmt(x0 + 45)}" y2="{fmt(py)}" stroke="{FLOW}" stroke-width="2" marker-end="url(#arrow-flow)"/>']
    body += [text(xc + 28, yc - 2, "No slip, radius 0.05 m", anchor="start"), text(xc + 28, yc + 14, bname("cylinder"), 12, "#666", "start")]
    body += dimension(x0, y0 + 60, x1, y0 + 60, "2 m", offset_y=20)
    body += dimension(x0 - 55, y0, x0 - 55, y1, "0.4 m", offset_x=-10, rotate=-90)
    return svg(780, 310, body, "Cylinder of radius 0.05 m at (0.6, 0.2) in a 2 m x 0.4 m channel")


def channel_cylinder_mesh():
    """The part of the mesh around the cylinder, 0.4 m <= x <= 0.8 m."""
    frame = Frame(80 - 0.4 * 800, 340, 800)
    polygons = read_gmsh(os.path.join(MESHES, "channel_cylinder_triang_quadratic.msh"))
    shown = [polygon for polygon in polygons if 0.4 <= sum(x for x, _ in polygon) / len(polygon) <= 0.8]
    body = gmsh_mesh(frame, shown)
    body += [text(frame(0.6, 0)[0], 366, f"The mesh around the cylinder; {len(polygons)} P2-P1 triangles in all", 13)]
    body += [text(frame(0.6, 0)[0], 384, "channel_cylinder_triang_quadratic.msh", 12, "#666")]
    return svg(480, 400, body, "Cylinder in a channel: part of the mesh channel_cylinder_triang_quadratic.msh")


# ── Front propagation ───────────────────────────────────────────────────────


def planar_front():
    body = [text(40, 40, "1D", 16, anchor="start", weight="bold")]
    frame = Frame(60, 150, 130)
    xa, y = frame(0, 0)
    xb, _ = frame(2, 0)
    body += [f'<line x1="{fmt(xa)}" y1="{fmt(y)}" x2="{fmt(xb)}" y2="{fmt(y)}" stroke="#000" stroke-width="2"/>']
    body += [end_dot(xa, y, GOLD), end_dot(xb, y, ZERO)]
    body += [text(xa, y - 25, f"{italic('u')} = 0"), text(xa, y - 43, bname("left"), 12, "#666")]
    body += [text(xb, y - 25, "Zero gradient"), text(xb, y - 43, bname("right"), 12, "#666")]
    body += [f'<line x1="{fmt(xa + 40)}" y1="{fmt(y + 25)}" x2="{fmt(xa + 120)}" y2="{fmt(y + 25)}" stroke="#000" stroke-width="1.5" marker-end="url(#arrow)"/>']
    body += [text(xa + 80, y + 45, "front", 13, "#666")]
    body += dimension(xa, y + 75, xb, y + 75, "2", offset_y=20)

    body += [text(400, 40, "2D", 16, anchor="start", weight="bold")]
    frame = Frame(440, 250, 60)
    x0, y0 = frame(0, 0)
    x1, y1 = frame(4, 2)
    body += [rectangle(frame, 4, 2)]
    body += [f'<rect x="{fmt(x0)}" y="{fmt(y1)}" width="{fmt(x1 - x0)}" height="12" fill="#000" fill-opacity="0.12"/>']
    body += rectangle_edges(frame, 4, 2, (GOLD, ZERO, ZERO, ZERO))
    body += [text(x1 - 6, y1 + 26, "boundary layer", 12, "#666", "end")]
    body += label((x0 + x1) / 2, y0, f"{italic('u')} = 0", bname("bottom"), "bottom")
    body += label(x0, (y0 + y1) / 2, "Zero gradient", bname("left"), "left")
    body += label((x0 + x1) / 2, y1, "Zero gradient", bname("top"), "top")
    body += label(x1, (y0 + y1) / 2, "Zero gradient", bname("right"), "right")
    for x in (1, 2, 3):
        px, _ = frame(x, 0)
        body += [f'<line x1="{fmt(px)}" y1="{fmt(y0 - 15)}" x2="{fmt(px)}" y2="{fmt(y0 - 60)}" stroke="#000" stroke-width="1.5" marker-end="url(#arrow)"/>']
    body += dimension(x0, y0 + 70, x1, y0 + 70, "4", offset_y=20)
    body += dimension(x1 + 70, y0, x1 + 70, y1, "2", offset_x=14, rotate=90)
    return svg(800, 370, body, "Planar front: 1D domain [0, 2] and 2D 4 x 2 domain, front starting at the bottom")


def planar_front_meshes():
    return mesh_panels(
        [
            ("12 × 8 linear quadrilaterals", "structured", (12, 8)),
            ("Linear quadrilaterals", "rect_quad_linear.msh", "rect_quad_linear.msh"),
            ("Quadratic quadrilaterals", "rect_quad_quadratic.msh", "rect_quad_quadratic.msh"),
            ("Linear triangles", "rect_triang_linear.msh", "rect_triang_linear.msh"),
            ("Quadratic triangles", "rect_triang_quadratic.msh", "rect_triang_quadratic.msh"),
            ("80 × 40 linear quadrilaterals", "structured, interior check", (80, 40)),
        ],
        3,
        "Planar front 2D meshes: structured 12 x 8 and 80 x 40, and the four Gmsh rect meshes",
    )


# ── Euler–Bernoulli beam ────────────────────────────────────────────────────


def cantilever():
    body = [f'<rect x="100" y="115" width="400" height="10" fill="{AREA}" stroke="#000" stroke-width="2"/>']
    body += ['<line x1="100" y1="65" x2="100" y2="175" stroke="#000" stroke-width="4"/>', '<g stroke="#000" stroke-width="1">']
    body += [f'  <line x1="100" y1="{71 + 14 * k}" x2="88" y2="{83 + 14 * k}"/>' for k in range(8)]
    body += ["</g>", dot(100, 120), dot(500, 120)]
    body += [f'<line x1="500" y1="40" x2="500" y2="110" stroke="{STRUCTURE}" stroke-width="2.5" marker-end="url(#arrow-structure)"/>']
    body += [text(512, 58, f"{italic('P')} = −1000", anchor="start"), text(512, 76, 'node "2"', 12, "#666", "start")]
    body += [text(100, 196, "Clamped"), text(100, 212, 'node "1"', 12, "#666")]
    body += [text(300, 90, f"{italic('EI')} = 10<tspan dy=\"-6\" font-size=\"11\">5</tspan><tspan dy=\"6\">, one element</tspan>")]
    body += dimension(100, 160, 500, 160, f"{italic('L')} = 4", offset_y=20)
    return svg(600, 240, body, "Cantilever beam: one cubic Hermite element, tip load P")


def uniform_load_beam(y, clamped):
    """A beam of length 4 on four elements under a uniform load, on two pins or clamped at node 1."""
    xs = [100 + 100 * k for k in range(5)]
    body = [f'<rect x="100" y="{y - 5}" width="400" height="10" fill="{AREA}" stroke="#000" stroke-width="2"/>']
    if clamped:
        body += [f'<line x1="100" y1="{y - 40}" x2="100" y2="{y + 40}" stroke="#000" stroke-width="4"/>', '<g stroke="#000" stroke-width="1">']
        body += [f'  <line x1="100" y1="{y - 36 + 14 * k}" x2="88" y2="{y - 24 + 14 * k}"/>' for k in range(5)]
        body += ["</g>"]
    else:
        for x in (100, 500):
            body += [f'<path d="M{x},{y + 7} l-11,18 h22 z" fill="none" stroke="#000" stroke-width="2"/>']
    below = {100: 56} if clamped else {100: 42, 500: 42}  # Clear of the supports
    body += [f'<line x1="100" y1="{y - 50}" x2="500" y2="{y - 50}" stroke="{STRUCTURE}" stroke-width="2"/>']
    for k in range(9):
        x = 100 + 50 * k
        body += [f'<line x1="{x}" y1="{y - 50}" x2="{x}" y2="{y - 13}" stroke="{STRUCTURE}" stroke-width="2" marker-end="url(#arrow-structure)"/>']
    body += [dot(x, y) for x in xs]
    body += [text(300, y - 60, f"{italic('q')} = −250")]
    body += [text(x, y + below.get(x, 24), f'"{node}"', 12, "#666") for node, x in enumerate(xs, 1)]
    return body


def uniform_load():
    body = [text(100, 30, "Simply supported", 14, anchor="start", weight="bold")]
    body += uniform_load_beam(125, False)
    body += [text(100, 210, "Cantilever", 14, anchor="start", weight="bold")]
    body += uniform_load_beam(305, True)
    body += dimension(100, 370, 500, 370, f"{italic('L')} = 4, four elements", offset_y=20)
    return svg(600, 410, body, "Beams under a uniform load q: simply supported and cantilever, four cubic Hermite elements")


def beam_bar(y):
    return f'<rect x="100" y="{y - 5}" width="400" height="10" fill="{AREA}" stroke="#000" stroke-width="2"/>'


def pin(x, y):
    return f'<path d="M{x},{y + 7} l-11,18 h22 z" fill="none" stroke="#000" stroke-width="2"/>'


def load_arrow(x, y, length):
    return f'<line x1="{x}" y1="{fmt(y - 13 - length)}" x2="{x}" y2="{y - 13}" stroke="{STRUCTURE}" stroke-width="2" marker-end="url(#arrow-structure)"/>'


def spring(x, y, height, coils=6, amplitude=8):
    """A vertical spring from (x, y) down to the ground, drawn as a zigzag."""
    points = [(x, y), (x, y + 5)]
    points += [(x + (amplitude if k % 2 else -amplitude), y + 5 + (k + 0.5) * (height - 10) / coils) for k in range(coils)]
    points += [(x, y + height - 5), (x, y + height)]
    path = " ".join(f"{fmt(a)},{fmt(b)}" for a, b in points)
    ground = f'<line x1="{x - 12}" y1="{y + height}" x2="{x + 12}" y2="{y + height}" stroke="#000" stroke-width="2"/>'
    return f'<polyline points="{path}" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linejoin="round"/>{ground}'


def two_stiffnesses():
    y = 100
    power = lambda mantissa, exponent: f'{mantissa} × 10<tspan dy="-6" font-size="11">{exponent}</tspan>'
    body = [f'<rect x="100" y="{y - 8}" width="200" height="16" fill="{AREA}" stroke="#000" stroke-width="2"/>']
    body += [f'<rect x="300" y="{y - 4}" width="200" height="8" fill="{AREA}" stroke="#000" stroke-width="2"/>']
    body += [f'<line x1="100" y1="{y - 40}" x2="100" y2="{y + 40}" stroke="#000" stroke-width="4"/>', '<g stroke="#000" stroke-width="1">']
    body += [f'  <line x1="100" y1="{y - 36 + 14 * k}" x2="88" y2="{y - 24 + 14 * k}"/>' for k in range(5)]
    body += ["</g>", dot(300, y), load_arrow(500, y, 50), text(512, y - 45, f"{italic('P')} = −1000", anchor="start")]
    body += [text(200, y - 22, f"{italic('EI')} = {power(2, 5)}"), text(400, y - 22, f"{italic('EI')} = {power(5, 4)}")]
    body += dimension(100, y + 50, 300, y + 50, "2", offset_y=20) + dimension(300, y + 50, 500, y + 50, "2", offset_y=20)
    return svg(620, 190, body, "Cantilever with two bending stiffnesses and a tip load")


def elastic_foundation():
    y = 115
    body = [beam_bar(y), pin(100, y), pin(500, y)]
    body += [spring(150 + 50 * k, y + 5, 40) for k in range(7)]
    body += [load_arrow(100 + 50 * k, y, 45 * math.sin(math.pi * k / 8)) for k in range(1, 8)]
    body += [text(300, y - 72, f"{italic('q')} = −100 sin(π{italic('x')}/{italic('L')})")]
    body += [text(524, y + 32, f"{italic('k')} = 1000", anchor="start")]
    body += dimension(100, y + 70, 500, y + 70, f"{italic('L')} = 10", offset_y=20)
    return svg(620, 220, body, "Simply supported beam on an elastic foundation under a sine load")


def spring_support():
    y = 90
    body = [beam_bar(y), pin(100, y), spring(500, y + 5, 45), load_arrow(300, y, 45)]
    body += [dot(100, y), dot(300, y), dot(500, y)]
    body += [text(312, y - 45, f"{italic('P')} = −1000", anchor="start"), text(100, y + 44, "Pinned")]
    body += [text(516, y + 32, f"{italic('k')} = 2000", anchor="start")]
    body += dimension(100, y + 70, 500, y + 70, f"{italic('L')} = 4", offset_y=20)
    return svg(620, 195, body, "Beam on a pin and a spring with a force at midspan")


# ── General-form PDE ────────────────────────────────────────────────────────


def advection_diffusion():
    x0, x1, y = 100, 500, 80
    body = [f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#000" stroke-width="2"/>']
    body += [end_dot(x0, y, "#000"), end_dot(x1, y, "#000")]
    body += [text(x0, y - 38, f"{italic('u')} = 0"), text(x0, y - 20, bname("left"), 12, "#666")]
    body += [text(x1, y - 38, f"{italic('u')} = 1"), text(x1, y - 20, bname("right"), 12, "#666")]
    body += [text(300, y - 20, f"{italic('u″')} − Pe {italic('u′')} = 0")]
    body += dimension(x0, y + 35, x1, y + 35, "1", offset_y=20)
    return svg(600, 150, body, "Advection-diffusion: 1D domain [0, 1] with u fixed at both ends")


def general_form_manufactured():
    x0, x1, y = 100, 500, 80
    body = [f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#000" stroke-width="2"/>']
    body += [end_dot(x0, y, "#000"), end_dot(x1, y, "#000")]
    body += [text(x0, y - 38, f"{italic('u')} = 0"), text(x0, y - 20, bname("left"), 12, "#666")]
    body += [text(x1, y - 38, f"{italic('u')} = 1 + sin 2"), text(x1, y - 20, bname("right"), 12, "#666")]
    body += [text(300, y - 20, f"({italic('A')}{italic('u′')})′ + {italic('B')}{italic('u′')} + {italic('C')}{italic('u')} = {italic('D')}")]
    body += dimension(x0, y + 35, x1, y + 35, "1", offset_y=20)
    return svg(600, 150, body, "Manufactured solution of the general-form PDE: 1D domain [0, 1] with u fixed at both ends")


FIGURES = {
    "nafems-t4-geometry.svg": nafems_t4,
    "nafems-t4-mesh.svg": nafems_t4_mesh,
    "tplp302-geometry.svg": tplp302,
    "tplp302-mesh.svg": tplp302_mesh,
    "tplp01-geometry.svg": tplp01,
    "tplp01-meshes.svg": tplp01_meshes,
    "varying-coefficients.svg": varying_coefficients,
    "couette-geometry.svg": couette,
    "couette-meshes.svg": couette_meshes,
    "planar-front-geometry.svg": planar_front,
    "planar-front-meshes.svg": planar_front_meshes,
    "cantilever-geometry.svg": cantilever,
    "uniform-load-geometry.svg": uniform_load,
    "advection-diffusion-geometry.svg": advection_diffusion,
    "lshape-source-geometry.svg": lshape_source,
    "heat-manufactured-geometry.svg": heat_manufactured,
    "poiseuille-geometry.svg": poiseuille,
    "varying-viscosity-geometry.svg": varying_viscosity,
    "channel-cylinder-geometry.svg": channel_cylinder,
    "channel-cylinder-mesh.svg": channel_cylinder_mesh,
    "two-stiffnesses-geometry.svg": two_stiffnesses,
    "elastic-foundation-geometry.svg": elastic_foundation,
    "spring-support-geometry.svg": spring_support,
    "general-form-manufactured-geometry.svg": general_form_manufactured,
}

if __name__ == "__main__":
    os.makedirs(OUTPUT, exist_ok=True)
    for file_name, draw in FIGURES.items():
        with open(os.path.join(OUTPUT, file_name), "w") as handle:
            handle.write(draw())
        print(f"Wrote static/assets/verification/{file_name}")
