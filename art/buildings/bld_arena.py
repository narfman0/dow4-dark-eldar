from kit import *
from common_dark_eldar import *

K = Kit("dark-eldar", "bld_arena")
materials(K)
bold(K, plum=(68, 62, 97))
K.mat("tile", (112, 70, 114), low=(82, 50, 84), high=(176, 130, 180), rough=.45, scale=1.4, glow=.06)
V3 = Vector

# ---- half of the hull (x > 0): rib curves from the tower over the three claws to the gate, v 0 foot .. 1 rim of the pit --
RB = [[(1.05, -3.10, .72), (1.05, -3.05, 1.25), (1.07, -2.95, 1.75), (1.10, -2.82, 2.20), (1.12, -2.62, 2.50)],
      [(3.45, -3.25, .72), (3.32, -3.05, 1.55), (2.98, -2.52, 2.42), (2.62, -1.90, 3.12), (2.10, -1.15, 3.45)],
      [(5.20, 0, .72), (4.92, 0, 1.55), (4.10, 0, 2.50), (2.90, 0, 3.38), (1.58, 0, 3.98)],
      [(3.45, 3.25, .72), (3.32, 3.05, 1.55), (2.98, 2.52, 2.42), (2.62, 1.90, 3.12), (2.10, 1.20, 3.50)],
      [(0, 3.20, .72), (0, 3.15, 1.50), (0, 3.02, 2.30), (0, 2.75, 3.00), (0, 2.30, 3.55)]]
BULGE = (.08, .20, .20, .12)


def S(u, v):
    i = min(max(int(u), 0), 3)
    t = u - i
    p = spline(RB[i], v).lerp(spline(RB[i + 1], v), t)
    d = V3((p.x, p.y, 0)).normalized()
    return p + (d * .75 + V3((0, 0, .65))) * BULGE[i] * sin(pi * min(max(t, 0), 1)) * (.35 + .65 * sin(pi * min(max(v, 0), 1)))


def inner(u, v):
    p, n = _sk(u, v)
    p = p - n * .24
    return V3((max(p.x, .0), p.y, p.z)) if u > 3 else p                 # the two halves meet at x = 0


def _sk(u, v):
    e = 1e-3
    n = (S(u + e, v) - S(u - e, v)).cross(S(u, v + e) - S(u, v - e)).normalized()
    return S(u, v), n


def skirt(u, v):
    """Plinth wall under the hull: v 0 on the ground .. 1 at the foot of the hull."""
    p = S(u, 0)
    d = V3((p.x, p.y, 0)).normalized()
    return V3((p.x, p.y, 0)) + d * (.30 - .16 * v) + V3((0, 0, .80 * v))


def claw(K, L):
    """Six of these: plum shell on a pale blade that runs out to the tip at x = L; root at x < 0."""
    P, Q = [], []
    X = lambda t: -.28 + (L * .80 + .28) * t
    for i in range(9):
        t = i / 8
        x = -.30 + (L + .30) * t
        w = 1.12 * (1 - t) ** 1.25 + .012
        P.append([(x, y * w, z) for y, z in ((-1, 0), (-1.0, .10 * (1 - t) + .012), (-.62, .42 * (1 - t) ** 1.1 + .03), (.62, .42 * (1 - t) ** 1.1 + .03), (1.0, .10 * (1 - t) + .012), (1, 0))])
    K.loft(P, "pale")
    for i in range(8):
        t = i / 7
        x = X(t)
        w, h = .78 * (1 - t) ** 1.12 + .02, 1.86 * (1 - t) ** 1.25 + .10
        Q.append([(x + (1 - t) * .42 * z, y * w, z * h) for y, z in     # the root leans out, clear of the pit wall
                   ((-1.02, .12), (-.86, .42), (-.34, .86), (0, 1.0), (.34, .86), (.86, .42), (1.02, .12))])
    K.loft(Q, "plum")
    ridge = lambda t: 1.86 * (1 - t) ** 1.25 + .10
    K.loft([[(X(t) + .42 * (1 - t), -.07, ridge(t) - .05), (X(t) + .42 * (1 - t), 0, ridge(t) + .10), (X(t) + .42 * (1 - t), .07, ridge(t) - .05)] for t in (0, .2, .4, .6, .8, 1)], "edge")
    for s in (-1, 1):                                           # bright lip between shell and blade
        K.tube([(X(t), s * ((.78 * (1 - t) ** 1.12 + .02) * 1.0), .30 * (1 - t) ** 1.2 + .06) for t in (.05, .3, .55, .8, 1)], [.075, .07, .055, .04, .02], "iron", 5, 6)
    for t, h in ((.24, 1.30), (.42, 1.10), (.60, .88), (.80, .64)):
        with K.at(T(X(t) + .42 * (1 - t), 0, ridge(t) - .04)):
            thorn(K, h, .34 * h + .08, .18, lean=1.0)


for mx in (1, -1):
    with K.at(scale(mx, 1, 1)):
        # ---- shell with thickness
        NV = 7
        L = []
        for i in range(25):
            u = 4 * i / 24
            L.append([S(u, j / NV) for j in range(NV + 1)] + [inner(u, 1 - j / NV) for j in range(NV + 1)])
        K.loft(L, "night")
        # ---- plinth with vents
        K.loft([[skirt(u / 6, 0), skirt(u / 6, .16), skirt(u / 6, .20) - V3((0, 0, 0)), skirt(u / 6, 1), S(u / 6, 0) * .93 + V3((0, 0, .03)), V3((S(u / 6, 0).x * .9, S(u / 6, 0).y * .9, 0))] for u in range(25)], "pale")
        for i, cells in enumerate((((.12, .46), (.50, .78)), ((.20, .46), (.54, .80)), ((.20, .46), (.54, .80)), ((.22, .44), (.48, .66)))):
            for a, b in cells:
                q = [(i + a, .30), (i + b, .30), (i + b - .015, .84), (i + a + .015, .84)]
                pane(K, skirt, q, .03, "black", step=1)
                rim_on(K, skirt, q, .11, .13, "pale", step=1)
                for k in range(2):
                    patch(K, skirt, (i + a + .04, i + b - .04, .40 + k * .20, .53 + k * .20), .055, "rust", 1, 1, .02, lift=.03)
        # ---- outside fields
        for i in (1, 2):
            pane(K, S, [(i + .5, .43), (i + .90, .66), (i + .90, .94), (i + .10, .94), (i + .10, .66)], .12, "plum", step=3, rim=.90)
            pane(K, S, [(i + .10, .05), (i + .45, .05), (i + .45, .31), (i + .10, .52)], .12, "plum", step=2, rim=.88)
            pane(K, S, [(i + .55, .05), (i + .90, .05), (i + .90, .52), (i + .55, .31)], .12, "plum", step=2, rim=.88)
            for p in ([(i + .5, .37), (i + .28, .46), (i + .03, .61)], [(i + .5, .37), (i + .72, .46), (i + .97, .61)], [(i + .5, .38), (i + .5, .02)]):
                rib_on(K, S, p, .18, .16, "steel", "edge", steps=5)
            g = [(i + .5, .28), (i + .565, .37), (i + .5, .47), (i + .435, .37)]
            rim_on(K, S, g, .09, .20, "steel", step=1)
            pane(K, S, g, .19, "core", step=1, rim=.5)
        for i, q in ((0, [(.20, .12), (.80, .10), (.80, .74), (.22, .84)]), (3, [(3.16, .10), (3.62, .36), (3.80, .88), (3.16, .88)])):
            rim_on(K, S, q, .16, .14, "steel", step=3)
            patch(K, S, q, .10, "plum", 5, 6, .07)
        # ---- the big ribs, their horns, the rim of the pit
        for u in (1, 2, 3):
            rib_on(K, S, [(u, 0), (u, .25), (u, .5), (u, .75), (u, 1)], .46, .27, "steel", "edge", steps=11, taper=(1.05, .72))
            p, n = _sk(u, .99)
            d = V3((p.x, p.y, 0)).normalized()
            K.spike(p + d * .16 + V3((0, 0, .03)), p - d * .72 + V3((0, 0, .22)), .17, "steel", V3((0, 0, .15)), 7, 6)
            p, n = _sk(u, .53)
            d = V3((p.x, p.y, 0))
            with K.at(T(*(p + n * .14)), rz(degrees(atan2(d.y, d.x)))):
                thorn(K, 1.20, .50, .24, lean=.8)
        rib_on(K, S, [(0, .985), (1, .985), (2, .985), (3, .985), (4, .985)], .30, .15, "steel", "edge", steps=26)
        # ---- inside of the bowl: lit glass in a black lattice
        for i in (1, 2, 3):
            for a, b in ((.10, .48), (.54, .92)):
                for c, d in ((.10, .33), (.39, .63), (.69, .93)):
                    patch(K, inner, (i + a, i + b, c, d), .035, "violet", 2, 2, .03, flip=-1)
                    patch(K, inner, (i + a + .07, i + b - .07, c + .045, d - .045), .03, "core", 1, 1, .05, flip=-1, lift=.03)
        # ---- claws
        with K.at(T(5.0, 0, 0)):
            claw(K, 7.74 - 5.0)
        for s in (-1, 1):
            with K.at(T(3.30, s * 3.02, 0), rz(s * 52.9)):
                claw(K, 2.50)
        # ---- plaque hanging from the middle rib
        with K.at(T(1.66, 0, 0), rz(90)):
            slab(K, [(-.24, 3.62), (.24, 3.62), (.30, 3.0), (.12, 2.55), (0, 2.25), (-.12, 2.55), (-.30, 3.0)], .10, "iron", .03)
            with K.at(T(0, 0, 3.08), rz(180), rx(90), T(0, 0, .05)):
                sign(K, .36, .04, "pale")

# ---- the pit: tiled floor in a bright ring -------------------------------------------------------------------------------
K.revolve([(3.4, .55), (3.4, 1.0), (.02, 1.0)], "black", 24, sx=1.18, sy=.80)
for i in range(9):
    for j in range(7):
        x, y = (i - 4) * .66, (j - 3) * .66
        if (x / 3.1) ** 2 + (y / 2.45) ** 2 < 1:
            K.box((x, y, 1.02), (.62, .62, .10), "tile", 0, taper=.90)
K.revolve([(2.36, 1.0), (2.36, 1.22), (2.28, 1.30), (2.10, 1.30), (2.02, 1.20), (2.02, 1.0), (2.36, 1.0)], "steel", 36, sy=.86, caps=False)
for k in range(12):
    a = radians(15 + 30 * k)
    with K.at(T(2.19 * cos(a), 2.19 * .86 * sin(a), 1.28), rz(degrees(a))):
        K.spike((0, 0, -.05), (-.10, 0, .34), .075, "edge", n=5, steps=3)

# ---- the tower of plates --------------------------------------------------------------------------------------------------
yf = lambda z: -4.12 + z * .245
hw = lambda z: 1.00 - z * .075
K.loft([[(-hw(z), yf(z), z), (hw(z), yf(z), z), (hw(z), -2.15, z), (-hw(z), -2.15, z)] for z in (0, 5.42)], "black")
NP = 7
for i in range(NP):
    z0, z1 = 5.42 * i / NP, 5.42 * (i + 1) / NP
    big = i == NP - 1
    with K.at(wall((0, yf(z0) - .40, z0 - (-.14 if i == 0 else .14)), (0, yf(z1) - .02, z1 + (.04 if big else .02)), (0, -1, 0))):
        H = .5 * sqrt((z1 - z0 + (.18 if big else .16 if i else -.12)) ** 2 + (yf(z1) - yf(z0) + .38) ** 2)
        a, b = hw(z0) + .26, hw(z1) + .06
        o = lambda e: [(-a + .26, -H - e), (a - .26, -H - e), (a + e, -H + .26), (b + e, H), (-b - e, H), (-a - e, -H + .26)]
        K.prism(o(.03), -.30, .0, "iron", .05)
        K.prism([(x * .95, y * .91 + .04) for x, y in o(-.03)], -.10, .11, "pale", .05)
        if big:
            with K.at(T(0, .02, .10)):
                sign(K, .66, .06, "lav")
        else:
            K.rivets([(s * (a - .20), -H + .34, .10) for s in (-1, 1)], .055, "steel")
for s in (-1, 1):
    with K.at(scale(s, 1, 1)):
        K.tube([(hw(0) + .02, -2.18, 0), (hw(5.4) + .02, -2.18, 5.42)], .10, "steel", 6)
        for k in range(4):                                      # dark flank with red runes
            z = .7 + k * 1.15
            with K.at(wall((hw(z), (yf(z) - 2.15) / 2, z), (hw(z + .85), (yf(z + .85) - 2.15) / 2, z + .85), (1, 0, 0))):
                w = (-2.15 - yf(z + .4)) * .5 - .12
                K.prism(rect(2 * w, .84), -.02, .07, "iron", .03)
                with K.at(T(0, 0, .07)):
                    sign(K, min(w * 1.1, .52), .035, "rust")
        for z, l in ((4.62, 1.18), (5.06, 1.10)):
            K.spike((.45, -2.62, z), (.62 + l, -2.72, z + .05), .115, "edge", (0, 0, -.05), 6, 5)
            K.ring((.72, -2.65, z), .115, .04, "iron", (1, 0, 0), 8, 5)
    with K.at(wall((0, -2.14, 1.4), (0, -2.14, 5.0), (0, 1, 0))):
        if s > 0:
            K.prism(rect(.86, 3.5), -.02, .06, "iron", .03)
            for y in (-1.15, 0, 1.15):
                with K.at(T(0, y, .06)):
                    sign(K, .56, .035, "rust")
K.box((0, -2.52, 5.47), (1.44, 1.0, .16), "steel", .05)
K.box((0, -2.50, 5.58), (1.04, .66, .16), "iron", .05)
for s in (-1, 1):
    for y in (-2.95, -2.1):
        K.spike((s * .60, y, 5.48), (s * .84, y * 1.02, 5.86), .09, "edge", n=5, steps=3)
with K.at(T(0, -2.50, 5.42)):
    trident(K, 1.2)

# ---- the gate behind --------------------------------------------------------------------------------------------------------
def hood(t, s, d=0.0):
    q = abs(s)
    ya, za = 3.08 + 1.17 * t, 2.25 - .40 * t - d * 1.6
    yb = 3.30 + .42 * t
    g = (1 - q) ** 1.2
    return V3((math.copysign((1.22 + .06 * t - d * .8) * q ** .94, s), yb + (ya - yb) * g, max(za * (1 - q) ** 1.05, 0)))


N = 7
SS = [-1 + i / N for i in range(2 * N + 1)]
K.loft([[hood(i / 4, s) for s in SS] + [hood(i / 4 * .97, s, .14) for s in SS[::-1]] for i in range(5)], "iron")
for sg in (-1, 1):
    f = lambda u, v, sg=sg: hood(u, sg * (1 - v))
    patch(K, f, ((.10, .20), (.88, .20), (.90, .88), (.10, .82)), .08, "pale", 4, 5, .07, flip=sg)
    K.tube([hood(1, sg * (1 - v), -.02) for v in (0, .25, .5, .75, 1)], [.12, .10, .10, .10, .13], "steel", 6, 8)
K.tube([hood(t, 0, -.03) for t in (0, .5, 1)], [.12, .10, .13], "edge", 6, 5)
with K.at(T(0, 4.12, 1.86), rz(90)):
    thorn(K, .92, .40, .18, lean=.6)
with K.at(T(0, 2.62, 3.55), rz(90)):
    thorn(K, .75, .55, .24, "iron", lean=.4)
for i in range(9):
    x = (i - 4) * .24
    h = max(1.86 * (1 - min(abs(x) / 1.10, .97)), .10)
    K.cyl((x, 3.45, 0), (x, 3.45 + .30 * h / 1.9, h), .135, "rust", n=6, bevel=.01)
K.finish(tris=(2000, 45000))
