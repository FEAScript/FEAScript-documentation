# ════════════════════════════════════════════════════════════════
#  FEAScript Documentation
#  Finite Element Simulation in JavaScript
#  https://docs.feascript.com
#  CC BY 4.0 License © 2024–2027 FEAScript
# ════════════════════════════════════════════════════════════════

"""Generate the figures of the fundamentals and model pages: reference elements, boundary names, the skewed mesh,
the graded meshes, the Taylor–Hood elements and the beam conditions.

The figures follow the style of the other figures (see figure_style.py): in the beam, supports in ink, loads in
structure green and the spring in gold; in the Taylor–Hood elements, velocity nodes in flow blue and pressure nodes as
ink squares. They replace, for the current docs only, the
hand-drawn figures in static/assets/ that the 0.2.0 and 0.3.1 docs still use; those files are not changed.

    python3 scripts/generate-fundamentals-figures.py

The figures are written to static/assets/fundamentals/.
"""

import math
import os

from figure_style import *  # noqa: F401,F403 (shared drawing helpers)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT = os.path.join(ROOT, "static", "assets", "fundamentals")


def side_number(x, y, number):
    """A side number in a small circle, as stored in the boundary elements of a mesh."""
    return [
        f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="9" fill="#fff" stroke="#666" stroke-width="1"/>',
        text(x, y + 4, str(number), 11, "#666"),
    ]


def node(x, y, number, dx, dy, anchor="middle"):
    return [dot(x, y, 4.5), text(x + dx, y + dy, str(number), 13, anchor=anchor)]


# ── Reference elements ──────────────────────────────────────────────────────


def reference_elements():
    body = []
    # 1D elements
    for x0, numbers, title in ((110, (0, 1), "1D, linear"), (560, (0, 1, 2), "1D, quadratic")):
        x1, y = x0 + 200, 70
        body.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#000" stroke-width="2"/>')
        count = len(numbers)
        for k, number in enumerate(numbers):
            x = x0 + 200 * k / (count - 1)
            body += node(x, y, number, 0, -15)
            body.append(text(x, y + 22, f"{italic('ξ')} = {fmt(k / (count - 1))}", 12, "#666"))
        body += side_number(x0 - 26, y, 0) + side_number(x1 + 26, y, 1)
        body.append(text(x0 + 100, y + 60, title, 14, weight="bold"))
    body.append(text(460, 175, f"reference coordinates: 0 ≤ {italic('ξ')}, {italic('η')} ≤ 1 ({italic('ξ')} horizontal, {italic('η')} vertical)", 12, "#666"))

    size, top = 120, 220
    # Quadrilaterals: nodes on a ksi-major grid, node = i * n + j
    for x0, n, title in ((70, 2, "Quadrilateral, linear"), (300, 3, "Quadrilateral, quadratic")):
        y0 = top + size
        body.append(f'<rect x="{x0}" y="{top}" width="{size}" height="{size}" fill="{AREA}" stroke="#000" stroke-width="2"/>')
        for i in range(n):
            for j in range(n):
                x, y = x0 + size * i / (n - 1), y0 - size * j / (n - 1)
                # Numbers inside the element, away from the side circles outside it
                dx, anchor = (-9, "end") if i == n - 1 else (9, "start")
                body += node(x, y, i * n + j, dx, -7 if j == 0 else (17 if j == n - 1 else 5), anchor)
        body += side_number(x0 + size / 2, y0 + 22, 0) + side_number(x0 - 24, top + size / 2, 1)
        body += side_number(x0 + size / 2, top - 22, 2) + side_number(x0 + size + 24, top + size / 2, 3)
        body.append(text(x0 + size / 2, y0 + 62, title, 13, weight="bold"))
    # Triangles: 0 (0,0), 1 (0,1), 2 (1,0); quadratic 0 (0,0), 1 (0,1/2), 2 (0,1), 3 (1/2,0), 4 (1/2,1/2), 5 (1,0)
    for x0, quadratic, title in ((530, False, "Triangle, linear"), (760, True, "Triangle, quadratic")):
        y0 = top + size

        def p(ksi, eta):
            return x0 + size * ksi, y0 - size * eta

        corners = [p(0, 0), p(1, 0), p(0, 1)]
        body.append(outline(corners, filled=True))
        if quadratic:
            points = [((0, 0), 0), ((0, 0.5), 1), ((0, 1), 2), ((0.5, 0), 3), ((0.5, 0.5), 4), ((1, 0), 5)]
        else:
            points = [((0, 0), 0), ((0, 1), 1), ((1, 0), 2)]
        for (ksi, eta), number in points:
            x, y = p(ksi, eta)
            dx, dy, anchor = (9, -7, "start") if eta == 0 else ((9, 5, "start") if ksi == 0 else (-9, 17, "end"))
            body += node(x, y, number, dx, dy, anchor)
        body += side_number(x0 + size / 2, y0 + 22, 0) + side_number(x0 - 24, top + size / 2, 1)
        body += side_number(x0 + size / 2 + 30, top + size / 2 - 30, 2)
        body.append(text(x0 + size / 2, y0 + 62, title, 13, weight="bold"))

    ly = top + size + 105
    body += [dot(300, ly, 4.5), text(312, ly + 5, "node (local number)", 13, anchor="start")]
    body += side_number(530, ly, 0) + [text(546, ly + 5, "side number", 13, anchor="start")]
    return svg(920, ly + 25, body, "Reference elements of FEAScript: local node numbers and side numbers")


# ── Boundary names of the line and the rectangle ────────────────────────────


def mesh_boundaries():
    body = [text(40, 34, "{ line: length }", 13, anchor="start", weight="bold")]
    x0, x1, y = 70, 320, 140
    body.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#000" stroke-width="2"/>')
    body += [dot(x0 + (x1 - x0) * k / 5, y, 4, filled=False) for k in range(6)]
    body += [text(x0, y - 36, bname("left"), 15), text(x0, y - 18, f"{italic('x')} = 0", 12, "#666")]
    body += [text(x1, y - 36, bname("right"), 15), text(x1, y - 18, f"{italic('x')} = length", 12, "#666")]
    body += dimension(x0, y + 40, x1, y + 40, "length", offset_y=20)

    body += [text(410, 34, "{ rectangle: [width, height] }", 13, anchor="start", weight="bold")]
    frame = Frame(470, 250, 1)
    width, height = 240, 150
    body += structured_mesh(frame, width, height, 4, 3) + [rectangle(frame, width, height, filled=False)]
    xa, ya = frame(0, 0)
    xb, yb = frame(width, height)
    xm, ym = (xa + xb) / 2, (ya + yb) / 2
    body += [text(xm, ya + 22, bname("bottom")), text(xm, ya + 38, f"{italic('y')} = 0", 12, "#666")]
    body += [text(xm, yb - 26, bname("top")), text(xm, yb - 10, f"{italic('y')} = height", 12, "#666")]
    body += [text(xa - 14, ym, bname("left"), rotate=-90), text(xa - 30, ym, f"{italic('x')} = 0", 12, "#666", rotate=-90)]
    body += [text(xb + 20, ym, bname("right"), rotate=90), text(xb + 36, ym, f"{italic('x')} = width", 12, "#666", rotate=90)]
    body += [dot(xa, ya), text(xa - 6, ya + 20, "(0, 0)", 13, anchor="end")]
    body += dimension(xa, ya + 62, xb, ya + 62, "width", offset_y=20)
    body += dimension(xa - 64, ya, xa - 64, yb, "height", offset_x=-10, rotate=-90)
    return svg(780, 350, body, "Boundary names of the line and the rectangle")


# ── A four-point shape meshed by the bilinear map ───────────────────────────


def skewed_mesh():
    frame = Frame(120, 300, 110)
    corners = [(0, 0), (4, 0), (3.464, 2), (1.155, 2)]

    def bilinear(s, t):
        (xa, ya), (xb, yb), (xc, yc), (xd, yd) = corners
        x = (1 - s) * (1 - t) * xa + s * (1 - t) * xb + s * t * xc + (1 - s) * t * xd
        y = (1 - s) * (1 - t) * ya + s * (1 - t) * yb + s * t * yc + (1 - s) * t * yd
        return frame(x, y)

    body = [outline([frame(x, y) for x, y in corners], filled=True), f"<g {MESH_STYLE}>"]
    for i in range(1, 6):
        a, b = bilinear(i / 6, 0), bilinear(i / 6, 1)
        body.append(f'  <line x1="{fmt(a[0])}" y1="{fmt(a[1])}" x2="{fmt(b[0])}" y2="{fmt(b[1])}"/>')
    for j in range(1, 4):
        a, b = bilinear(0, j / 4), bilinear(1, j / 4)
        body.append(f'  <line x1="{fmt(a[0])}" y1="{fmt(a[1])}" x2="{fmt(b[0])}" y2="{fmt(b[1])}"/>')
    body += ["</g>", outline([frame(x, y) for x, y in corners])]
    # Angles at the base
    for (cx, cy), start, end, label_text, dx in (((0, 0), 0, 60, "60°", 34), ((4, 0), 180, 105, "75°", -46)):
        px, py = frame(cx, cy)
        r = 34
        a0, a1 = math.radians(start), math.radians(end)
        sweep = 0 if end > start else 1
        x_a, y_a = px + r * math.cos(a0), py - r * math.sin(a0)
        x_b, y_b = px + r * math.cos(a1), py - r * math.sin(a1)
        body.append(f'<path d="M{fmt(x_a)},{fmt(y_a)} A{r},{r} 0 0 {sweep} {fmt(x_b)},{fmt(y_b)}" fill="none" stroke="#000" stroke-width="1"/>')
        body.append(text(px + dx, py - 10, label_text, 12, anchor="start"))
    body += [text(*frame(2, -0.25), bname("bottom"), 12, "#666")]
    body += [text(frame(2.3, 2)[0], frame(2.3, 2)[1] - 10, bname("top"), 12, "#666")]
    body += [text(frame(0.35, 1)[0] - 18, frame(0.35, 1)[1], bname("left"), 12, "#666", "end")]
    body += [text(frame(3.75, 1)[0] + 16, frame(3.75, 1)[1], bname("right"), 12, "#666", "start")]
    body += [dot(*frame(0, 0)), text(frame(0, 0)[0] - 6, frame(0, 0)[1] + 20, "(0, 0)", 13, anchor="end")]
    body += dimension(*frame(0, 0)[:1], frame(0, 0)[1] + 60, frame(4, 0)[0], frame(0, 0)[1] + 60, "4", offset_y=20)
    body += dimension(frame(4, 0)[0] + 70, frame(0, 0)[1], frame(4, 0)[0] + 70, frame(0, 2)[1], "2", offset_x=14, rotate=90)
    return svg(690, 400, body, "6 x 4 linear quadrilaterals mapped onto a trapezoid whose sides lean at 60 and 75 degrees")


# ── Graded divisions ────────────────────────────────────────────────────────


def graded_mesh():
    count, width, height, top = 12, 190, 110, 40

    def positions(ratio, symmetric):
        """The positions of the nodes from 0 to 1, as the core places them."""
        steps = math.ceil(count / 2) - 1 if symmetric else count - 1
        lengths = [ratio ** ((min(i, count - 1 - i) if symmetric else i) / steps) for i in range(count)]
        return [sum(lengths[:i]) / sum(lengths) for i in range(count + 1)]

    body = []
    cases = (("ratio: 10", 10, False), ("ratio: 10, symmetric", 10, True), ("ratio: 0.1, symmetric", 0.1, True))
    for k, (label, ratio, symmetric) in enumerate(cases):
        x0 = 30 + k * (width + 30)
        corners = [(x0, top + height), (x0 + width, top + height), (x0 + width, top), (x0, top)]
        body += [outline(corners, filled=True), f"<g {MESH_STYLE}>"]
        for s in positions(ratio, symmetric)[1:-1]:
            x = fmt(x0 + s * width)
            body.append(f'  <line x1="{x}" y1="{top}" x2="{x}" y2="{top + height}"/>')
        for j in range(1, 4):
            y = fmt(top + j * height / 4)
            body.append(f'  <line x1="{x0}" y1="{y}" x2="{x0 + width}" y2="{y}"/>')
        body += ["</g>", outline(corners), text(x0 + width / 2, top + height + 28, label, 12)]
    return svg(690, 200, body, "12 by 4 quadrilaterals graded along x: ratio 10, symmetric with ratio 10, and symmetric with ratio 0.1")


# ── Taylor–Hood elements ────────────────────────────────────────────────────


def taylor_hood():
    body = []
    size, top = 160, 40

    def velocity(x, y):
        return f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="5" fill="{FLOW}"/>'

    def pressure(x, y):
        return f'<rect x="{fmt(x - 9)}" y="{fmt(y - 9)}" width="18" height="18" fill="none" stroke="#000" stroke-width="2"/>'

    x0 = 70
    body.append(f'<rect x="{x0}" y="{top}" width="{size}" height="{size}" fill="{AREA}" stroke="#000" stroke-width="2"/>')
    body += [velocity(x0 + size * i / 2, top + size * j / 2) for i in range(3) for j in range(3)]
    body += [pressure(x0 + size * i, top + size * j) for i in range(2) for j in range(2)]
    body.append(text(x0 + size / 2, top + size + 40, "Q2–Q1 (quadrilateral)", 14, weight="bold"))

    x0 = 330
    a, b, c = (x0, top + size), (x0 + size, top + size), (x0, top)
    body.append(outline([a, b, c], filled=True))
    body += [velocity(*p) for p in (a, b, c, lerp(a, b), lerp(b, c), lerp(a, c))]
    body += [pressure(*p) for p in (a, b, c)]
    body.append(text(x0 + size / 2, top + size + 40, "P2–P1 (triangle)", 14, weight="bold"))

    ly = top + size + 82
    body += [velocity(120, ly), text(134, ly + 5, f"velocity {italic('u')}, {italic('v')} (quadratic)", 13, anchor="start")]
    body += [pressure(360, ly), text(378, ly + 5, f"pressure {italic('p')} (linear)", 13, anchor="start")]
    return svg(580, ly + 25, body, "Taylor-Hood elements: velocity at every node, pressure at the corner nodes")


def lerp(p, q, t=0.5):
    return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t


# ── Beam conditions ─────────────────────────────────────────────────────────


def beam_conditions():
    x0, x1, y = 110, 610, 170
    xm = (x0 + x1) / 2
    body = [f'<rect x="{x0}" y="{y - 6}" width="{x1 - x0}" height="12" fill="{AREA}" stroke="#000" stroke-width="2"/>']
    # Clamp at node 1
    body.append(f'<line x1="{x0}" y1="{y - 60}" x2="{x0}" y2="{y + 60}" stroke="#000" stroke-width="4"/>')
    body.append('<g stroke="#000" stroke-width="1">' + "".join(f'<line x1="{x0}" y1="{y - 54 + 14 * k}" x2="{x0 - 12}" y2="{y - 42 + 14 * k}"/>' for k in range(8)) + "</g>")
    # Distributed load over the first span
    body.append(f'<line x1="{x0}" y1="{y - 70}" x2="{xm}" y2="{y - 70}" stroke="{STRUCTURE}" stroke-width="1.5"/>')
    for k in range(7):
        x = x0 + 12 + (xm - x0 - 24) * k / 6
        body.append(f'<line x1="{fmt(x)}" y1="{y - 70}" x2="{fmt(x)}" y2="{y - 12}" stroke="{STRUCTURE}" stroke-width="1.5" marker-end="url(#arrow-structure)"/>')
    body.append(text((x0 + xm) / 2, y - 80, f"{italic('q')}({italic('x')})"))
    # Roller with a moment at node 2
    body.append(f'<polygon points="{xm},{y + 6} {xm - 16},{y + 34} {xm + 16},{y + 34}" fill="none" stroke="#000" stroke-width="2" stroke-linejoin="round"/>')
    body.append(f'<line x1="{xm - 26}" y1="{y + 40}" x2="{xm + 26}" y2="{y + 40}" stroke="#000" stroke-width="1.5"/>')
    body.append(f'<path d="M{xm + 30},{y - 8} A32,32 0 0 0 {xm - 30},{y - 8}" fill="none" stroke="{STRUCTURE}" stroke-width="2" marker-end="url(#arrow-structure)"/>')
    body.append(text(xm + 38, y - 34, italic("M"), anchor="start"))
    # Spring and force at node 3
    zig = " ".join(f"{fmt(x1 + (8 if k % 2 else -8) * (0 < k < 8))},{fmt(y + 6 + 7 * k)}" for k in range(9))
    body.append(f'<polyline points="{zig}" fill="none" stroke="{GOLD}" stroke-width="2.5" stroke-linejoin="round"/>')
    body.append(f'<line x1="{x1 - 22}" y1="{y + 62}" x2="{x1 + 22}" y2="{y + 62}" stroke="#000" stroke-width="1.5"/>')
    body.append(text(x1 + 16, y + 38, italic("k"), anchor="start"))
    body.append(f'<line x1="{x1}" y1="{y - 90}" x2="{x1}" y2="{y - 10}" stroke="{STRUCTURE}" stroke-width="2.5" marker-end="url(#arrow-structure)"/>')
    body.append(text(x1 + 12, y - 74, italic("F"), anchor="start"))
    # Nodes and their conditions
    for x, key, lines in (
        (x0, "1", ['{ type: "fixed" }']),
        (xm, "2", ['[{ type: "pinned" },', ' { type: "moment", moment }]']),
        (x1, "3", ['[{ type: "spring", stiffness },', ' { type: "force", force }]']),
    ):
        body.append(dot(x, y, 4))
        body.append(text(x, y + 92, f'node "{key}"', 14, weight="bold"))
        body += [text(x, y + 112 + 16 * k, line, 11, "#666") for k, line in enumerate(lines)]
    # Axes
    body.append(f'<line x1="24" y1="{y + 60}" x2="24" y2="{y + 20}" stroke="#000" stroke-width="1" marker-end="url(#arrow)"/>')
    body.append(f'<line x1="24" y1="{y + 60}" x2="60" y2="{y + 60}" stroke="#000" stroke-width="1" marker-end="url(#arrow)"/>')
    body += [text(24, y + 12, italic("w")), text(66, y + 64, italic("x"), anchor="start")]
    body += dimension(x0, y + 160, x1, y + 160, "10 m: nodes at x = 0, 5, 10", offset_y=20)
    return svg(720, y + 200, body, "Beam with a clamped end, a roller with an applied moment, and a spring with an applied force")


FIGURES = {
    "reference-elements.svg": reference_elements,
    "mesh-boundaries.svg": mesh_boundaries,
    "skewed-mesh.svg": skewed_mesh,
    "graded-mesh.svg": graded_mesh,
    "taylor-hood-elements.svg": taylor_hood,
    "beam-conditions.svg": beam_conditions,
}

if __name__ == "__main__":
    os.makedirs(OUTPUT, exist_ok=True)
    for file_name, draw in FIGURES.items():
        with open(os.path.join(OUTPUT, file_name), "w") as handle:
            handle.write(draw())
        print(f"Wrote static/assets/fundamentals/{file_name}")
