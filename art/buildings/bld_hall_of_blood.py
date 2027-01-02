from kit import *
from common_dark_eldar import *

K = Kit("dark-eldar", "bld_hall_of_blood")
materials(K, plum=(58, 52, 76))
K.mat("blade", (162, 157, 168), low=(116, 112, 123), rough=.38, metal=.3, bump=.3, scale=1.2, wear=0, grain=(1.6, 1.6, .3))
K.mat("edge", (200, 199, 207), low=(172, 171, 180), rough=.3, metal=.3, bump=.12, scale=1, wear=0)
K.mat("steel", (140, 136, 146), low=(104, 101, 109), high=(214, 214, 222), rough=.4, metal=.3, bump=.25, scale=1, wear=.9)
K.mat("iron", (76, 73, 78), low=(52, 50, 54), high=(158, 155, 162), rough=.5, metal=.25, scale=1, wear=.9)
K.mat("rust", (112, 55, 50), low=(78, 39, 37), high=(168, 108, 98), rough=.6, scale=2)
K.mat("rose", (146, 58, 90), low=(108, 42, 68), high=(190, 110, 140), rough=.4, metal=.1, scale=1.4)
K.mat("lav", (122, 114, 142), low=(98, 92, 114), rough=.45, metal=.15, scale=.8)
K.mat("wine", (96, 34, 58), low=(64, 24, 40), high=(170, 96, 122), rough=.45, metal=.1, scale=1.4)

# ---- the hull: a ridge along x, eaves, walls that lean out; everything is built for one quarter and mirrored -----------
X = [0, 1.4, 2.6, 4.0, 5.3, 6.4]
TAB = dict(zr=[3.05, 2.98, 2.80, 2.38, 1.80, 1.20], ye=[2.85, 2.72, 2.42, 1.82, 1.12, .42], ze=[2.42, 2.34, 2.10, 1.62, 1.14, .75], yb=[3.75, 3.62, 3.32, 2.55, 1.62, .72])


def tab(k, x):
    x, T_ = min(abs(x), 6.4), TAB[k]
    for i in range(5):
        if x <= X[i + 1]:
            t = (x - X[i]) / (X[i + 1] - X[i])
            return spline([(v, 0) for v in T_], (i + t) / 5)[0]
    return T_[-1]


def roof(x, t):
    zr, ye, ze = tab("zr", x), tab("ye", x), tab("ze", x)
    return Vector((x, ye * t, zr + (ze - zr) * t + .10 * sin(pi * min(max(t, 0), 1))))


def side(x, t):
    ye, ze, yb = tab("ye", x), tab("ze", x), tab("yb", x)
    return Vector((x, ye + (yb - ye) * t + .10 * sin(pi * min(max(t, 0), 1)), ze * (1 - t)))


xs = [-6.4 + 12.8 * i / 32 for i in range(33)]
half = lambda x: [roof(x, t / 4) for t in range(5)] + [side(x, t / 4) for t in range(1, 5)]
K.loft([[Vector((p.x, -p.y, p.z)) for p in half(x)[::-1]] + half(x)[1:] for x in xs], "plum")

RIBS = [2.6, 4.0, 5.3]
RP = [(.08, -.085), (-.13, -.085), (-.20, -.045), (-.20, .045), (-.13, .085), (.08, .085)]


def rib(x, t1=1.0, prof=RP):
    P = [roof(x, t) for t in (0, .33, .66, 1)] + [side(x, t) for t in (.25, .5, .75, 1.0) if t <= t1]
    K.sweep([(p.x, p.y, p.z) for p in P], prof, "iron", up=(1, 0, 0))


def yz(x, y=0.0, z=0.0):
    """Local x = away from the ridge (+y), local z = up."""
    return T(x, y, z) @ rz(90)


for mx in (1, -1):
    for my in (1, -1):
        with K.at(scale(mx, my, 1)):
            # ---- roof and wall fields between the ribs
            for i, (a, b) in enumerate([(.20, 2.48), (2.72, 3.88), (4.12, 5.18), (5.42, 6.2)]):
                w = b - a
                if i == 0:
                    pane(K, roof, [(1.22, .13), (b - .05, .10), (b - .05, .94), (a + .12, .94), (a + .12, .42), (.72, .37)], .035, "plum", step=2, rim=.95)
                    for q, m in (((1.28, 2.20, .15, .25), "wine"), ((.40, .74, .40, .90), "wine")):
                        patch(K, roof, q, .035, m, 4, 4, .025, lift=.03)
                        rim_on(K, roof, [(q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])], .05, .085, "iron")
                    for k in range(4):
                        patch(K, roof, (1.36 + k * .21, 1.48 + k * .21, .17, .23), .035, "rose", 1, 1, .015, lift=.05)
                        patch(K, roof, (.45, .69, .44 + k * .115, .52 + k * .115), .035, "rose", 1, 1, .015, lift=.05)
                    patch(K, roof, (1.02, 2.28, .36, .60), .04, "plum", 4, 3, .03, lift=.03)
                    patch(K, roof, (1.02, 1.70, .65, .88), .04, "plum", 3, 3, .03, lift=.03)
                    glyph = (1.86, .67)
                elif i < 3:
                    patch(K, roof, (a + .04, b - .04, .08, .94), .035, "plum", 4, 6, .04)
                    patch(K, roof, (a + .16, b - .16, .16, .46), .04, "plum", 3, 3, .03, lift=.03)
                    glyph = (a + .30, .58)
                if i < 3:
                    for k in range(3):                          # house runes: three hooked strokes
                        x0 = glyph[0] + k * .15
                        pane(K, roof, [(x0, glyph[1]), (x0 + .05, glyph[1]), (x0 + .09, glyph[1] + .10), (x0 + .05, glyph[1] + .20), (x0 + .02, glyph[1] + .20), (x0 + .04, glyph[1] + .10)], .055, "lav", step=1)
                    # wall: swooping window, arched field, pale skirt with a vent
                    a1 = a + (1.02 if i == 0 else 0)
                    w = b - a1
                    f = lambda s: a1 + w * s
                    win = [(f(.05), .07), (f(.30), .115), (f(.66), .115), (f(.95), .10), (f(.93), .27), (f(.66), .20), (f(.30), .215), (f(.09), .31)]   # tall towards the gate
                    patch(K, side, (a1 + .03, b - .03, .03, .64), .035, "plum", 5, 5, .035)
                    rim_on(K, side, win, .04, .085, "iron", step=1)
                    pane(K, side, win, .045, "violet", step=1, rim=.97)
                    pane(K, side, [(p[0] * .8 + f(.5) * .2, .165 + (p[1] - .165) * .52) for p in win], .06, "core", step=1, rim=.95)
                    arc = [(f(.5) + w * .40 * cos(pi * k / 8), .62 - .26 * sin(pi * k / 8)) for k in range(9)]
                    pane(K, side, arc, .065, "plum", step=1, rim=.9)
                    patch(K, side, (a1 - (.0 if i else .10), b + .02, .665, 1.0), .12, "pale", 5, 3, .05)
                    v = [(f(.28), .76), (f(.72), .76), (f(.72), .92), (f(.28), .92)]
                    rim_on(K, side, v, .06, .20, "pale", step=1)
                    pane(K, side, v, .125, "black", step=1)
                    for k in range(3):
                        patch(K, side, (f(.30), f(.70), .775 + k * .048, .81 + k * .048), .03, "rust", 2, 1, .01, lift=.125)
                else:
                    patch(K, side, (a - .02, 6.3, .55, 1.0), .10, "pale", 3, 3, .04)
            K.tube([side(x, 0) + Vector((0, .01, .01)) for x in (.2, 1.4, 2.6, 4.0, 5.3, 6.1)], .05, "iron", 5, 10)
            # ---- ribs, horns on ridge and eave, claws at the foot
            for i, x in enumerate(RIBS):
                rib(x)
                k = (1, .94, .86)[i]
                e = roof(x, 1)
                with K.at(yz(x, e.y, e.z), scale(k)):
                    blade(K, [(.10, 1.62), (.24, 1.05), (.27, .55), (.34, .16), (.50, -.10)], [(.09, 1.60), (.04, 1.05), (.0, .60), (-.10, .24), (-.14, -.02)], .17, n=8, eo=.32, taper=.6)
                    blade(K, [(.52, .30), (.46, .06), (.24, -.12)], [(.50, .29), (.24, .12), (.10, .02)], .20, "steel", "edge", n=5)
                g = side(x, .5)
                if i != 1:
                    ty, tz = ((4.52, .26), None, (2.72, .16))[i]
                    r_ = lambda P: [(px, pz) for px, pz in P]
                    y0 = g.y
                    with K.at(T(x, 0, 0), rz(-(0, 0, 9)[i]), rz(90)):
                        L_ = ty - y0
                        blade(K, [(y0 - .10, g.z + .42), (y0 + L_ * .30, g.z * .80), (y0 + L_ * .62, g.z * .52), (ty, tz)], [(y0 - .05, .02), (y0 + L_ * .42, .02), (y0 + L_ * .70, .10), (ty - .01, tz - .02)], .34, "pale", "pale", n=10, eo=.18, taper=.8)
                        kk = (1, 0, .6)[i]                       # its root is buried in the wall
                        blade(K, [(y0 - .16 - .28 * kk, g.z + .62 * kk), (y0 + .08, g.z + .26 * kk), (y0 + L_ * .34, g.z * .62), (y0 + L_ * .42, .26)], [(y0 - .30, g.z), (y0 + .0, g.z * .62), (y0 + L_ * .18, .24), (y0 + L_ * .36, .10)], .36, "iron", "steel", n=6, taper=.4)
                else:                                           # shell with a talon that digs into the ground
                    with K.at(yz(x)):
                        K.loft([[(px, w_ * c_, pz + h_ * s_) for c_, s_ in ((-1, -.8), (-.75, .45), (0, 1), (.75, .45), (1, -.8))] for px, pz, w_, h_ in ((2.35, .55, .46, .55), (2.80, .56, .42, .50), (3.20, .52, .33, .40), (3.52, .50, .20, .24))], "pale")
                        blade(K, [(3.20, .86), (3.72, .92), (4.16, .54), (4.22, -.02), (4.10, -.56)], [(3.24, .40), (3.62, .52), (3.86, .28), (3.98, -.10), (4.09, -.55)], .22, n=9, eo=.32, taper=.6)
                        bolts(K, [(3.66, .72)], .05, .11, plain=True)
                        K.box((3.0, 0, .30), (.24, .80, .10), "black", .02)

# ---- the skulls at both ends: long cranium against the ridge, sharp mask sloping down to the ground ----------------------
FACE = [(6.60, .96, .56), (6.82, .78, .66), (6.96, .61, .56), (7.09, .45, .39), (7.22, .31, .34), (7.31, .21, .37), (7.38, .13, .50), (7.46, .04, .34), (7.54, -.05, .06)]


def mask(y, s, d=0.0):
    """Point on the mask: s runs 0 (forehead) .. 8 (chin), y across, d out of it."""
    i = min(int(max(s, 0)), 7)
    a, b = Vector(FACE[i]), Vector(FACE[i + 1])
    p = a.lerp(b, s - i)
    return Vector((p.x - .72 * abs(y) ** 1.7 + d * .72, y, p.y + d * .69)), p.z


def skull_prow(K):
    parts = [("ball", (5.62, 0, .90), (.80, .66, .88)), ("ball", (6.10, 0, .88), (.66, .66, .70)), ("ball", (6.70, 0, .34), (.36, .26, .30))]
    for m in (-1, 1):
        parts += [("limb", [(5.85, m * .60, .82), (6.30, m * .56, .84), (6.58, m * .36, .90), (6.68, 0, .93)], [.09, .115, .12, .10]),
                  ("limb", [(5.90, m * .58, .52), (6.36, m * .56, .44), (6.70, m * .40, .40)], [.14, .17, .11])]
    K.organic(parts, "pale", voxel=.04, tris=1400, smooth=6)
    U = [-1, -.75, -.45, -.15, .15, .45, .75, 1]
    L = []
    for i in range(len(FACE)):
        w = FACE[i][2]
        L.append([mask(u * w, i)[0] for u in U] + [mask(u * w * .94, i, -.11 * min(w / .3, 1))[0] for u in U[::-1]])
    K.loft(L, "pale")
    P = lambda y, s, d=0.0: mask(y, s, d)[0]
    for m in (-1, 1):                                           # slit eyes, brow and cheek ridges
        eye = [(.08, 1.70), (.24, 1.95), (.42, 1.72), (.52, 1.05), (.36, .95), (.20, 1.12)]
        n = len(eye)
        K.emit([P(m * y, q, .015) for y, q in eye] + [P(m * y, q, -.06) for y, q in eye],
               [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], "black")
        K.tube([P(m * .02, 1.45, .02), P(m * .20, .95, .05), P(m * .38, .75, .05), P(m * .60, .80, .0)], [.03, .065, .06, .02], "pale", 6, 7)
        K.tube([P(m * .09, 1.95, .0), P(m * .26, 2.15, .02), P(m * .47, 1.90, .0)], [.012, .035, .012], "pale", 6, 5)
    for y, a, b in ((-.22, 3.0, 5.6), (-.11, 2.8, 6.4), (0, 2.7, 6.8), (.11, 2.8, 6.4), (.22, 3.0, 5.6)):
        K.tube([P(y, a, .0), P(y * 1.02, (a + b) / 2, .004), P(y * 1.05, b, .0)], [.012, .026, .010], "black", 5, 5)


# ---- main ridge, its horns ---------------------------------------------------------------------------------------------
for mx in (1, -1):
    with K.at(scale(mx, 1, 1)):
        P = [roof(x, 0) for x in (.9, 1.4, 2.0, 2.6, 3.3, 4.0, 4.7, 5.3, 5.7)]
        K.sweep([(p.x, 0, p.z) for p in P], [(-.16, -.08), (-.16, .10), (-.09, .20), (.09, .20), (.16, .10), (.16, -.08)], "iron")
        for x, k in ((2.6, 1.0), (4.0, .95), (5.3, .90)):
            z = roof(x, 0).z + .14
            with K.at(T(x, 0, z), scale(-k, 1, k)):             # local +x = towards the middle
                blade(K, [(.66, 2.16), (.24, 1.60), (-.08, 1.02), (-.24, .48), (-.20, .10), (-.36, -.12)], [(.65, 2.14), (.44, 1.52), (.27, 1.0), (.22, .60), (.32, .20), (.62, -.10)], .24, n=16, eo=.34, taper=.6)
                blade(K, [(.64, .42), (.58, .10), (.30, -.10)], [(.62, .41), (.34, .22), (.14, .08)], .27, "steel", "edge", n=5)
                bolts(K, [(.04, .52)], .07, .12, plain=True)
        skull_prow(K)

# ---- neck, collar of lights, the four struts with their wings ----------------------------------------------------------
K.revolve([(1.10, 2.84), (1.14, 3.06), (1.06, 3.16), (.98, 3.12), (.96, 3.02, "black"), (.62, 3.00, "black")], "iron", 32)
for M in radial(16, 11.25):
    with K.at(M):
        K.box((.79, 0, 3.02), (.22, .17, .05), "violet", 0)
        K.box((.79, 0, 3.035), (.13, .10, .05), "core", 0)
        K.box((.79, .152, 3.03), (.30, .05, .09), "iron", 0)
K.revolve([(.62, 2.98), (.60, 3.10), (.54, 3.60), (.47, 4.30), (.50, 4.34, "iron"), (.54, 4.40, "iron"), (.54, 4.50, "iron"), (.46, 4.56, "iron"), (.20, 4.60, "iron")], "black", 24)
for M in radial(16, 11.25):
    with K.at(M):
        K.tube([(.585, 0, 3.14), (.54, 0, 3.62), (.475, 0, 4.28)], [.05, .044, .036], "core", 6, 3)
for q in range(4):
    with K.at(rz(90 * q)):
        lo = 1.62 if q % 2 == 0 else 3.55                       # short struts along x, long ones over the gates
        zl = (lambda r: roof(r, 0).z + .10) if q % 2 == 0 else (lambda r: 3.05 - max(r - .9, 0) * .235 + .14)
        blade(K, [(1.46, 5.20), (1.24, 4.72), (.88, 4.32), (.84, 3.92), (1.16 + (lo - 1.62) * .2, 3.50 - (lo - 1.62) * .04), (lo, zl(lo) + .06)],
              [(1.44, 5.19), (.88, 4.90), (.50, 4.48), (.52, 3.90), (.80, 3.42), (lo * .82, zl(lo * .82) - .12)], .20, "blade", "edge", n=12, eo=.26, taper=.5)
        bolts(K, [(.86, 4.56)], .055, .10, plain=True)
        z = zl(lo)
        with K.at(T(lo, 0, z), ry(0 if q % 2 == 0 else 13)):    # prong with two bolts where it bites the ridge
            blade(K, [(.34, .52), (.26, .28), (.30, .04), (.62, -.12)], [(-.16, .40), (-.20, .22), (-.26, .02), (-.40, -.10)], .30, "steel", "edge", n=6, eo=.16, taper=.2)
            bolts(K, [(-.02, .26), (.12, .24)], .045, .15, plain=True)

# ---- the trident, flat in the yz plane -----------------------------------------------------------------------------------
with K.at(rz(90)):
    c = [(0, 8.17), (.12, 7.40), (.26, 6.50), (.36, 5.84), (.24, 5.52), (.17, 5.10), (.24, 4.50)]
    blade(K, c, [(-y, z) for y, z in c], .30, n=24, eo=.20, taper=.6, sym=True)
    for s in (1, -1):
        with K.at(scale(s, 1, 1)):
            blade(K, [(.56, 7.06), (.76, 6.40), (.86, 5.70), (.90, 5.06), (.60, 4.92)], [(.55, 7.04), (.55, 6.40), (.56, 5.80), (.58, 5.34), (.50, 5.02)], .20, n=14, eo=.34, taper=.6)
            blade(K, [(.92, 5.44), (.72, 5.10), (.40, 4.86), (.10, 4.66)], [(.90, 5.42), (.56, 5.40), (.34, 5.26), (.08, 5.20)], .22, "steel", "edge", n=8, taper=.3)
            bolts(K, [(.68, 5.18)], .06, .11, plain=True)
            bolts(K, [(.10, 5.62)], .055, .165, plain=True)
for s in (1, -1):
    with K.at(scale(s, 1, 1)):
        blade(K, [(.10, 5.92), (.32, 5.30), (.40, 4.80), (.36, 4.46)], [(.09, 5.90), (.10, 5.30), (.08, 4.80), (.06, 4.46)], .18, n=10, eo=.34, taper=.6)

# ---- the two gates -------------------------------------------------------------------------------------------------------
def hood(t, s, d=0.0):
    """t 0 at the hull .. 1 at the prow, s -1 .. 1 across, d inwards."""
    q = abs(s)
    ya, za = -2.55 - 2.10 * t, 2.86 - .78 * t - d * 1.7
    yb = -3.55 - .50 * t
    g = (1 - q) ** 1.25
    return Vector((math.copysign((1.42 + .05 * t - d * .8) * q ** .94, s), yb + (ya - yb) * g, max(za * (1 - q) ** (1.0 + .18 * t), 0)))


for k in (0, 180):                                              # the front one stands higher, on the floor the units walk on
    with K.at(rz(k), T(0, .35, .55) @ scale(1.16, 1.12, 1.22) if k == 0 else Matrix()), (K.group("hood", at=(.50, .66), way="rise") if k == 0 else K.at(Matrix())):
        N = 8
        S = [-1 + i / N for i in range(2 * N + 1)]
        K.loft([[hood(i / 5, s) for s in S] + [hood(i / 5 * .97, s, .14) for s in S[::-1]] for i in range(6)], "plum")
        for sg in (-1, 1):
            f = lambda u, v, sg=sg: hood(u, sg * (1 - v))
            tri = [(.10, .22), (.88, .20), (.90, .86), (.10, .80)]
            rim_on(K, f, tri, .07, .10, "iron", flip=-sg, step=4)
            patch(K, f, tri, .06, "pale", 5, 6, .05, flip=-sg)
            K.tube([hood(1, sg * (1 - v), -.02) for v in (0, .2, .4, .6, .8, 1)], [.12, .11, .10, .10, .11, .13], "iron", 6, 10)
            K.tube([hood(.95, sg * (1 - v), .10) for v in (0, .2, .4, .6, .8, 1)], .055, "steel", 5, 8)
        P = [Vector((0, -y, 3.05 - max(y - .9, 0) * .235 + .02)) for y in (.95, 1.8, 2.7, 3.6, 4.62)]
        K.sweep([(p.x, p.y, p.z) for p in P], [(-.13, -.12), (-.13, .06), (-.07, .15), (.07, .15), (.13, .06), (.13, -.12)], "iron")
        z = P[-1].z
        with K.at(rz(-90)):                                     # horn and beak on the prow
            blade(K, [(4.44, z + 1.62), (4.66, z + 1.05), (4.74, z + .52), (4.86, z + .16), (4.70, z - .14)], [(4.43, z + 1.60), (4.42, z + 1.05), (4.34, z + .55), (4.20, z + .20), (4.10, z)], .22, n=12, eo=.3, taper=.6)
            blade(K, [(4.40, z + .16), (4.72, z + .10), (4.86, z + .30)], [(4.40, z - .16), (4.72, z - .10), (4.855, z + .29)], .24, "steel", "edge", n=6)
            blade(K, [(4.52, z + .02), (4.68, z - .16), (4.72, z - .46)], [(4.36, z - .10), (4.52, z - .24), (4.71, z - .45)], .20, "steel", "edge", n=5)
            bolts(K, [(4.50, z + .40)], .055, .11, plain=True)
        if k == 0:
            gate_rods(K, 2.5, 1.75, -3.92, .12, 11, .24)
            continue
        for i in range(13):                                     # ribbed curtain
            x = (i - 6) * .20
            q = min(abs(x) / 1.24, .97)
            h = max(2.30 * (1 - q) ** 1.05, .10)
            K.cyl((x, -3.92, 0), (x, -3.92 + .28 * h / 2.3, h), .12, "rust", n=6, bevel=.01)
        for zz in (.45, .95, 1.45):
            w = 1.24 * (1 - (zz / 2.3) ** .95) - .06
            K.box((0, -4.02 + .12 * zz, zz), (2 * w, .06, .07), "iron", .015)
        K.box((0, -3.98, .04), (2.7, .36, .08), "iron", .03)

K.finish()
