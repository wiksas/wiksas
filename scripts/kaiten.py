# Draws assets/kaiten.svg: the belt of github.com/wiksas/kaiten-zushi as one 24-second loop.
# Needs fontTools and Zen Kaku Gothic New Bold (OFL): python scripts/kaiten.py ZenKakuGothicNew-Bold.ttf
import math
import random
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

W, H, CX, CY, R = 1200, 740, 600, 370, 160
P = 24                      # belt positions; obsluga.c moves every plate one position a second
STEP = math.pi * R / 6      # six positions on each straight and on each bend
HALF = 3 * STEP             # half of a straight
MOVE = 0.45                 # part of each second spent moving
RED, WOOD, WOOD_DARK, INK, PAPER = "#c40d12", "#c08a55", "#8f6238", "#141312", "#f6f1e7"
PLATES = {10: "#a9c3cd", 15: RED, 20: "#e0ab3c"}
SEATS = [1] * 10 + [2] * 6 + [3] * 4 + [4] * 4   # NUM_LADA 6, NUM_1OS 4, NUM_2OS 6, NUM_3OS 4, NUM_4OS 4

font = TTFont(sys.argv[1])
glyphs, cmap, upm = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
css, n = [], 0


def text(s, x, y, size, fill="#fff", anchor="middle"):
    k = size / upm
    width = sum(glyphs[cmap[ord(c)]].width for c in s) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    out = []
    for c in s:
        g = glyphs[cmap[ord(c)]]
        pen = SVGPathPen(glyphs, lambda v: f"{v:.0f}")
        g.draw(pen)
        if pen.getCommands():
            out.append(f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{pen.getCommands()}"/>')
        x += g.width * k
    return f'<g fill="{fill}">{"".join(out)}</g>'


def at(pos):
    """Point on the belt and its outward angle. Position 0 is the cook, the first one on the top straight."""
    d = ((pos + 0.5) % P) * STEP
    side = 6 * STEP
    if d < side:
        return CX - HALF + d, CY - R, 0
    if d < 2 * side:
        a = (d - side) / R
        return CX + HALF + R * math.sin(a), CY - R * math.cos(a), math.degrees(a)
    if d < 3 * side:
        return CX + HALF - (d - 2 * side), CY + R, 180
    a = (d - 3 * side) / R
    return CX - HALF - R * math.sin(a), CY + R * math.cos(a), 180 + math.degrees(a)


def anim(points, fmt, prop="transform"):
    """One 24 s loop from (second, value[, easing]) points; the value wraps from the last point to the first."""
    global n
    n += 1
    pts = sorted((round(t % P, 3), v, e[0] if e else "") for t, v, *e in points)
    (t0, v0, _), (t1, v1, _) = pts[-1], pts[0]
    f = (P - t0) / (P - t0 + t1) if t1 or t0 != P else 0
    mid = tuple(a + (b - a) * f for a, b in zip(v0, v1))
    if pts[0][0] > 0:
        pts.insert(0, (0, mid, ""))
    pts.append((P, pts[0][1] if pts[0][0] == 0 else mid, ""))
    ease = {"out": "animation-timing-function:cubic-bezier(.23,1,.32,1)", "": ""}
    css.append(f"@keyframes a{n}{{" + "".join(
        f"{t / P * 100:.3f}%{{{prop}:{fmt.format(*(round(x, 2) for x in v))};{ease[e]}}}" for t, v, e in pts) + "}")
    return f'style="animation-name:a{n}"'


MOVE_FMT = "translate({}px,{}px) scale({})"


def nigiri(x, top, stripe):
    return (f'<g transform="translate({x} 0)"><rect x="-6.5" y="-14" width="13" height="28" rx="6" fill="#fff"/>'
            f'<rect x="-5.5" y="-12.5" width="11" height="25" rx="5" fill="{top}"/>'
            f'<path d="M-5 -5L5 -9M-5 2L5 -2M-5 9L5 5" stroke="{stripe}" stroke-width="1.8"/></g>')


def maki(x, y, core):
    return (f'<circle cx="{x}" cy="{y}" r="8" fill="#1d2b22"/><circle cx="{x}" cy="{y}" r="6.2" fill="#fff"/>'
            f'<circle cx="{x}" cy="{y}" r="2.9" fill="{core}"/>')


FOOD = {
    "salmon": nigiri(-7.5, "#f58a4b", "#ffd0ad") + nigiri(7.5, "#f58a4b", "#ffd0ad"),
    "tuna": nigiri(-7.5, "#b8283a", "#e27a83") + nigiri(7.5, "#b8283a", "#e27a83"),
    "tamago": "".join(f'<g transform="translate({x} 0)"><rect x="-6.5" y="-14" width="13" height="28" rx="4" fill="#fff"/>'
                      f'<rect x="-5.5" y="-13" width="11" height="26" rx="2.5" fill="#f7cf57"/>'
                      f'<rect x="-6.5" y="-3" width="13" height="6" fill="#1d2b22"/></g>' for x in (-7.5, 7.5)),
    "maki": maki(0, -8.5, "#f58a4b") + maki(-8.5, 6, "#6fae4e") + maki(8.5, 6, "#f58a4b"),
    "special": nigiri(-13, "#f58a4b", "#ffd0ad") + nigiri(1, "#b8283a", "#e27a83") + maki(15, -8.5, "#6fae4e") + maki(15, 8.5, "#f58a4b"),
}
MENU = [("maki", 10), ("tamago", 10), ("salmon", 15), ("tuna", 20)]


def plate(color, special=False):
    if special:
        return (f'<circle r="29" fill="{INK}"/><circle r="27" fill="none" stroke="#e0ab3c" stroke-width="3"/>')
    return f'<circle r="25" fill="{color}"/><circle r="18.5" fill="#fff" fill-opacity=".22"/>'


def dish(food, price):
    return plate(PLATES.get(price), price > 20) + FOOD[food]


def guest(x, y, turn, shirt, hair):
    return (f'<g transform="translate({x} {y}) rotate({turn})"><ellipse rx="19" ry="10.5" cy="3" fill="{shirt}"/>'
            f'<circle r="10.5" fill="{hair}"/><path d="M-6 -7.6A10.5 10.5 0 0 1 6 -7.6Q0 -4 -6 -7.6Z" fill="#edbd96"/></g>')


# Who takes what. Every plate leaves the cook when its position passes him, second c, and is eaten at table e.
rnd = random.Random(8)
special = {2: 21, 10: 13, 17: 18}   # cook's second -> table that ordered through the message queue
plan, busy = [], {}


def free(table, t):
    return all(min((t - u) % P, (u - t) % P) >= 7 for u in busy.get(table, []))


for c, e in special.items():
    busy.setdefault(e, []).append((c + e) % P)
for c in range(P):
    if c in special:
        plan.append((c, special[c], "special", 40))
        continue
    options = [e for e in range(2, P) if free(e, c + e)]
    e = min(options, key=lambda e: (len(busy.get(e, [])) / SEATS[e], rnd.random()))   # bigger groups eat more
    busy.setdefault(e, []).append((c + e) % P)
    plan.append((c, e, *MENU[rnd.randrange(len(MENU))]))

# Belt
belt_d = (f"M{CX - HALF:.1f} {CY - R}H{CX + HALF:.1f}A{R} {R} 0 0 1 {CX + HALF:.1f} {CY + R}"
          f"H{CX - HALF:.1f}A{R} {R} 0 0 1 {CX - HALF:.1f} {CY - R}Z")
out = [f'<rect width="{W}" height="{H}" fill="{INK}"/>']
out.append(f'<path d="{belt_d}" fill="#211f1d" stroke="{WOOD_DARK}" stroke-width="84"/>'
           f'<path d="{belt_d}" fill="none" stroke="{WOOD}" stroke-width="78"/>'
           f'<path d="{belt_d}" fill="none" stroke="#3a3a3c" stroke-width="64"/>'
           f'<path class="slats" d="{belt_d}" fill="none" stroke="#4a4a4d" stroke-width="64" stroke-dasharray="2 {STEP / 4 - 2:.4f}"/>')
css.append(f"@keyframes slats{{{MOVE * 100:.0f}%,to{{stroke-dashoffset:{-STEP:.3f}px}}}}"
           ".slats{animation:slats 1s cubic-bezier(.65,0,.35,1) infinite}")

# Tables, guests, and the plate each guest lifts off the belt
SHIRTS = ["#e9e4da", "#7d8f98", "#b9b2a6", "#5d6f7a"]
HAIR = ["#2a1d17", "#4a2f20", "#0d0c0c", "#7a5230"]
x0, y0, _ = at(0)
x5, _, _ = at(5)
out.append(f'<rect x="{x0 - 38:.1f}" y="{y0 - 82}" width="{x5 - x0 + 76:.1f}" height="40" rx="5" fill="{WOOD}"/>'
           f'<path d="M{x0 - 30:.1f} {y0 - 62}H{x5 + 30:.1f}" stroke="{WOOD_DARK}" stroke-width="1.5" opacity=".55"/>')
served = []
for pos in range(P):
    x, y, a = at(pos)
    seats = SEATS[pos]
    look = lambda i: (SHIRTS[(pos * 3 + i) % 4], HAIR[(pos + i * 3) % 4])
    if pos < 6:
        table, spot, people = "", 62, [(0, -100, 180)]
    else:
        w, d = {1: (46, 42), 2: (56, 48), 3: (62, 50), 4: (52, 84)}[seats]
        spot = 44 + (d / 2 if seats < 4 else 42)
        table = (f'<rect x="{-w / 2}" y="{-44 - d}" width="{w}" height="{d}" rx="6" fill="{WOOD}"/>'
                 f'<rect x="{-w / 2 + 4}" y="{-40 - d}" width="{w - 8}" height="{d - 8}" rx="3" fill="none" stroke="{WOOD_DARK}" stroke-width="1.5" opacity=".55"/>')
        people = {1: [(0, -104, 180)], 2: [(-20, -110, 180), (20, -110, 180)],
                  3: [(-25, -103, 135), (0, -122, 180), (25, -103, 225)],
                  4: [(-42, -66, 90), (-42, -106, 90), (42, -66, 270), (42, -106, 270)]}[seats]
    times = sorted((c + e) % P for c, e, *_ in plan if e == pos)
    who = "".join(guest(px, py, turn, *look(i)) for i, (px, py, turn) in enumerate(people))
    if times:
        pts = []
        for t in times:
            pts += [(t + .5, (0,)), (t + .75, (7,), "out"), (t + 1.5, (0,))]
        who = f'<g class="l" {anim(pts, "translateY({}px)")}>{who}</g>'
    out.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})">{table}{who}</g>')
    for c, e, food, price in plan:
        if e != pos:
            continue
        t = c + e + .6
        dx, dy = -math.sin(math.radians(-a)) * spot, -math.cos(math.radians(-a)) * spot
        small = .82 if price > 20 else .8
        move = anim([(t - .02, (0, 0, 1), "out"), (t + .5, (dx, dy, small)), (t + 5.2, (dx, dy, small)), (t + 5.5, (dx, dy, 0)), (t - .05, (0, 0, 0))], MOVE_FMT)
        # the food goes in two bites, then the empty plate is cleared
        bites = anim([(t, (1,)), (t + 2.2, (1,)), (t + 2.4, (.7,)), (t + 3.6, (.7,)), (t + 3.8, (0,)), (t + 6, (0,)), (t - .06, (0,)), (t - .05, (1,))], "scale({})")
        served.append(f'<g transform="translate({x:.1f} {y:.1f})"><g class="l" {move}>{plate(PLATES.get(price), price > 20)}<g class="l" {bites}>{FOOD[food]}</g></g></g>')

# Belt plates: one shared path animation, each slot a second behind the next.
# A plate rolls into position k during second k, so it is in front of the cook when he puts it down.
stops = []
SUB = 6
for k in range(P):
    for i in range(SUB + 1):
        f = i / SUB
        q = 4 * f ** 3 if f < .5 else 1 - (-2 * f + 2) ** 3 / 2
        x, y, _ = at(k - 1 + q)
        stops.append(f"{(k + MOVE * f) / P * 100:.3f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}")
x, y, _ = at(-1)
css.append("@keyframes go{" + "".join(stops) + f"to{{transform:translate({x:.1f}px,{y:.1f}px)}}}}.p{{animation:go {P}s linear infinite}}")
for c, e, food, price in plan:
    on = c + .5
    ride = anim([(on - .02, (0, 52, 0)), (on, (0, 52, .7), "out"), (on + .4, (0, 0, 1)), (c + e + .6, (0, 0, 1)), (c + e + .61, (0, 0, 0))], MOVE_FMT)
    out.append(f'<g class="p" style="animation-delay:{c - P}s"><g class="l" {ride}>{dish(food, price)}</g></g>')
out += served

# Middle: the cook, his order rail, what the belt is, what the plates cost
sx, sy = 640, CY
out.append(f'<circle cx="{sx}" cy="{sy}" r="106" fill="{RED}"/>' + text("24 plates in", sx, sy - 6, 27) + text("shared memory", sx, sy + 28, 27))
kx, ky = at(0)[0], CY - R + 78
arm = []
for c in range(P):
    arm += [(c + .3, (6,)), (c + .55, (-9,), "out"), (c + .95, (6,))]
out.append(f'<g transform="translate({kx:.1f} {ky})"><g class="l" {anim(arm, "translateY({}px)")}>'
           f'<rect x="-21" y="-24" width="9" height="26" rx="4.5" fill="#edbd96"/><rect x="12" y="-24" width="9" height="26" rx="4.5" fill="#edbd96"/></g>'
           f'<ellipse rx="27" ry="15" cy="4" fill="{PAPER}"/><circle r="16" fill="#fff"/><circle r="16" fill="none" stroke="#cfc7b8" stroke-width="2"/>'
           f'<path d="M-9 -5Q0 -12 9 -5M-9 3Q0 10 9 3M0 -9V9" fill="none" stroke="#cfc7b8" stroke-width="2"/></g>')
rx, ry = kx, CY + 30
out.append(f'<rect x="{rx - 62:.1f}" y="{ry - 24}" width="124" height="7" rx="3.5" fill="#8b8b8f"/>' + text("message queue", rx, ry - 38, 22))
for i, (c, table) in enumerate(special.items()):
    tx, ty, a = at(table)
    dx, dy = tx + math.sin(math.radians(a)) * 80, ty - math.cos(math.radians(a)) * 80
    hx = rx + (i - 1) * 38
    s = c - 4.5
    move = anim([(s - .02, (dx, dy, 0)), (s, (dx, dy, .4), "out"), (s + .5, (dx, dy, 1.25)), (s + .9, (dx, dy, 1.25)),
                 (s + 2, (hx, ry, 1)), (c - .3, (hx, ry, 1), "out"), (c + .2, (kx, ky, .3)), (c + .22, (kx, ky, 0))], MOVE_FMT)
    out.append(f'<g class="l" {move}><rect x="-15" y="-20" width="30" height="40" rx="2" fill="{PAPER}"/>'
               f'<path d="M-9 -11H9M-9 -4H4" stroke="#8b8478" stroke-width="2.5"/>{text("40", 0, 14, 15, RED)}</g>')
for i, (price, label) in enumerate([(10, "10 PLN"), (15, "15 PLN"), (20, "20 PLN"), (40, "special")]):
    y = CY - 78 + i * 52
    out.append(f'<g transform="translate(802 {y}) scale(.72)">{plate(PLATES.get(price), price > 20)}</g>' + text(label, 832, y + 8, 22, anchor="start"))

# Labels
out.append(text("counter", CX, 72, 26))
out.append(text("cook", kx + 62, ky + 10, 22))
for label, x, y, anchor in [("tables", 1102, 196, "start"), ("for 1", 1102, 226, "start"), ("tables for 2", 800, 702, "middle"),
                            ("tables for 3", 330, 702, "middle"), ("tables", 98, 196, "end"), ("for 4", 98, 226, "end")]:
    out.append(text(label, x, y, 26, anchor=anchor))

css.append(f".l{{animation-duration:{P}s;animation-iteration-count:infinite;animation-timing-function:linear}}")
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><style>{"".join(css)}'
       "@media (prefers-reduced-motion:reduce){*{animation-play-state:paused!important}}</style>" + "".join(out) + "</svg>\n")
target = Path(__file__).parent.parent / "assets" / "kaiten.svg"
target.write_text(svg, encoding="utf-8", newline="\n")
print(target, len(svg) // 1024, "KB")
