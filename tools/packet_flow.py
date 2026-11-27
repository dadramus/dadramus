# -*- coding: utf-8 -*-
"""Packet flow — pixel-art SVG, generated entirely by code.

Four lanes of traffic. In the middle stands a DPI inspection gate with a
sweeping scanner. Each packet arrives whole, splits into fragments, slips
through the gate as separate pieces and reassembles on the far side.

Everything is snapped to a grid and animated with calcMode="discrete",
so the motion reads as real pixel art.
"""
import os

# ---------------------------------------------------------------- grid
W, H = 640, 360
PITCH = 14
CELL = 10
COLS = W // PITCH + 1
ROWS = H // PITCH + 1


def X(i):
    return i * PITCH


def Y(j):
    return j * PITCH


# ---------------------------------------------------------------- layout
LANES = [6, 10, 14, 18]      # top row of each 2-cell-tall lane
GATE_C0, GATE_C1 = 19, 23    # gate columns
GATE_R0, GATE_R1 = 5, 20     # gate rows

START_I, END_I = 2, 40
NSTEP = END_I - START_I + 1

DUR = 9.0
SPLIT_IN = 16
SPLIT_OUT = 23
SPLIT_PX = 13

# ---------------------------------------------------------------- palette
FIELD = "#141038"
TRACK = "#232C63"
PKT = "#4FC3FF"
FRG = "#3FE0A0"
GATE_A = "#241C52"
GATE_B = "#312668"
GATE_HI = "#5B4BC4"
BEAM = "#FF4D6D"
EYE = "#FF2E55"


def f(v):
    s = "%.2f" % v
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def ktimes(n):
    return ";".join("%.4f" % (k / (n - 1.0)) for k in range(n))


def rect(x, y, w, h, fill, op=None, rx=1.2):
    o = "" if op is None else ' fill-opacity="%s"' % op
    fx = "" if fill is None else ' fill="%s"' % fill
    return ('<rect x="%s" y="%s" width="%s" height="%s" rx="%s"%s%s/>'
            % (f(x), f(y), f(w), f(h), f(rx), fx, o))


# ---------------------------------------------------------------- pixel font
FONT = {
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
}


def pixel_text(txt, x, y, px, colour, op=None):
    out = []
    o = "" if op is None else ' fill-opacity="%s"' % op
    for gi, ch in enumerate(txt):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit != "#":
                    continue
                out.append('<rect x="%s" y="%s" width="%d" height="%d" fill="%s"%s/>'
                           % (f(x + (gi * 6 + c) * px), f(y + r * px), px, px, colour, o))
    return "".join(out)


# ---------------------------------------------------------------- packet anim
def col_offset(k):
    if k < SPLIT_IN:
        return 0
    if k == SPLIT_IN:
        return SPLIT_PX // 2
    if k <= SPLIT_OUT:
        return SPLIT_PX
    if k == SPLIT_OUT + 1:
        return SPLIT_PX // 2
    return 0


def x_values(lane_y):
    return ";".join("%d %d" % (X(START_I + k), lane_y) for k in range(NSTEP))


def y_values(sign):
    return ";".join("%d 0" % int(sign * col_offset(k)) for k in range(NSTEP))


def fill_values():
    return ";".join(FRG if SPLIT_IN <= k <= SPLIT_OUT + 1 else PKT for k in range(NSTEP))


def packet(lane_j, begin):
    lane_y = Y(lane_j)
    g = ['<g>']
    g.append('<animateTransform attributeName="transform" type="translate" '
             'values="%s" keyTimes="%s" calcMode="discrete" dur="%ss" begin="%ss" '
             'repeatCount="indefinite"/>' % (x_values(lane_y), ktimes(NSTEP), f(DUR), f(begin)))
    g.append('<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.05;0.94;1" '
             'dur="%ss" begin="%ss" repeatCount="indefinite"/>' % (f(DUR), f(begin)))
    for c, sign in enumerate((-1, 0, 1)):
        g.append('<g fill="%s">' % PKT)
        if sign != 0:
            g.append('<animateTransform attributeName="transform" type="translate" '
                     'values="%s" keyTimes="%s" calcMode="discrete" dur="%ss" begin="%ss" '
                     'repeatCount="indefinite"/>'
                     % (y_values(sign), ktimes(NSTEP), f(DUR), f(begin)))
        g.append('<animate attributeName="fill" values="%s" keyTimes="%s" calcMode="discrete" '
                 'dur="%ss" begin="%ss" repeatCount="indefinite"/>'
                 % (fill_values(), ktimes(NSTEP), f(DUR), f(begin)))
        g.append(rect(c * PITCH, 0, CELL, CELL * 2 + 4, None))
        g.append(rect(c * PITCH + 2, 2, CELL - 4, 4, "#FFFFFF", "0.30"))
        g.append('</g>')
    g.append('</g>')
    return "".join(g)


# ---------------------------------------------------------------- build
svg = []
svg.append('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
           'role="img" aria-label="Pixel packets slipping past a DPI inspection gate">'
           % (W, H, W, H))
svg.append('<defs>'
           '<linearGradient id="bg" x1="0" y1="0" x2="0.4" y2="1">'
           '<stop offset="0" stop-color="#080714"/><stop offset="0.6" stop-color="#06050E"/>'
           '<stop offset="1" stop-color="#04030A"/></linearGradient>'
           '<radialGradient id="gateGlow" cx="50%" cy="50%" r="50%">'
           '<stop offset="0" stop-color="#FF2E55" stop-opacity="0.14"/>'
           '<stop offset="1" stop-color="#FF2E55" stop-opacity="0"/></radialGradient>'
           '<filter id="soft" x="-60%" y="-60%" width="220%" height="220%">'
           '<feGaussianBlur stdDeviation="6"/></filter>'
           '</defs>')

svg.append('<rect width="%d" height="%d" fill="url(#bg)"/>' % (W, H))

field = []
for j in range(ROWS):
    for i in range(COLS):
        field.append('<rect x="%d" y="%d" width="%d" height="%d" rx="1.2"/>'
                     % (X(i), Y(j), CELL, CELL))
svg.append('<g fill="%s" fill-opacity="0.40">%s</g>' % (FIELD, "".join(field)))

tracks = []
for j in LANES:
    yline = Y(j) + CELL + 2
    for i in range(COLS):
        if i % 2:
            continue
        tracks.append('<rect x="%d" y="%d" width="%d" height="4" rx="1"/>'
                      % (X(i), yline, CELL + 4))
svg.append('<g fill="%s" fill-opacity="0.8">%s</g>' % (TRACK, "".join(tracks)))

gcx = X((GATE_C0 + GATE_C1) / 2.0) + CELL / 2.0
gcy = Y((GATE_R0 + GATE_R1) / 2.0) + CELL / 2.0
svg.append('<ellipse cx="%s" cy="%s" rx="66" ry="150" fill="url(#gateGlow)"/>' % (f(gcx), f(gcy)))

gate = []
for j in range(GATE_R0, GATE_R1 + 1):
    for i in range(GATE_C0, GATE_C1 + 1):
        gate.append('<rect x="%d" y="%d" width="%d" height="%d" rx="1.2" fill="%s"/>'
                    % (X(i), Y(j), CELL, CELL, GATE_B if j % 2 == 0 else GATE_A))
svg.append("".join(gate))

for i in (GATE_C0, GATE_C1):
    svg.append(rect(X(i), Y(GATE_R0), CELL, Y(GATE_R1) + CELL - Y(GATE_R0), GATE_HI, "0.5"))

txt_w = 3 * 6 * 4 - 4
svg.append(pixel_text("DPI", 320 - txt_w / 2.0, Y(GATE_R0) - 46, 4, GATE_HI, "0.95"))

begins = []
for ln in range(len(LANES)):
    for k in range(3):
        begins.append((ln, -(ln * DUR / 12.0 + k * DUR / 3.0)))
for lane, b in begins:
    svg.append(packet(LANES[lane], b))

beam = ['<g>']
beam.append('<animateTransform attributeName="transform" type="translate" values="%s" '
            'dur="3.4s" repeatCount="indefinite" calcMode="discrete"/>'
            % ";".join("0 %d" % Y(j) for j in list(range(GATE_R0, GATE_R1 + 1)) +
                       list(range(GATE_R1 - 1, GATE_R0 - 1, -1))))
beam.append('<g filter="url(#soft)" opacity="0.6">%s</g>'
            % "".join('<rect x="%d" y="0" width="%d" height="%d" rx="2" fill="%s"/>'
                      % (X(i), CELL, CELL, BEAM) for i in range(GATE_C0, GATE_C1 + 1)))
beam.append("".join('<rect x="%d" y="0" width="%d" height="%d" rx="2" fill="%s"/>'
                    % (X(i), CELL, CELL, BEAM) for i in range(GATE_C0, GATE_C1 + 1)))
beam.append('</g>')
svg.append("".join(beam))

ex, ey = X(GATE_C0) + CELL + 2, Y(GATE_R0) + 16
svg.append('<g><animate attributeName="opacity" values="0.35;1;0.35" dur="2.1s" '
           'repeatCount="indefinite"/>'
           + rect(ex, ey, CELL, CELL, EYE, "0.95")
           + rect(ex + 2, ey + 2, 4, 4, "#FFFFFF", "0.9") + '</g>')

svg.append('<rect x="0.5" y="0.5" width="%d" height="%d" fill="none" stroke="#2A2456" stroke-opacity="0.65"/>'
           % (W - 1, H - 1))
svg.append('<g font-family="Cascadia Mono, Consolas, monospace" font-size="7.5" '
           'letter-spacing="2.6" fill="#413A6B">'
           '<text x="16" y="%d">PACKET FRAGMENTATION</text>'
           '<text x="%d" y="%d" text-anchor="end">DPI INSPECTION</text></g>'
           % (H - 12, W - 16, H - 12))
svg.append('</svg>')

out = "\n".join(svg)
_here = os.path.dirname(os.path.abspath(__file__))
_out = os.path.join(_here, "..", "assets", "packet-flow.svg")
os.makedirs(os.path.dirname(_out), exist_ok=True)
with open(_out, "w", encoding="utf-8") as fh:
    fh.write(out)
print("bytes", len(out))
