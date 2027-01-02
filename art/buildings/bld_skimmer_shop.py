from kit import *
from common_dark_eldar import *

K = Kit("dark-eldar", "bld_skimmer_shop")
materials(K)
bold(K, plum=(84, 78, 112))
V3 = Vector
YZ = rz(90)                                                     # local x = +y (towards the head), local z = up


def curve(P, u):
    """Point of a list at index u (0 .. len-1)."""
    return spline(P, u / (len(P) - 1))


# ---- skins: U = upper shell (ridge v 0 .. shoulder v 1), L = lower shell (shoulder .. hem), u from the head to the tail ----
UR = [(0, 3.05, 3.80), (0, 1.20, 4.16), (0, -.95, 4.30), (0, -2.75, 4.18), (0, -4.42, 3.82)]
US = [(1.50, 2.95, 2.50), (1.66, 1.80, 2.40), (1.58, .10, 2.05), (1.28, -1.18, 1.36), (.05, -4.32, 3.70)]
LT = [(1.30, 4.70, 2.35), (1.42, 3.05, 2.62), (1.50, 1.75, 2.52), (1.42, .10, 2.18), (1.20, -1.15, 1.80), (.30, -2.40, 2.42), (.04, -3.60, 1.92), (.02, -4.72, 1.02)]
LB = [(2.62, 3.66, .72), (2.96, 2.95, .56), (3.08, 2.25, .50), (3.00, 1.10, .46), (2.62, .0, .44), (1.75, -1.50, .44), (.86, -3.20, .60), (.04, -4.74, .86)]


def U(u, v):
    a, b, t = curve(UR, u), curve(US, u), min(max(v, 0), 1.02) * pi / 2
    s, c = sin(t) ** .88, max(cos(t), 0) ** .80
    return V3((b.x * s, a.y + (b.y - a.y) * (1 - cos(t)), b.z + (a.z - b.z) * c))


def L(u, w):
    a, b = curve(LT, u), curve(LB, u)
    p = a.lerp(b, w)
    return p + V3((.55, 0, .45)) * sin(pi * min(max(w, 0), 1)) * .42 * min(1, b.x / 1.5)


def lifted(S, f, flip):
    """Skin S raised by f(u, v)."""
    def G(u, v):
        e = 1e-3
        n = (S(u + e, v) - S(u - e, v)).cross(S(u, v + e) - S(u, v - e))
        return S(u, v) + (n.normalized() if n.length > 1e-12 else V3((0, 0, 1))) * flip * f(u, v)
    return G


# u runs to the tail (-y), v runs outwards (+x) and down: u x v points into the hull
FL = 1


def segment(K, S, u0, u1, v0, v1, lip, nu=4, nv=6, rib=.20, glow=True, mat="plum"):
    """Shell plate that rises towards the tail and ends in a lip over the next one, light in the gap under the lip."""
    k = lambda u: max(min((u - u0) / (u1 - u0), 1.0), 0)
    G = lifted(S, lambda u, v: .02 + lip * (max(min((u - u0) / (u1 - u0), 1.1), 0) ** 1.4 if glow else sin(pi * k(u))), FL)
    patch(K, G, (u0, u1, v0, v1), .07, mat, nu, nv, .06, sink=.20 if glow else .06, flip=FL)
    if not glow:                                                # tail piece: bright rim along its outer edge instead of a lip
        rib_on(K, G, [(u0 + .04, v1 - .07), ((u0 + u1) / 2, v1 - .07), (u1 - .01, v1 - .04)], .26, .15, "steel", "edge", flip=FL, steps=12, taper=(1.1, .3))
        return
    q = u1 - .10 * rib / .2 * .6
    rib_on(K, G, [(q, v0 + .01), (q, (v0 + v1) / 2), (q, v1 - .01)], rib, .15, "steel", "edge", flip=FL, steps=nv + 1)
    B = lifted(S, lambda u, v: .07, FL)
    P = [B(u1 + .05, v0 + (v1 - v0) * k / 6) for k in range(1, 7)]
    K.tube(P, .10, "violet", 6, 7)


# ---- dark hulls under the plates --------------------------------------------------------------------------------------------
mirror = lambda P: [V3((-p.x, p.y, p.z)) for p in P]
A, B = [], []
for i in range(17):
    h = [U(4 * i / 16, v / 6) * 1.0 for v in range(7)]
    c = V3((0, h[-1].y, h[-1].z - .10))
    h = [c + (p - c) * .97 for p in h]
    A.append(mirror(h[:0:-1]) + h)
K.loft(A, "night")
for i in range(22):
    h = [L(7 * i / 21, w / 5) for w in range(6)]
    c = V3((0, h[0].y, .7))
    h = [c + (p - c) * .97 for p in h]
    B.append(mirror(h[::-1]) + h)
K.loft(B, "night")

for mx in (1, -1):
    with K.at(scale(mx, 1, 1)):
        for u0, u1, lip in ((0, 1, .20), (.96, 2, .24)):
            segment(K, U, u0, u1, .03, 1.0, lip)
        segment(K, U, 1.96, 3.98, .03, 1.0, .16, nu=8, glow=False, rib=.10)
        for u0, u1, lip in ((0, 1, .10), (.96, 2, .16), (1.96, 3, .18), (2.96, 4, .20)):
            segment(K, L, u0, u1, .0, .97, lip, nu=3, nv=5, rib=.17)
        segment(K, L, 3.96, 6.9, .0, .97, .10, nu=7, nv=4, glow=False, rib=.10)
        # rims: shoulder and tail edge of the upper shell, hem of the lower one
        rib_on(K, U, [(.05, .995), (1, .995), (2, .995), (3, .995), (3.97, .995)], .24, .17, "steel", "edge", flip=FL, steps=20, taper=(1.1, .25))
        rib_on(K, L, [(.02, .97), (1, .97), (2, .97), (3, .97), (4, .97), (5, .97), (6.95, .97)], .28, .20, "steel", "edge", flip=FL, steps=22, taper=(1.1, .25))
        rib_on(K, L, [(.03, .02), (.03, .5), (.03, .97)], .22, .20, "steel", "edge", flip=FL, steps=6)
        for u in (1, 2, 3):                                     # gems where the ribs cross the shoulder
            p = U(u - .04, 1.0)
            K.ball(p + V3((.14, 0, .02)), (.20, .26, .20), "core", 6, 4)
            K.spike(p + V3((.05, .28, .02)), p + V3((.34, -.42, .10)), .13, "iron", (.12, 0, .06), 5, 4)
        for i, q in enumerate(SIGN):                                          # sheared back, so that it stands upright on the slanting plate
            decal(K, lifted(U, lambda u, v: .10 + .16 * max(sin(pi * (u - 1.96) / 2.02), 0), FL), [(2.62 + x * .66 - y * .28, .47 - y * .48) for x, y in q], .07 - .014 * i, "pale", FL)
        for u in (.55, 1.5, 2.5, 3.5):                          # folded inner cuffs on the hem
            p, q = L(u - .36, .985), L(u + .36, .985)
            K.tube([p + V3((-.06, 0, -.16)), (p + q) / 2 + V3((-.02, 0, -.18)), q + V3((-.06, 0, -.16))], .16, "night", 6, 4)

# ---- keel, horns -------------------------------------------------------------------------------------------------------------
K.loft([[(x * w, y, z + dz) for x, dz in ((-1, -.10), (0, .20), (1, -.10))] for y, z, w in ((2.4, 3.98, .10), (1.2, 4.30, .20), (-.9, 4.44, .22), (-2.8, 4.28, .16), (-4.55, 3.86, .03))], "edge")


K.loft([[(x * w, y, z + dz) for x, dz in ((-1, -.34), (-.5, .02), (.5, .02), (1, -.34))] for y, z, w in ((-1.9, 2.72, .74), (-3.0, 2.46, .60), (-3.8, 2.06, .44), (-4.74, 1.14, .10))], "steel")
slab(K, [(-.80, 2.0), (.80, 2.0), (.12, 3.62), (-.12, 3.62)], .10, "violet", 0, y=-2.80)
K.loft([[(x * w, y, z + dz) for x, dz in ((-1, -.10), (0, .20), (1, -.10))] for y, z, w in ((-2.2, 2.74, .10), (-3.0, 2.50, .15), (-3.8, 2.08, .12), (-4.80, 1.14, .03))], "edge")


# sharp points where the two shells end
for y0, z0, w, h, y1, z1 in ((-3.70, 3.86, .56, .36, -5.02, 3.98), (-4.10, 1.18, .60, .44, -5.24, .92)):
    K.loft([[(x * w, y0, z0 + z * h) for x, z in ((-1, -.35), (0, .75), (1, -.35), (0, -.9))], [(x * .012, y1, z1 + z * .012) for x, z in ((-1, -.35), (0, .75), (1, -.35), (0, -.9))]], "steel")


def sickle(dy, dz, k, kz):
    """Horn on the spine: root at y 2.2 .. 1.0, z 3.7, tip at y .04, z 7.62 for k = 1."""
    f = lambda P: [(1.6 + (y - 1.6) * k + dy, 3.7 + (z - 3.7) * kz + dz) for y, z in P]
    with K.at(YZ):
        blade(K, f([(.95, 3.60), (.70, 4.25), (.22, 5.15), (-.10, 6.30), (.04, 7.62)]), f([(2.45, 3.90), (1.72, 4.40), (.98, 5.25), (.44, 6.36), (.05, 7.60)]), .40 * k ** .5, "blade", "edge", n=13, eo=.32, ei=.22, taper=.7)
        slab(K, f([(2.45, 3.55), (2.36, 3.92), (1.80, 4.16), (1.00, 4.30), (.72, 4.00), (.80, 3.55)]), .52 * k ** .5, "iron", .05)
        slab(K, f([(2.10, 3.72), (2.05, 3.98), (1.80, 4.10), (1.15, 4.18), (1.05, 3.95), (1.10, 3.72)]), .60 * k ** .5, "violet", .01)
        bolts(K, f([(1.35, 4.62)]), .08, .16 * k ** .5, plain=True)


sickle(0, .18, 1, .965)
sickle(-2.40, .30, 1, .965)
sickle(-4.60, .10, 1, .88)
sickle(-4.86, -1.50, .98, .78)

# ---- the head: a visor with slit eyes and teeth, open behind ------------------------------------------------------------------
HR = [(0, 6.32, 2.86), (0, 5.95, 3.36), (0, 5.35, 3.88), (0, 4.50, 4.38), (0, 3.65, 4.66), (0, 2.90, 4.66)]
HS = [(.06, 6.28, 2.70), (.80, 5.72, 2.28), (1.16, 5.25, 2.26), (1.50, 4.55, 2.38), (1.64, 3.55, 2.46), (1.66, 2.45, 2.50)]


def H(u, v):
    a, b, t = curve(HR, u), curve(HS, u), min(max(v, 0), 1.02) * pi / 2
    s, c = sin(t) ** .90, max(cos(t), 0) ** .85
    return V3((b.x * s, a.y + (b.y - a.y) * (1 - cos(t)) + .62 * sin(pi * min(max(v, 0), 1)) * max(u / 5, 0) ** 5, b.z + (a.z - b.z) * c))


# the head is the gate: it folds back over the spine
with K.on(K.door("jaw", (0, 2.9, 4.35), move=(0, -.3, .55), turn=60, axis=(1, 0, 0), seconds=.7)):
    Hi = lifted(H, lambda u, v: -.16, FL)
    for mx in (1, -1):
        with K.at(scale(mx, 1, 1)):
            K.loft([[H(u / 3, v / 6) for v in range(7)] + [Hi(max(u / 3, .15), 1 - v / 6) for v in range(7)] for u in range(16)], "plum")
            for u0, u1, v0, v1 in ((2.75, 4.85, .06, .40), (3.55, 4.75, .60, .95), (1.75, 2.45, .72, .95)):
                patch(K, H, (u0, u1, v0, v1), .08, "plum", 4, 3, .06, flip=FL)
            eye = [(2.05, .54), (2.35, .46), (3.40, .47), (3.30, .60), (2.55, .66)]
            decal(K, H, eye, .02, "black", FL)
            rim_on(K, H, eye, .12, .15, "steel", flip=FL, step=1)
            decal(K, H, [(2.25, .565), (2.42, .515), (3.22, .515), (3.14, .565), (2.58, .60)], .05, "violet", FL)
            nose = [(.85, .32), (1.25, .24), (1.55, .30), (1.20, .46)]
            decal(K, H, nose, .02, "black", FL)
            rim_on(K, H, nose, .07, .09, "iron", flip=FL, step=1)
            rib_on(K, H, [(.5, .995), (1.5, .995), (2.5, .995), (4.9, .995)], .20, .16, "steel", "edge", flip=FL, steps=10)
            rib_on(K, H, [(4.93, .03), (4.93, .3), (4.93, .6), (4.93, .97)], .20, .16, "steel", "edge", flip=FL, steps=9)
            for u, l, w in ((.62, .78, .30), (1.15, .95, .34), (1.70, .86, .32), (2.25, .62, .28)):   # teeth
                p = H(u, .97)
                K.loft([[p + V3((x * .10, y * w / 2, .10)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [p + V3((x * .07 - .06, y * w * .34 + .10, -l * .45)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                        [p + V3((x * .01 - .16, y * .012 + .30, -l)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], "edge")
    K.loft([[(x * w, y, z + dz) for x, dz in ((-1, -.08), (0, .20), (1, -.08))] for y, z, w in ((6.36, 2.80, .04), (5.95, 3.40, .11), (5.35, 3.92, .15), (4.50, 4.42, .17), (3.65, 4.70, .18), (2.80, 4.72, .14))], "edge")

# engine in the pit behind the head, spear with its guard
K.box((0, 3.35, 3.25), (1.9, 1.3, .9), "black", .10)
for s in (-1, 1):
    K.cyl((s * .62, 3.75, 3.72), (s * .62, 2.85, 3.80), .24, "iron", n=10)
    K.cyl((s * .62, 3.40, 3.80), (s * .62, 3.18, 3.82), .29, "rust", n=10)
    K.tube([(s * .95, 3.7, 3.55), (s * 1.05, 3.2, 3.62), (s * .85, 2.7, 3.70)], .10, "rust", 6, 6)
    K.tube([(s * .30, 3.8, 3.72), (s * .25, 3.3, 3.95), (s * .22, 2.9, 3.85)], .08, "steel", 6, 6)


def spear(y, z0, z1, k):
    """Three-pronged spear standing at (0, y): foot z0, tip z1."""
    with K.at(T(0, y, z0), scale(k), YZ):
        K.revolve([(.30, -.15), (.26, .35), (.22, .40, "steel"), (.22, .55, "steel"), (.18, .60), (.16, 1.15)], "night", 8)
        blade(K, [(.42, .92), (.36, 1.30), (.40, 1.85)], [(-.30, .86), (-.34, 1.30), (-.52, 1.92)], .44, "pale", "edge", n=5, eo=.2, taper=.2)
        blade(K, [(-.10, 1.74), (-.60, 1.70), (-1.02, 1.80)], [(-.10, 1.42), (-.55, 1.52), (-1.01, 1.79)], .26, "steel", "edge", n=5)
    hh = z1 - z0 - 1.62 * k
    with K.at(T(0, y, z0 + 1.62 * k), YZ, scale(.62 * k ** .4, 1.05, hh / 3.71)):
        trident(K)


spear(2.74, 3.55, 9.42, 1.0)
spear(-5.66, .28, 4.42, .80)

# ---- the sled: pale prow, stern and ribs round a dark keel ---------------------------------------------------------------------
K.loft([[(x * w, y, z) for x, z in ((-1, .10), (-.8, .50), (.8, .50), (1, .10))] for y, w in ((5.4, 1.2), (4.4, 2.0), (2.6, 2.6), (.8, 2.5), (-1.0, 1.75), (-2.8, .95), (-4.4, .45))], "black")


def leaf(P, zi, zo, t, mat="pale", inner=2):
    """Thick plate on an outline whose first `inner` points lie at height zi, the others at zo; edges bevelled."""
    n = len(P)
    c = V3((sum(p[0] for p in P) / n, sum(p[1] for p in P) / n))
    z = lambda i: zi if i < inner else zo
    k = lambda i, s: c + (V3(P[i]) - c) * s
    K.loft([[(P[i][0], P[i][1], z(i) - t) for i in range(n)], [(P[i][0], P[i][1], z(i)) for i in range(n)], [(k(i, .90).x, k(i, .90).y, z(i) + .07) for i in range(n)]], mat)


for mx in (1, -1):
    with K.at(scale(mx, 1, 1)):
        # prow (under the head) and stern, each half a wedge with a raised middle
        K.loft([[(0, 5.0, -.02), (1.36, 5.0, .02), (1.40, 5.0, .55), (.9, 5.0, .95), (0, 5.0, 1.10)], [(0, 6.4, -.04), (.90, 6.5, .0), (.93, 6.52, .20), (.55, 6.4, .42), (0, 6.4, .56)], [(0, 7.58, -.05), (.02, 7.56, -.04), (.02, 7.56, .0), (.01, 7.57, .02), (0, 7.58, .05)]], "pale")
        K.loft([[(0, -2.6, .0), (1.30, -2.7, .02), (1.32, -2.7, .34), (.8, -2.6, .62), (0, -2.6, .74)], [(0, -4.2, -.02), (1.04, -4.35, .0), (1.06, -4.35, .18), (.5, -4.2, .40), (0, -4.2, .52)], [(0, -5.2, -.05), (.36, -5.2, -.02), (.37, -5.2, .10), (.2, -5.2, .28), (0, -5.2, .36)], [(0, -7.38, -.10), (.012, -7.37, -.10), (.012, -7.37, -.08), (.01, -7.38, -.06), (0, -7.4, -.04)]], "pale")
        # slats like bared ribs
        for a, b, w0, w1, sk in (((1.10, 4.85), (1.55, 6.30), .34, .30, .12), ((1.45, 4.45), (2.15, 5.55), .34, .30, .12), ((2.05, 3.85), (2.72, 4.70), .80, .62, .16),
                                 ((1.90, -.95), (2.32, -1.45), .62, .50, -.14), ((1.56, -1.45), (2.16, -2.68), .38, .36, -.14), ((1.15, -1.95), (1.66, -3.70), .38, .36, -.14)):
            a, b = V3(a), V3(b)
            d = (b - a).normalized()
            o = V3((-d.y, d.x)) * (1 if sk > 0 else -1)
            leaf([a + o * w0 / 2 - d * .5, a - o * w0 / 2 - d * .5, b - o * w1 / 2, b + o * w1 / 2 + d * abs(sk) * 1.6], .66, .16, .20)
        # arm: pale armour with a hooked claw, engine pod across it
        sec = lambda x, w, z0, z1: [(x, 1.9 - w, z0), (x, 1.9 - w, z1 - .22 * w), (x, 1.9 - w * .45, z1), (x, 1.9 + w * .45, z1), (x, 1.9 + w, z1 - .22 * w), (x, 1.9 + w, z0)]
        K.loft([sec(2.45, .60, .42, 1.55), sec(3.60, .52, .42, 1.42), sec(4.36, .20, .60, 1.10), sec(4.60, .05, .72, .98)], "iron")
        K.loft([sec(2.55, .72, .40, 1.72), sec(3.10, .74, .30, 1.78), sec(3.42, .66, .34, 1.68)], "pale")
        K.loft([sec(3.30, .60, .38, 1.62), sec(3.85, .46, .42, 1.44), sec(4.12, .36, .50, 1.32)], "pale")
        for x, w, z in ((2.80, .80, 1.80), (3.44, .67, 1.68)):
            K.loft([sec(x - .06, w, .30, z), sec(x + .06, w, .30, z)], "steel")
        with K.at(wall((2.98, 1.17, .55), (3.28, 1.20, 1.25), (.2, -1, 0))):
            for x in (-.12, .12):
                K.box((x, 0, .02), (.07, .42, .08), "black", 0)
        K.loft([[(x, 1.9 + dy, z + .09) for dy, z in ((-.09, 0), (0, .10), (.09, 0))] for x, z in ((2.5, 1.62), (3.10, 1.72), (3.75, 1.46), (4.60, .98))], "edge")
        with K.at(T(0, 1.9, 0)):
            blade(K, [(3.45, .70), (4.45, .80), (5.02, .34), (5.00, -.32), (4.72, -.88)], [(3.40, .10), (4.15, .12), (4.42, -.08), (4.54, -.44), (4.71, -.87)], .36, "blade", "edge", n=12, eo=.32, taper=.6)
            bolts(K, [(4.30, .42)], .09, .17, plain=True)
        with K.at(T(2.98, 1.9, .50), rx(90)):
            K.revolve([(.16, -1.78), (.36, -1.72), (.44, -1.50), (.44, -1.16, "pale"), (.38, -1.10), (.40, -.70), (.40, .70), (.38, 1.10), (.44, 1.16), (.44, 1.50, "pale"), (.36, 1.72), (.16, 1.78)], "iron", 12)
            for z in (-1.0, -.88, .88, 1.0):
                K.ring((0, 0, z), .40, .035, "steel", n=12, ns=5)

# ---- the lit bowl under the jaw ----------------------------------------------------------------------------------------------
with K.at(T(0, 4.05, 0)):
    K.revolve([(1.0, .40), (1.0, .72)], "violet", 24, sx=1.72, sy=1.42)
    K.revolve([(1.16, .20), (1.18, .92), (1.10, 1.06), (.98, 1.02), (.94, .70), (.94, .40), (1.16, .20)], "pale", 28, sx=1.70, sy=1.36, caps=False)
    for k in range(18):
        a = radians(20 * k + 10)
        p = V3((1.60 * cos(a), 1.32 * sin(a), .78))
        K.tube([(p.x * .18, p.y * .18, .80), p], [.05, .075], "black", 5, 1)
        a += radians(10)
        p = V3((1.52 * cos(a), 1.24 * sin(a), .74))
        K.tube([(p.x * .3, p.y * .3, .74), p], [.03, .07], "core", 5, 1)
K.finish(tris=(2000, 45000))
