#!/usr/bin/env python3
"""COSMIC Noir — icon builder.

Every icon is drawn by hand on a 128-unit grid (see DESIGN.md). This script
only holds the shared parts (materials, light rim, pixel snapping) and the
hand-placed geometry of each glyph, then writes plain SVG files (no filters).

usage: build_icons.py [theme_dir]   (default: the folder above src/)
"""
import math
import os
import sys

# ---------------------------------------------------------------- palette --
GLYPH = '#EEF0F3'     # ice white, the only glyph colour
ACCENT = '#EB4677'    # single accent (system accent #B6174B, lifted for black)

# material planes: (top, bottom) of a subtle vertical gradient
PLANES = {
    'recess': ('#030304', '#0E0F11'),   # P-1  screens, wells, glass
    'back':   ('#17181B', '#09090B'),   # P-½  plates behind (folder back)
    'body':   ('#2A2B2F', '#111214'),   # P0   main body
    'raised': ('#3B3D42', '#1B1C20'),   # P+1  parts sitting on the body
    'front':  ('#323338', '#141518'),   # P0+  folder front plate
}
# light rim (inner edge) per plane: (offset, colour, opacity)
RIMS = {
    'recess': [(0, '#000', .9), (.35, '#000', 0), (.7, '#fff', 0), (1, '#fff', .16)],
    'back':   [(0, '#fff', .30), (.35, '#fff', .10), (1, '#fff', .06)],
    'body':   [(0, '#fff', .50), (.30, '#fff', .15), (1, '#fff', .09)],
    'raised': [(0, '#fff', .58), (.30, '#fff', .20), (1, '#fff', .11)],
    'front':  [(0, '#fff', .62), (.12, '#fff', .16), (1, '#fff', .08)],
}


def f(v):
    s = f'{v:.3f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def rr(x, y, w, h, r):
    """Rounded rectangle path."""
    r = max(0, min(r, w / 2, h / 2))
    if r == 0:
        return f'M{f(x)} {f(y)}H{f(x+w)}V{f(y+h)}H{f(x)}Z'
    a = f'A{f(r)} {f(r)} 0 0 1 '
    return (f'M{f(x+r)} {f(y)}H{f(x+w-r)}{a}{f(x+w)} {f(y+r)}V{f(y+h-r)}'
            f'{a}{f(x+w-r)} {f(y+h)}H{f(x+r)}{a}{f(x)} {f(y+h-r)}V{f(y+r)}'
            f'{a}{f(x+r)} {f(y)}Z')


def circ(cx, cy, r):
    return (f'M{f(cx-r)} {f(cy)}A{f(r)} {f(r)} 0 1 0 {f(cx+r)} {f(cy)}'
            f'A{f(r)} {f(r)} 0 1 0 {f(cx-r)} {f(cy)}Z')


class Icon:
    """One SVG at one optical size ('tier')."""

    def __init__(self, tier):
        self.t = tier                                   # 16, 24, 32 or 'L'
        self.p = None if tier == 'L' else 128 / tier    # units per pixel
        # glyph stroke: 8u (=1px@16, 2px@32, 3px@48, 8px@128); 2px at 24
        self.sw = {16: 8, 24: 128 / 12, 32: 8, 'L': 8}[tier]
        self.rimw = self.p if self.p else 2.5           # light rim width
        self.small = tier in (16, 24)
        self.defs, self.els, self.n = [], [], 0

    # --------------------------------------------------- pixel snapping --
    def E(self, v):
        """Snap a filled edge to the pixel grid."""
        return round(v / self.p) * self.p if self.p else v

    def C(self, v, w=None):
        """Snap a stroke centre so the stroke covers whole pixels."""
        if not self.p:
            return v
        wpx = round((self.sw if w is None else w) / self.p)
        if wpx % 2:
            return (math.floor(v / self.p) + 0.5) * self.p
        return round(v / self.p) * self.p

    def R(self, r):
        return max(self.p, round(r / self.p) * self.p) if self.p else r

    def box(self, x, y, w, h, r):
        """Snapped filled rounded rect path."""
        x0, y0, x1, y1 = self.E(x), self.E(y), self.E(x + w), self.E(y + h)
        return rr(x0, y0, x1 - x0, y1 - y0, self.R(r) if r else 0)

    def sbox(self, x, y, w, h, r, sw=None):
        """Snapped stroke-centred rounded rect path."""
        x0, y0 = self.C(x, sw), self.C(y, sw)
        x1, y1 = self.C(x + w, sw), self.C(y + h, sw)
        return rr(x0, y0, x1 - x0, y1 - y0, r)

    def pts(self, P, closed=False, snap=True, sw=None):
        c = (lambda v: self.C(v, sw)) if snap else (lambda v: v)
        d = 'M' + 'L'.join(f'{f(c(x))} {f(c(y))}' for x, y in P)
        return d + ('Z' if closed else '')

    # ------------------------------------------------------------ output --
    def uid(self, pre):
        self.n += 1
        return f'{pre}{self.n}'

    def grad(self, stops, x2=0, y2=1):
        gid = self.uid('g')
        s = ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>'
                    for o, c, a in stops)
        self.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" '
                         f'x2="{x2}" y2="{y2}">{s}</linearGradient>')
        return f'url(#{gid})'

    def add(self, s):
        self.els.append(s)

    def material(self, d, plane='body', shadow=False, rim=True, tf=''):
        """A solid piece of matte black material with its light rim."""
        t = f' transform="{tf}"' if tf else ''
        if shadow and self.t != 16:
            # hard contact shadow: offset copies, no blur
            steps = [(4, .10), (2, .24)] if self.t == 'L' else [(self.p, .28)]
            for dy, op in steps:
                self.add(f'<g transform="translate(0 {f(dy)})"><path d="{d}"{t} '
                         f'fill="#000" fill-opacity="{op}"/></g>')
        top, bot = PLANES[plane]
        self.add(f'<path d="{d}"{t} fill="{self.grad([(0, top, 1), (1, bot, 1)])}"/>')
        if rim:
            cid = self.uid('c')
            self.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
            self.add(f'<path d="{d}"{t} fill="none" stroke="{self.grad(RIMS[plane])}" '
                     f'stroke-width="{f(self.rimw * 2)}" clip-path="url(#{cid})"/>')

    def stroke(self, d, color=GLYPH, w=None, op=1, cap='round', join='round', tf=''):
        w = self.sw if w is None else w
        t = f' transform="{tf}"' if tf else ''
        o = f' stroke-opacity="{op}"' if op != 1 else ''
        self.add(f'<path d="{d}"{t} fill="none" stroke="{color}"{o} '
                 f'stroke-width="{f(w)}" stroke-linecap="{cap}" stroke-linejoin="{join}"/>')

    def fill(self, d, color=GLYPH, op=1, tf=''):
        t = f' transform="{tf}"' if tf else ''
        o = f' fill-opacity="{op}"' if op != 1 else ''
        self.add(f'<path d="{d}"{t} fill="{color}"{o}/>')

    def svg(self, size=None):
        size = size or (128 if self.t == 'L' else self.t)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
                f'viewBox="0 0 128 128"><defs>{"".join(self.defs)}</defs>'
                f'{"".join(self.els)}</svg>\n')


# ================================================================== APPS ===

def launcher(ic):
    S = ic.t == 16
    if S:
        for x, y in ((8, 8), (72, 8), (8, 72)):
            ic.material(ic.box(x, y, 48, 48, 12), 'body')
        cx = cy = 84; ro = 30
    else:
        for x, y in ((12, 12), (68, 12), (12, 68)):
            ic.material(ic.box(x, y, 48, 48, 12), 'body', shadow=True)
        cx = cy = 76; ro = 30
    # magnifier: dark glass disc, white ring, accent handle
    ic.material(circ(cx, cy, ro), 'recess', shadow=not S, rim=False)
    ic.stroke(circ(cx, cy, ro - ic.sw / 2))
    a = math.cos(math.pi / 4)
    hx, hy = cx + ro * a, cy + ro * a
    ic.stroke(f'M{f(hx)} {f(hy)}L{f(cx + (ro + 16) * a)} {f(cy + (ro + 16) * a)}',
              ACCENT, w=16 if S else 14)


def workspaces(ic):
    S = ic.t == 16
    if S:
        ic.material(ic.box(8, 24, 112, 80, 12), 'body')
        for x, y, w, h in ((24, 40, 40, 32), (72, 40, 32, 24), (48, 80, 48, 8)):
            ic.fill(ic.box(x, y, w, h, 4), GLYPH)
        ic.fill(ic.box(24, 40, 40, 8, 0), ACCENT)
        return
    ic.material(ic.box(8, 20, 112, 88, 16), 'body', shadow=True)
    wins = ((18, 30, 52, 36), (78, 30, 32, 28), (40, 72, 62, 28))
    bh = 9 if ic.t == 'L' else (2 * ic.p if ic.t == 24 else 8)
    for i, (x, y, w, h) in enumerate(wins):
        card = ic.box(x, y, w, h, 8)
        ic.material(card, 'raised', shadow=True)
        cid = ic.uid('c')
        ic.defs.append(f'<clipPath id="{cid}"><path d="{card}"/></clipPath>')
        ic.add(f'<path d="{ic.box(x, y, w, bh, 0)}" fill="{ACCENT if i == 0 else GLYPH}" '
               f'clip-path="url(#{cid})"/>')


def applibrary(ic):
    tone = ['body', 'raised', 'body', 'raised', 'body', 'raised', 'body', 'body', 'raised']
    k = 0
    for j, y in enumerate((8, 48, 88)):
        for i, x in enumerate((8, 48, 88)):
            ic.material(ic.box(x, y, 32, 32, 8), tone[k], shadow=True)
            k += 1
    ic.fill(circ(64, 64, 6 if ic.t == 'L' else 8), ACCENT)


def rocket_shapes():
    body = 'M0 -42C17 -28 19 -6 13 18H-13C-19 -6 -17 -28 0 -42Z'
    fins = ('M-13 -2L-27 12V28L-13 20Z', 'M13 -2L27 12V28L13 20Z')
    return body, fins


def startup(ic):
    S = ic.small
    ic.material(ic.box(12, 12, 104, 104, 24) if not S else ic.box(8, 8, 112, 112, 20),
                'body', shadow=True)
    body, fins = rocket_shapes()
    sc = 1.05 if not S else 1.15
    tf = f'translate(66 62) rotate(45) scale({sc})'
    ic.fill('M-7 22H7L0 40Z', ACCENT, tf=tf)
    for fn in fins:
        ic.fill(fn, GLYPH, tf=tf)
    ic.fill(body, GLYPH, tf=tf)
    ic.fill(circ(0, -14, 7 if not S else 8), PLANES['body'][0], tf=tf)


def settings(ic):
    S = ic.t != 'L'
    if S:
        ic.material(ic.box(8, 8, 112, 112, 20), 'body', shadow=True)
        ic.stroke(ic.sbox(24, 48, 80, 32, 16))
        ic.fill(circ(ic.C(84), ic.C(64), 10 if ic.t == 16 else 9), ACCENT)
        return
    ic.material(ic.box(12, 12, 104, 104, 24), 'body', shadow=True)
    ic.material(circ(64, 64, 42), 'raised', shadow=True)
    ic.stroke(ic.sbox(36, 52, 56, 24, 12))
    ic.fill(circ(ic.C(80) if ic.p else 80, 64, 7), ACCENT)


def screen_frame(ic, plane_screen=True, h_screen=None):
    """Landscape device: body bezel + recessed screen (concentric radii)."""
    if ic.t == 16:
        ic.material(ic.box(8, 16, 112, 96, 12), 'body')
        if plane_screen:
            ic.material(ic.box(16, 24, 96, h_screen or 80, 4), 'recess')
    else:
        ic.material(ic.box(8, 18, 112, 92, 16), 'body', shadow=True)
        if plane_screen:
            ic.material(ic.box(16, 26, 96, h_screen or 76, 8), 'recess')


def monitor(ic):
    screen_frame(ic)
    if ic.t == 'L':
        for x in (40, 64, 88):
            ic.stroke(f'M{x} 30V98', GLYPH, w=1.5, op=.10, cap='butt')
        for y in (51, 77):
            ic.stroke(f'M20 {y}H108', GLYPH, w=1.5, op=.10, cap='butt')
    if ic.t == 16:
        P = [(24, 68), (40, 68), (52, 44), (68, 92), (80, 60), (88, 68), (104, 68)]
        ic.stroke(ic.pts(P))
        return
    P = [(24, 64), (40, 64), (48, 46), (60, 86), (70, 38), (78, 72), (84, 64), (98, 64)]
    ic.stroke(ic.pts(P))
    ic.fill(circ(ic.C(102), ic.C(64), 6 if ic.t == 'L' else 7), ACCENT)


def store(ic):
    S = ic.t == 16
    if not S:
        ic.material(ic.box(64, 14, 38, 38, 8), 'raised', shadow=True, tf='rotate(7 83 33)')
        ic.material(ic.box(26, 8, 42, 42, 9), 'raised', shadow=True, tf='rotate(-6 47 29)')
        ic.fill(ic.box(43, 8, 8, 42, 0), ACCENT, tf='rotate(-6 47 29)')
        # open box: two flared flaps and the front
        ic.material('M22 58L10 46Q8 43 12 43H46L60 58Z', 'raised')
        ic.material('M106 58L118 46Q120 43 116 43H82L68 58Z', 'raised')
        ic.material('M20 56H108V104A12 12 0 0 1 96 116H32A12 12 0 0 1 20 104Z',
                    'body', shadow=True)
        ic.stroke(ic.pts([(64, 70), (64, 100)]))
        ic.stroke(ic.pts([(52, 88), (64, 100), (76, 88)]))
    else:
        ic.material(ic.box(24, 8, 40, 40, 8), 'raised')
        ic.fill(ic.box(40, 8, 8, 40, 0), ACCENT)
        ic.material(ic.box(64, 16, 40, 32, 8), 'raised')
        ic.material(ic.box(8, 48, 112, 72, 12), 'body')
        ic.stroke(ic.pts([(64, 64), (64, 100)]))
        ic.stroke(ic.pts([(48, 84), (64, 100), (80, 84)]))


# ---------------------------------------------------------------- folder --
FOLDER = {   # tab top, back top, front top, bottom, tab end, slope end, r
    16:  dict(x0=8, x1=120, ty=16, my=24, fy=40, by=112, tx=48, sx=56, r=8),
    24:  dict(x0=128/24, x1=128*23/24, ty=16, my=26.67, fy=37.33, by=112,
              tx=48, sx=58.67, r=8),
    32:  dict(x0=8, x1=120, ty=20, my=28, fy=36, by=108, tx=44, sx=56, r=8),
    'L': dict(x0=8, x1=120, ty=20, my=28, fy=36, by=108, tx=46, sx=56, r=8),
}


def folder_base(ic, accent_tab=False):
    g = FOLDER[ic.t]
    x0, x1, ty, my, fy, by, tx, sx, r = (g[k] for k in
                                         ('x0', 'x1', 'ty', 'my', 'fy', 'by', 'tx', 'sx', 'r'))
    a = f'A{f(r)} {f(r)} 0 0 1 '
    if ic.t == 'L':
        slope = f'H{f(tx-4)}C{f(tx+1)} {f(ty)} {f(tx+3)} {f(my)} {f(sx+4)} {f(my)}'
    else:
        slope = f'H{f(tx)}L{f(sx)} {f(my)}'
    back = (f'M{f(x0)} {f(ty+r)}{a}{f(x0+r)} {f(ty)}{slope}H{f(x1-r)}{a}{f(x1)} {f(my+r)}'
            f'V{f(by-r)}{a}{f(x1-r)} {f(by)}H{f(x0+r)}{a}{f(x0)} {f(by-r)}Z')
    ic.material(back, 'back', shadow=True)
    if accent_tab:
        cid = ic.uid('c')
        ic.defs.append(f'<clipPath id="{cid}"><path d="{back}"/></clipPath>')
        ic.add(f'<g clip-path="url(#{cid})"><path d="M0 0H{f(sx+8)}V{f(my)}H0Z" '
               f'fill="{ACCENT}"/></g>')
    front = rr(x0, fy, x1 - x0, by - fy, r)
    ic.material(front, 'front', shadow=False)
    return (64, (fy + by) / 2)


def files(ic):
    folder_base(ic, accent_tab=True)


def calculator(ic):
    S = ic.t != 'L'
    if S:
        ic.material(ic.box(24, 8, 80, 112, 12), 'body', shadow=True)
        for y in (24, 48, 72):
            for x in (32, 56, 80):
                ic.fill(ic.box(x, y, 16, 16, 3), GLYPH)
        ic.fill(ic.box(32, 96, 64, 16, 4), ACCENT)
        return
    ic.material(ic.box(22, 8, 84, 112, 16), 'body', shadow=True)
    keys = ((30, 18), (68, 18), (30, 56), (68, 56))
    for x, y in keys:
        ic.material(ic.box(x, y, 30, 32, 8), 'raised')
    k = 7 if ic.t == 'L' else 6
    c = [(45, 34), (83, 34), (45, 72), (83, 72)]
    (a, b), (c2, d2), (e, g), (h, i) = c
    if ic.t == 'L':
        ic.stroke(f'M{a-k} {b}H{a+k}M{a} {b-k}V{b+k}')                    # +
        ic.stroke(f'M{c2-k} {d2}H{c2+k}')                                    # −
        kk = k * .8
        ic.stroke(f'M{e-kk} {g-kk}L{e+kk} {g+kk}M{e+kk} {g-kk}L{e-kk} {g+kk}')  # ×
        ic.stroke(f'M{h-k} {i}H{h+k}')                                      # ÷
        ic.fill(circ(h, i - 9, 3.6))
        ic.fill(circ(h, i + 9, 3.6))
    else:
        ic.stroke(ic.pts([(a-k, b), (a+k, b)]) + ic.pts([(a, b-k), (a, b+k)]))
        ic.stroke(ic.pts([(c2-k, d2), (c2+k, d2)]))
        ic.stroke(ic.pts([(e-k, g-k), (e+k, g+k)], snap=False) + ic.pts([(e+k, g-k), (e-k, g+k)], snap=False))
        ic.stroke(ic.pts([(h-k, i), (h+k, i)]))
    ic.fill(ic.box(30, 96, 68, 14, 7), ACCENT)


def edit(ic):
    S = ic.t == 16
    if S:
        ic.material(ic.box(8, 8, 96, 112, 12), 'body')
        for y, x2 in ((32, 72), (56, 64), (80, 48)):
            ic.stroke(ic.pts([(28, y), (x2, y)]))
    else:
        ic.material(ic.box(12, 12, 92, 104, 14), 'body', shadow=True)
        rows = ((32, 76), (52, 82), (72, 66), (92, 50)) if ic.t == 'L' else ((32, 76), (56, 76), (80, 52))
        for y, x2 in rows:
            ic.stroke(ic.pts([(28, y), (x2, y)]))
    # pen: tip at bottom-left, pointing down-left
    tf = 'translate(112 14) rotate(37)' if not S else 'translate(114 10) rotate(37)'
    L = 96 if not S else 104
    w = 9 if not S else 10
    pen = f'M{-w} 6A{w} {w} 0 0 1 {w} 6V{L-26}L0 {L}L{-w} {L-26}Z'
    ic.add(f'<path d="{pen}" transform="{tf}" fill="none" stroke="#08080A" '
           f'stroke-width="{f(ic.sw)}" stroke-linejoin="round"/>')
    ic.fill(pen, GLYPH, tf=tf)
    ic.fill(f'M{-w} {L-26}H{w}', GLYPH, tf=tf)
    ic.fill(f'M{-w*.45} {L-12}H{w*.45}L0 {L}Z', ACCENT, tf=tf)
    ic.stroke(f'M{-w} {L-26}H{w}', '#08080A', w=4 if not S else 8, cap='butt', tf=tf)


def term(ic):
    screen_frame(ic)
    if ic.t == 16:
        ic.stroke(ic.pts([(32, 48), (48, 64), (32, 80)]))
        ic.stroke(ic.pts([(56, 80), (80, 80)]), ACCENT)
        return
    ic.stroke(ic.pts([(32, 44), (46, 56), (32, 68)]))
    ic.stroke(ic.pts([(56, 70), (76, 70)]), ACCENT)


def player(ic):
    S = ic.t == 16
    screen_frame(ic, h_screen=60 if not S else 64)
    if S:
        ic.fill('M52 40V72L80 56Z')
        ic.stroke(ic.pts([(24, 100), (104, 100)]), GLYPH, op=.35)
        ic.stroke(ic.pts([(24, 100), (72, 100)]), ACCENT)
        return
    ic.stroke(circ(64, 56, 17))
    ic.fill('M59 47.5V64.5L72 56Z')
    ic.stroke(ic.pts([(28, 96), (100, 96)]), GLYPH, op=.30)
    ic.stroke(ic.pts([(28, 96), (72, 96)]), ACCENT)
    ic.fill(circ(ic.C(72), ic.C(96), 7))


def screenshot(ic):
    S = ic.t == 16
    if S:
        ic.material(ic.box(8, 16, 112, 96, 12), 'body')
        for P in (((24, 48), (24, 32), (40, 32)), ((88, 32), (104, 32), (104, 48)),
                  ((24, 80), (24, 96), (40, 96)), ((88, 96), (104, 96), (104, 80))):
            ic.stroke(ic.pts(P))
        ic.fill(ic.box(48, 48, 32, 32, 6))
        ic.fill(circ(64, 64, 6), ACCENT)
        return
    ic.material(ic.box(8, 20, 112, 88, 16), 'body', shadow=True)
    for P in (((24, 48), (24, 36), (36, 36)), ((92, 36), (104, 36), (104, 48)),
              ((24, 80), (24, 92), (36, 92)), ((92, 92), (104, 92), (104, 80))):
        ic.stroke(ic.pts(P))
    if ic.t == 'L':
        for P in (((52, 36), (76, 36)), ((52, 92), (76, 92)), ((24, 60), (24, 68)), ((104, 60), (104, 68))):
            ic.stroke(ic.pts(P), op=.55)
    ic.fill(rr(48, 50, 16, 10, 3))
    ic.fill(rr(42, 54, 44, 30, 7))
    ic.fill(circ(64, 69, 10), PLANES['body'][1])
    ic.fill(circ(64, 69, 4.5), ACCENT)


def viewer(ic):
    S = ic.t == 16
    if S:
        ic.material(ic.box(8, 16, 112, 96, 12), 'body')
        ic.material(ic.box(16, 24, 96, 80, 4), 'recess')
        ic.stroke(ic.pts([(24, 92), (48, 60), (64, 80), (76, 68), (104, 96)]))
        ic.fill(circ(84, 44, 8), ACCENT)
        return
    ic.material(ic.box(12, 16, 104, 96, 16), 'body', shadow=True)
    scr = ic.box(20, 24, 88, 80, 8)
    ic.material(scr, 'recess')
    cid = ic.uid('c')
    ic.defs.append(f'<clipPath id="{cid}"><path d="{scr}"/></clipPath>')
    m = ic.pts([(16, 100), (46, 66), (62, 82), (78, 62), (112, 98)])
    ic.add(f'<g clip-path="url(#{cid})">')
    ic.stroke(m)
    ic.add('</g>')
    ic.fill(circ(46, 44, 8), ACCENT)
    if ic.t == 'L':
        ic.fill(sparkle(86, 40, 7))
        ic.fill(circ(98, 54, 2.5))


def sparkle(cx, cy, r):
    k = r * .28
    return (f'M{f(cx)} {f(cy-r)}Q{f(cx+k)} {f(cy-k)} {f(cx+r)} {f(cy)}'
            f'Q{f(cx+k)} {f(cy+k)} {f(cx)} {f(cy+r)}Q{f(cx-k)} {f(cy+k)} {f(cx-r)} {f(cy)}'
            f'Q{f(cx-k)} {f(cy-k)} {f(cx)} {f(cy-r)}Z')


def gear(cx, cy, ro, ri, n, phase=0):
    pts = []
    for i in range(n):
        a0 = phase + 2 * math.pi * i / n
        step = 2 * math.pi / n
        for fr, r in ((-.30, ri), (-.17, ro), (.17, ro), (.30, ri)):
            a = a0 + fr * step
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in pts) + 'Z'


def initialsetup(ic):
    S = ic.small
    if ic.t == 16:
        ic.material(gear(60, 68, 56, 42, 8), 'body')
        ic.stroke(circ(60, 68, 16))
        ic.fill(sparkle(108, 20, 16), ACCENT)
        return
    if S:
        ic.material(gear(40, 40, 30, 22, 7, .2), 'raised')
        ic.material(gear(76, 78, 46, 36, 9), 'body')
        ic.stroke(circ(76, 78, 14))
        ic.fill(sparkle(104, 22, 14), ACCENT)
        return
    ic.material(gear(38, 38, 27, 20, 7, .2), 'raised', shadow=True)
    ic.fill(circ(38, 38, 7))
    ic.material(gear(76, 78, 42, 33, 9), 'body', shadow=True)
    ic.stroke(circ(76, 78, 14))
    ic.fill(sparkle(104, 22, 11), ACCENT)
    ic.fill(sparkle(20, 96, 7))


# ================================================================ PLACES ===

def px_line(ic, P, closed=False, color=GLYPH, op=1):
    ic.stroke('M' + 'L'.join(f'{f(x*8)} {f(y*8)}' for x, y in P) + ('Z' if closed else ''),
              color, op=op, cap='square' if not closed else 'butt', join='miter')


def px_fill(ic, d_px, op=1):
    import re
    ic.fill(re.sub(r'-?\d+(?:\.\d+)?', lambda m: f(float(m.group()) * 8), d_px), op=op)


# folder front at 16 px spans rows 5..13; emblems live in cols 5..11, rows 6..12
EM16 = {
    'documents': lambda ic: px_line(ic, [(6.5, 6.5), (8.5, 6.5), (10.5, 8.5), (10.5, 12.5), (6.5, 12.5)], True),
    'download': lambda ic: (px_line(ic, [(8.5, 6.5), (8.5, 10)]),
                            px_line(ic, [(6.5, 8.5), (8.5, 10.5), (10.5, 8.5)]),
                            px_line(ic, [(6.5, 12.5), (10.5, 12.5)])),
    'music': lambda ic: (px_line(ic, [(7.5, 11), (7.5, 7.5), (10.5, 6.5), (10.5, 10)]),
                         px_fill(ic, 'M6 11H8V13H6Z'), px_fill(ic, 'M9 10H11V12H9Z')),
    'pictures': lambda ic: (px_line(ic, [(5.5, 6.5), (11.5, 6.5), (11.5, 12.5), (5.5, 12.5)], True),
                            px_fill(ic, 'M6 12L8.5 9L10 10.5L11 9.5V12Z')),
    'videos': lambda ic: (px_line(ic, [(5.5, 7.5), (9.5, 7.5), (9.5, 11.5), (5.5, 11.5)], True),
                          px_fill(ic, 'M10 9.5L12 7.5V11.5Z')),
    'templates': lambda ic: (px_fill(ic, 'M7.5 6H9.5V8H7.5Z'),
                             px_line(ic, [(8, 8.5), (6.5, 12.5)]), px_line(ic, [(9, 8.5), (10.5, 12.5)])),
    'publicshare': lambda ic: (px_fill(ic, 'M5 9H7V11H5ZM10 9H12V11H10Z', .7),
                               px_fill(ic, 'M7.5 6.5H9.5V8.5H7.5Z'),
                               px_fill(ic, 'M6 13V12A2.5 2.5 0 0 1 11 12V13Z')),
    'remote': lambda ic: (ic.stroke('M44 84A28 28 0 0 1 92 84'),
                          ic.stroke('M57 95A12 12 0 0 1 79 95'),
                          px_fill(ic, 'M8 11.5H9V12.5H8Z')),
    'recent': lambda ic: (ic.stroke(circ(68, 76, 28)), px_line(ic, [(8.5, 7.5), (8.5, 9.5), (10, 10.5)])),
    'home': lambda ic: (px_line(ic, [(5.5, 9.5), (8.5, 6.5), (11.5, 9.5)]),
                        px_line(ic, [(6.5, 9.5), (6.5, 12.5), (10.5, 12.5), (10.5, 9.5)])),
    'desktop': lambda ic: (px_line(ic, [(5.5, 6.5), (11.5, 6.5), (11.5, 10.5), (5.5, 10.5)], True),
                           px_line(ic, [(7, 12.5), (10, 12.5)])),
}


def emblem(draw):
    """Folder with an emblem drawn in a 40-unit box around its centre."""
    key = draw.__name__[2:]
    def fn(ic):
        cx, cy = folder_base(ic)
        if ic.t == 16 and key in EM16:
            EM16[key](ic)
            return
        k = {16: 48 / 40, 24: (128 / 24 * 8) / 40, 32: 1, 'L': 1}[ic.t]
        draw(ic, cx, cy, k)
    return fn


def _P(ic, cx, cy, k, P, closed=False):
    return ic.pts([(cx + x * k, cy + y * k) for x, y in P], closed)


def e_documents(ic, cx, cy, k):
    ic.stroke(_P(ic, cx, cy, k, [(-12, -18), (2, -18), (12, -8), (12, 18), (-12, 18)], True))
    if ic.t != 16:
        ic.stroke(_P(ic, cx, cy, k, [(2, -18), (2, -8), (12, -8)]))


def e_download(ic, cx, cy, k):
    ic.stroke(_P(ic, cx, cy, k, [(0, -18), (0, 8)]))
    ic.stroke(_P(ic, cx, cy, k, [(-11, -3), (0, 8), (11, -3)]))
    ic.stroke(_P(ic, cx, cy, k, [(-14, 18), (14, 18)]))


def e_music(ic, cx, cy, k):
    if ic.t == 16:
        ic.stroke(_P(ic, cx, cy, k, [(-6, 10), (-6, -14), (10, -18), (10, 6)]))
        ic.fill(circ(ic.C(cx - 6 * k) - 4, ic.C(cy + 12 * k), 6))
        ic.fill(circ(ic.C(cx + 10 * k) - 4, ic.C(cy + 8 * k), 6))
        return
    ic.stroke(_P(ic, cx, cy, k, [(-6, 12), (-6, -12), (12, -17), (12, 8)]))
    ic.fill(circ(cx - 12 * k, cy + 13 * k, 7.5 * k))
    ic.fill(circ(cx + 6 * k, cy + 9 * k, 7.5 * k))


def e_pictures(ic, cx, cy, k):
    x0, y0 = cx - 18 * k, cy - 16 * k
    ic.stroke(ic.sbox(x0, y0, 36 * k, 32 * k, 6 * k))
    if ic.t == 24:
        ic.fill(_P(ic, cx, cy, k, [(-12, 12), (2, -4), (12, 12)], True, ))
        return
    ic.fill(circ(cx - 7 * k, cy - 6 * k, 4 * k))
    ic.fill(f'M{f(cx-16*k)} {f(cy+14*k)}L{f(cx-4*k)} {f(cy+1*k)}L{f(cx+4*k)} {f(cy+9*k)}'
            f'L{f(cx+8*k)} {f(cy+5*k)}L{f(cx+16*k)} {f(cy+14*k)}Z')


def e_videos(ic, cx, cy, k):
    ic.stroke(ic.sbox(cx - 20 * k, cy - 11 * k, 26 * k, 22 * k, 5 * k))
    ic.fill(f'M{f(cx+10*k)} {f(cy)}L{f(cx+21*k)} {f(cy-9*k)}V{f(cy+9*k)}Z')
    if ic.t != 16:
        ic.stroke(f'M{f(cx+10*k)} {f(cy)}L{f(cx+21*k)} {f(cy-9*k)}V{f(cy+9*k)}Z', w=4)


def e_templates(ic, cx, cy, k):
    ic.stroke(circ(cx, cy - 13 * k, 5 * k), w=ic.sw * (.75 if ic.t == 'L' else 1))
    ic.stroke(_P(ic, cx, cy, k, [(-3, -8), (-13, 18)]))
    ic.stroke(_P(ic, cx, cy, k, [(3, -8), (13, 18)]))
    if ic.t != 16:
        ic.stroke(f'M{f(cx-20*k)} {f(cy+1*k)}Q{f(cx)} {f(cy+16*k)} {f(cx+20*k)} {f(cy+1*k)}')


def e_publicshare(ic, cx, cy, k):
    cut = PLANES['body'][1]
    def person(x, y, hr, br, op=1):
        ic.fill(circ(x, y, hr), op=op)
        ic.fill(f'M{f(x-br)} {f(y+hr+br+2*k)}A{f(br)} {f(br)} 0 0 1 {f(x+br)} {f(y+hr+br+2*k)}Z', op=op)
    if ic.t != 16:
        for s in (-1, 1):
            person(cx + s * 13 * k, cy - 8 * k, 5 * k, 9 * k, .7)
    w = ic.sw * .75
    ic.add(f'<path d="{circ(cx, cy - 7 * k, 7 * k)}" fill="none" stroke="{cut}" stroke-width="{f(w)}"/>')
    ic.add(f'<path d="M{f(cx-13*k)} {f(cy+18*k)}A{f(13*k)} {f(13*k)} 0 0 1 {f(cx+13*k)} {f(cy+18*k)}Z" '
           f'fill="none" stroke="{cut}" stroke-width="{f(w)}"/>')
    ic.fill(circ(cx, cy - 7 * k, 7 * k))
    ic.fill(f'M{f(cx-13*k)} {f(cy+18*k)}A{f(13*k)} {f(13*k)} 0 0 1 {f(cx+13*k)} {f(cy+18*k)}Z')


def e_remote(ic, cx, cy, k):
    oy = cy + 14 * k
    for r in ((28, 15) if ic.t != 16 else (26,)):
        rr_ = r * k
        a = math.radians(45)
        ic.stroke(f'M{f(cx-rr_*math.sin(a))} {f(oy-rr_*math.cos(a))}A{f(rr_)} {f(rr_)} 0 0 1 '
                  f'{f(cx+rr_*math.sin(a))} {f(oy-rr_*math.cos(a))}')
    ic.fill(circ(cx, oy, 5 * k))


def e_recent(ic, cx, cy, k):
    ic.stroke(circ(cx, cy, 17 * k))
    ic.stroke(_P(ic, cx, cy, k, [(0, -8), (0, 0), (7, 5)]))


def e_home(ic, cx, cy, k):
    ic.stroke(_P(ic, cx, cy, k, [(-18, 0), (0, -16), (18, 0)]))
    ic.stroke(_P(ic, cx, cy, k, [(-12, -4), (-12, 18), (12, 18), (12, -4)]))
    if ic.t != 16:
        ic.fill(rr(cx - 4 * k, cy + 4 * k, 8 * k, 14 * k, 2 * k))


def e_desktop(ic, cx, cy, k):
    ic.stroke(ic.sbox(cx - 18 * k, cy - 15 * k, 36 * k, 26 * k, 5 * k))
    ic.stroke(_P(ic, cx, cy, k, [(-8, 18), (8, 18)]))


def trash(ic, full=False):
    S = ic.small
    if full:
        for d, tf, op in ((rr(36, 6, 32, 34, 4), 'rotate(-14 52 23)', .6),
                          (rr(58, 4, 32, 36, 4), 'rotate(12 74 22)', 1)):
            ic.add(f'<path d="{d}" transform="{tf}" fill="#9A9EA6" stroke="#0B0B0D" '
                   f'stroke-width="{f(ic.rimw * 1.6)}"/>' if op < 1 else
                   f'<path d="{d}" transform="{tf}" fill="{GLYPH}" stroke="#0B0B0D" '
                   f'stroke-width="{f(ic.rimw * 1.6)}"/>')
    ic.material('M30 38H98L91 106A12 12 0 0 1 79 117H49A12 12 0 0 1 37 106Z',
                'body', shadow=True)
    ic.material(ic.box(22, 24, 84, 16, 8), 'raised', shadow=True)
    if S:
        ic.stroke(ic.pts([(56, 56), (56, 100)]))
        ic.stroke(ic.pts([(72, 56), (72, 100)]))
    else:
        ic.stroke('M52 54L53.5 100')
        ic.stroke('M76 54L74.5 100')


def bookmarks(ic):
    d = 'M20 32H82A10 10 0 0 1 89 35L114 60A6 6 0 0 1 114 68L89 93A10 10 0 0 1 82 96H20A10 10 0 0 1 10 86V42A10 10 0 0 1 20 32Z'
    ic.material(d, 'body', shadow=True)
    ic.stroke(circ(ic.C(84), ic.C(64), 6 if not ic.small else 8))


def folder_plain(ic):
    folder_base(ic)


def folder_open(ic):
    g = FOLDER[ic.t]
    folder_base_back_only(ic, g)


def folder_base_back_only(ic, g):
    x0, x1, ty, my, fy, by, tx, sx, r = (g[k] for k in
                                         ('x0', 'x1', 'ty', 'my', 'fy', 'by', 'tx', 'sx', 'r'))
    a = f'A{f(r)} {f(r)} 0 0 1 '
    back = (f'M{f(x0)} {f(ty+r)}{a}{f(x0+r)} {f(ty)}H{f(tx)}L{f(sx)} {f(my)}H{f(x1-r)}{a}{f(x1)} {f(my+r)}'
            f'V{f(by-r)}{a}{f(x1-r)} {f(by)}H{f(x0+r)}{a}{f(x0)} {f(by-r)}Z')
    ic.material(back, 'back', shadow=True)
    # front plate tilted open
    sk = 10 if ic.t != 16 else 8
    fy2 = fy + (6 if ic.t != 16 else 8)
    front = (f'M{f(x0+sk+r)} {f(fy2)}H{f(x1-r)}Q{f(x1+2)} {f(fy2)} {f(x1)} {f(fy2+r)}'
             f'L{f(x1-sk+2)} {f(by-r)}Q{f(x1-sk)} {f(by)} {f(x1-sk-r)} {f(by)}'
             f'H{f(x0+r)}Q{f(x0)} {f(by)} {f(x0)} {f(by-r)}L{f(x0+sk-2)} {f(fy2+r)}'
             f'Q{f(x0+sk)} {f(fy2)} {f(x0+sk+r)} {f(fy2)}Z')
    ic.material(front, 'body')


# ======================================================== icon registry ===
APPS = {
    'com.system76.CosmicLauncher': launcher,
    'com.system76.CosmicPanelLauncherButton': launcher,
    'com.system76.CosmicWorkspaces': workspaces,
    'com.system76.CosmicPanelWorkspacesButton': workspaces,
    'com.system76.CosmicAppLibrary': applibrary,
    'com.system76.CosmicPanelAppButton': applibrary,
    'best.ellie.StartupConfiguration': startup,
    'com.system76.CosmicSettings': settings,
    'com.system76.CosmicMonitor': monitor,
    'com.system76.CosmicStore': store,
    'com.system76.CosmicFiles': files,
    'dev.edfloreshz.Calculator': calculator,
    'com.system76.CosmicEdit': edit,
    'com.system76.CosmicTerm': term,
    'com.system76.CosmicPlayer': player,
    'com.system76.CosmicScreenshot': screenshot,
    'com.system76.CosmicViewer': viewer,
    'com.system76.CosmicInitialSetup': initialsetup,
}
PLACES = {
    'folder': folder_plain,
    'folder-documents': emblem(e_documents),
    'folder-download': emblem(e_download),
    'folder-music': emblem(e_music),
    'folder-pictures': emblem(e_pictures),
    'folder-videos': emblem(e_videos),
    'folder-templates': emblem(e_templates),
    'folder-publicshare': emblem(e_publicshare),
    'folder-remote': emblem(e_remote),
    'folder-recent': emblem(e_recent),
    'user-home': emblem(e_home),
    'user-desktop': emblem(e_desktop),
    'user-trash': trash,
    'user-trash-full': lambda ic: trash(ic, full=True),
    'user-bookmarks': bookmarks,
    'folder-open': folder_open,
    'folder-drag-accept': folder_open,
}

TIERS = {16: 16, 24: 24, 32: 32, 48: 'L', 64: 'L', 128: 'L', 256: 'L'}


def render(fn, tier, size=None):
    ic = Icon(tier)
    fn(ic)
    return ic.svg(size)


def build(theme):
    for ctx, table in (('apps', APPS), ('places', PLACES)):
        for size, tier in TIERS.items():
            d = os.path.join(theme, f'{size}x{size}', ctx)
            os.makedirs(d, exist_ok=True)
            for name, fn in table.items():
                with open(os.path.join(d, name + '.svg'), 'w') as fh:
                    fh.write(render(fn, tier, size))
        d = os.path.join(theme, 'scalable', ctx)
        os.makedirs(d, exist_ok=True)
        for name, fn in table.items():
            with open(os.path.join(d, name + '.svg'), 'w') as fh:
                fh.write(render(fn, 'L', 128))


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(here))
