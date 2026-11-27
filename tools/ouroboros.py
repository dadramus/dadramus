# -*- coding: utf-8 -*-
"""Ouroboros — animated SVG generated entirely by code (no raster assets).

Body  : ribbon with cylindrical shading (per-slice gradients) + fine chevrons.
Head  : rounded stylised head, amber eye, dark mouth with the tail running in.
Motion: SMIL — the whole snake turns, the HUD arcs counter-rotate, eye pulses.
"""
import math

W, H = 640, 360
CX, CY = 320.0, 180.0
R0 = 124.0
A0 = math.radians(-58)
GAP = math.radians(30.0)
SWEEP = 2 * math.pi - GAP
WMAX = 44.0

def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def radius(t):
    env = ss(0, 0.12, t) * ss(1, 0.9, t)
    return R0 + 4.0 * math.sin(3.05 * math.pi * t + 0.35) * env

def width(t):
    return WMAX * (0.13 + 0.87 * ss(0, 0.34, t)) * (1 - 0.10 * max(0.0, (t - 0.85) / 0.15))

def ang(t):
    return A0 + SWEEP * t

def P(t, u=0.0):
    th = ang(t); r = radius(t); w = width(t)
    return (CX + math.cos(th) * (r + u * w / 2), CY + math.sin(th) * (r + u * w / 2))

def frame(t):
    th = ang(t)
    return (-math.sin(th), math.cos(th)), (math.cos(th), math.sin(th))

def f(v):
    s = "%.2f" % v
    s = s.rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"

def poly(pts):
    d = "M" + f(pts[0][0]) + "," + f(pts[0][1])
    d += "".join("L" + f(p[0]) + "," + f(p[1]) for p in pts[1:])
    return d + "Z"

def smooth_closed(pts):
    n = len(pts)
    d = "M" + f(pts[0][0]) + "," + f(pts[0][1])
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        d += "C" + f(c1[0]) + "," + f(c1[1]) + " " + f(c2[0]) + "," + f(c2[1]) + " " + f(p2[0]) + "," + f(p2[1])
    return d + "Z"

def body_outline(n=440):
    up = [P(i / n, 1.0) for i in range(n + 1)]
    dn = [P(i / n, -1.0) for i in range(n, -1, -1)]
    return poly(up + dn)

def edge_line(u, n=440):
    return "M" + "L".join(f(x) + "," + f(y) for x, y in (P(i / n, u) for i in range(n + 1)))

# ---------------------------------------------------------------- shading
LX, LY, LZ = -0.62, -0.58, 0.52

def diffuse(t, u):
    th = ang(t)
    ndotl = math.cos(th) * LX + math.sin(th) * LY
    base = math.sqrt(max(0.0, 1.0 - u * u))
    return max(0.0, u * ndotl + base * LZ), base

def shade(t, u):
    d, base = diffuse(t, u)
    spec = (d ** 16) * 0.95
    ao = 0.55 + 0.45 * base
    mix = ss(0.02, 0.46, t)          # tail side teal -> head side violet
    r = (8 + d * (58 + 58 * mix)) * ao + 205 * spec
    g = (7 + d * (112 - 40 * mix)) * ao + 198 * spec
    b = (20 + d * (118 + 52 * mix)) * ao + 245 * spec
    if u > 0.86:
        k = (u - 0.86) / 0.14
        r += 40 * k; g += 20 * k; b += 66 * k
    return "rgb(%d,%d,%d)" % (min(255, int(r)), min(255, int(g)), min(255, int(b)))

def slices(n=280):
    out, defs = [], []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        tm = (t0 + t1) / 2
        a0, b0 = P(t0, 1.0), P(t0, -1.0)
        a1, b1 = P(t1, 1.0), P(t1, -1.0)
        gid = "g%d" % i
        stops = "".join('<stop offset="%s" stop-color="%s"/>' % (f(k / 10.0), shade(tm, 1.0 - 2.0 * k / 10.0)) for k in range(11))
        defs.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>'
                    % (gid, f(a0[0]), f(a0[1]), f(b0[0]), f(b0[1]), stops))
        out.append('<path d="%s" fill="url(#%s)"/>' % (poly([a0, a1, b1, b0]), gid))
    return "\n".join(defs), "\n".join(out)

def chevrons(n=84):
    out = []
    for i in range(n):
        t = (i + 0.5) / n
        w = width(t)
        s_ = w * 0.30
        cols = max(2, int(round(w / (s_ * 0.80))))
        (tx, ty), (nx, ny) = frame(t)
        shift = 0.5 if i % 2 else 0.0
        for j in range(cols + 1):
            u = -0.82 + (j + 0.5 + shift) * 1.90 / (cols + 0.4)
            if u > 1.0 or u < -0.88:
                continue
            px, py = P(t, u)
            d_, _ = diffuse(t, u)
            op = 0.04 + 0.14 * d_
            dsc = ("M" + f(-0.50 * s_) + "," + f(-0.40 * s_) +
                   "C" + f(-0.88 * s_) + "," + f(-0.06 * s_) + " " + f(-0.64 * s_) + "," + f(0.48 * s_) + " 0," + f(0.52 * s_) +
                   "C" + f(0.64 * s_) + "," + f(0.48 * s_) + " " + f(0.88 * s_) + "," + f(-0.06 * s_) + " " + f(0.50 * s_) + "," + f(-0.40 * s_))
            out.append('<path d="%s" transform="matrix(%s,%s,%s,%s,%s,%s)" fill="none" stroke="#EDE4FF" stroke-opacity="%s" stroke-width="0.75"/>'
                       % (dsc, f(tx), f(ty), f(nx), f(ny), f(px), f(py), f(op)))
    return "\n".join(out)

# ---------------------------------------------------------------- head
def head_geom():
    neck = P(1.0, 0.0)
    bite = P(0.0, 0.0)
    dx, dy = bite[0] - neck[0], bite[1] - neck[1]
    dist = math.hypot(dx, dy)
    return neck, dx / dist, dy / dist, dist

def head_parts():
    neck, ux, uy, dist = head_geom()
    tf = "matrix(%s,%s,%s,%s,%s,%s)" % (f(ux), f(uy), f(-uy), f(ux), f(neck[0]), f(neck[1]))
    S = dist + 15.0
    def X(p): return p * S

    pts = [(-0.30, 0.00), (-0.26, -0.16), (-0.12, -0.23), (0.10, -0.25), (0.34, -0.25),
           (0.58, -0.23), (0.80, -0.17), (0.94, -0.085), (1.00, 0.00), (0.94, 0.075),
           (0.80, 0.135), (0.58, 0.185), (0.34, 0.21), (0.10, 0.205), (-0.12, 0.19), (-0.26, 0.15)]
    outline = smooth_closed([(X(x), y * S) for x, y in pts])

    mouth = [(0.68, -0.06), (0.86, -0.05), (0.96, -0.035), (1.00, 0.00), (0.96, 0.035), (0.86, 0.05), (0.70, 0.055)]
    mouth_d = smooth_closed([(X(x), y * S) for x, y in mouth])
    return tf, outline, mouth_d, S

def head_grad(S):
    return ('<linearGradient id="head" gradientUnits="userSpaceOnUse" x1="0" y1="%s" x2="0" y2="%s">'
            '<stop offset="0" stop-color="#160D2C"/><stop offset="0.10" stop-color="#4C3494"/>'
            '<stop offset="0.22" stop-color="#9071F2"/><stop offset="0.30" stop-color="#B9A2FF"/>'
            '<stop offset="0.40" stop-color="#7E5EDA"/><stop offset="0.58" stop-color="#452E84"/>'
            '<stop offset="0.78" stop-color="#251742"/><stop offset="1" stop-color="#0B0618"/></linearGradient>'
            % (f(-0.26 * S), f(0.22 * S)))

def head_svg():
    tf, outline, mouth_d, S = head_parts()
    def X(p): return p * S
    g = ['<g transform="%s">' % tf]
    g.append('<path d="%s" fill="url(#head)" stroke="#08040F" stroke-opacity="0.85" stroke-width="0.8"/>' % outline)
    g.append('<path d="%s" fill="#08030D"/>' % mouth_d)
    ex, ey = X(0.40), -0.095 * S
    g.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#0B0620" opacity="0.8"/>' % (f(ex), f(ey), f(S * 0.088), f(S * 0.076)))
    g.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="url(#iris)"/>' % (f(ex), f(ey), f(S * 0.058), f(S * 0.056)))
    g.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#05030B"/>' % (f(ex), f(ey), f(S * 0.014), f(S * 0.050)))
    g.append('<circle cx="%s" cy="%s" r="%s" fill="#FFF" fill-opacity="0.92"/>' % (f(ex - S * 0.019), f(ey - S * 0.018), f(S * 0.015)))
    g.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="none" stroke="#FFC46B" stroke-width="0.9">'
             '<animate attributeName="stroke-opacity" values="0.12;0.55;0.12" dur="3.8s" repeatCount="indefinite"/></ellipse>'
             % (f(ex), f(ey), f(S * 0.10), f(S * 0.086)))
    g.append('<path d="M%s,%s C%s,%s %s,%s %s,%s" fill="none" stroke="#E6DAFF" stroke-opacity="0.42" stroke-width="1.1"/>'
             % (f(X(0.28)), f(-0.185 * S), f(X(0.34)), f(-0.225 * S), f(X(0.46)), f(-0.215 * S), f(X(0.54)), f(-0.175 * S)))
    g.append('<path d="M%s,%s C%s,%s %s,%s %s,%s" fill="none" stroke="#E6DAFF" stroke-opacity="0.55" stroke-width="1.2"/>'
             % (f(X(-0.13)), f(-0.13 * S), f(X(0.06)), f(-0.215 * S), f(X(0.28)), f(-0.235 * S), f(X(0.46)), f(-0.215 * S)))
    g.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#07040D" opacity="0.85"/>'
             % (f(X(0.855)), f(-0.018 * S), f(S * 0.014), f(S * 0.010)))
    g.append('<path d="M%s,%s C%s,%s %s,%s %s,%s" fill="none" stroke="#0A0518" stroke-opacity="0.5" stroke-width="0.9"/>'
             % (f(X(0.92)), f(0.055 * S), f(X(0.80)), f(0.10 * S), f(X(0.62)), f(0.13 * S), f(X(0.40)), f(0.15 * S)))
    for (hx, hy, sc) in [(0.14, -0.14, 0.05), (0.26, -0.155, 0.045), (0.38, -0.145, 0.042), (0.20, -0.07, 0.042)]:
        g.append('<path d="M%s,%s C%s,%s %s,%s %s,%s" fill="none" stroke="#EDE4FF" stroke-opacity="0.13" stroke-width="0.8"/>'
                 % (f(X(hx) - S * sc), f(hy * S - S * sc * 0.4), f(X(hx)), f(hy * S + S * sc * 0.6),
                    f(X(hx) + S * sc), f(hy * S - S * sc * 0.4), f(X(hx) + S * sc * 1.5), f(hy * S - S * sc * 0.8)))
    g.append('<ellipse cx="%s" cy="0" rx="%s" ry="%s" fill="#05030C" opacity="0.55" filter="url(#soft)"/>'
             % (f(X(-0.15)), f(S * 0.075), f(S * 0.19)))
    g.append('</g>')
    return "\n".join(g)

def tail_tip(tend=0.10, n=26):
    up = [P(tend * i / n, 1.0) for i in range(n + 1)]
    dn = [P(tend * i / n, -1.0) for i in range(n, -1, -1)]
    return poly(up + dn)

# ---------------------------------------------------------------- build
body = body_outline()
sdefs, sbody = slices(280)
chev = chevrons(84)

svg = []
svg.append('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="Уроборос — змея, пожирающая свой хвост">' % (W, H, W, H))
svg.append('<defs>')
svg.append('''<linearGradient id="bg" x1="0" y1="0" x2="0.6" y2="1">
    <stop offset="0" stop-color="#0E0B1E"/><stop offset="0.55" stop-color="#080613"/><stop offset="1" stop-color="#05040A"/>
  </linearGradient>
  <radialGradient id="halo" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#7C5CFF" stop-opacity="0.10"/>
    <stop offset="0.55" stop-color="#5B3BD8" stop-opacity="0.05"/>
    <stop offset="1" stop-color="#7C5CFF" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="vig" cx="50%" cy="50%" r="58%">
    <stop offset="0.45" stop-color="#05040A" stop-opacity="0"/>
    <stop offset="1" stop-color="#05040A" stop-opacity="0.9"/>
  </radialGradient>
  <linearGradient id="tailG" gradientUnits="userSpaceOnUse" x1="__T1__" y1="__T2__" x2="__T3__" y2="__T4__">
    <stop offset="0" stop-color="#7A5CD0"/><stop offset="0.45" stop-color="#3A2470"/><stop offset="1" stop-color="#120B24"/>
  </linearGradient>
  <radialGradient id="iris" cx="42%" cy="36%" r="70%">
    <stop offset="0" stop-color="#FFF0C9"/><stop offset="0.35" stop-color="#FFC24A"/>
    <stop offset="0.75" stop-color="#E8791A"/><stop offset="1" stop-color="#8E3208"/>
  </radialGradient>
  <filter id="soft" x="-70%" y="-70%" width="240%" height="240%"><feGaussianBlur stdDeviation="2.4"/></filter>
  <filter id="bloom" x="-45%" y="-45%" width="190%" height="190%"><feGaussianBlur stdDeviation="11"/></filter>''')
svg.append(sdefs)
svg.append(head_grad(head_parts()[3]))
svg.append('</defs>')

svg.append('<rect width="%d" height="%d" rx="18" fill="url(#bg)"/>' % (W, H))
svg.append('<ellipse cx="%s" cy="%s" rx="180" ry="180" fill="url(#halo)">'
           '<animate attributeName="opacity" values="0.7;1;0.7" dur="6s" repeatCount="indefinite"/></ellipse>' % (f(CX), f(CY)))

cells = []
for gy in range(18, H - 8, 17):
    for gx in range(18, W - 8, 17):
        dx, dy = gx + 4 - CX, gy + 4 - CY
        if dx * dx + dy * dy < 166 * 166:
            continue
        cells.append('<rect x="%d" y="%d" width="8" height="8" rx="2"/>' % (gx, gy))
svg.append('<g fill="#8B7BFF" fill-opacity="0.05">' + "".join(cells) + '</g>')

svg.append('<g>')
svg.append('<animateTransform attributeName="transform" type="rotate" from="0 %s %s" to="360 %s %s" dur="26s" repeatCount="indefinite"/>' % (f(CX), f(CY), f(CX), f(CY)))
svg.append('<g filter="url(#bloom)" opacity="0.45"><path d="%s" fill="none" stroke="#7C5CFF" stroke-opacity="0.45" stroke-width="8"/></g>' % body)
svg.append('<path d="%s" fill="#1B1236"/>' % body)
svg.append(sbody)
svg.append('<clipPath id="clip"><path d="%s"/></clipPath>' % body)
svg.append('<g clip-path="url(#clip)">%s</g>' % chev)
svg.append('<path d="%s" fill="none" stroke="#D9CDFF" stroke-opacity="0.16" stroke-width="4" filter="url(#soft)"/>' % edge_line(0.42))
svg.append('<path d="%s" fill="none" stroke="#C3B0FF" stroke-opacity="0.50" stroke-width="1.1"/>' % edge_line(1.0))

svg.append(head_svg())
_tf, _outline, _mouth, _S = head_parts()
svg.append('<clipPath id="mouthclip"><path d="%s" transform="%s"/></clipPath>' % (_mouth, _tf))
svg.append('<path d="%s" fill="url(#tailG)" clip-path="url(#mouthclip)"/>' % tail_tip())
svg.append('</g>')

svg.append('<g fill="none">')
svg.append('<circle cx="%s" cy="%s" r="168" stroke="#7C5CFF" stroke-opacity="0.13" stroke-width="1" stroke-dasharray="2 9">'
           '<animateTransform attributeName="transform" type="rotate" from="360 %s %s" to="0 %s %s" dur="70s" repeatCount="indefinite"/></circle>'
           % (f(CX), f(CY), f(CX), f(CY), f(CX), f(CY)))
svg.append('</g>')

svg.append('<rect width="%d" height="%d" rx="18" fill="url(#vig)"/>' % (W, H))
svg.append('<rect x="0.5" y="0.5" width="%d" height="%d" rx="17.5" fill="none" stroke="#7C5CFF" stroke-opacity="0.12"/>' % (W - 1, H - 1))
svg.append('<g font-family="Cascadia Mono, Consolas, monospace" font-size="7.5" letter-spacing="2.8" fill="#4B4470">'
           '<text x="20" y="%d">OUROBOROS</text><text x="%d" y="%d" text-anchor="end">ENDLESS LOOP</text></g>' % (H - 14, W - 20, H - 14))
svg.append('</svg>')

out = ("\n".join(svg)
       .replace("__T1__", f(P(0.0, 1.0)[0])).replace("__T2__", f(P(0.0, 1.0)[1]))
       .replace("__T3__", f(P(0.10, -1.0)[0])).replace("__T4__", f(P(0.10, -1.0)[1])))
import os
_here = os.path.dirname(os.path.abspath(__file__))
_out = os.path.join(_here, "..", "assets", "ouroboros.svg")
os.makedirs(os.path.dirname(_out), exist_ok=True)
open(_out, "w", encoding="utf-8").write(out)
print("bytes", len(out))
