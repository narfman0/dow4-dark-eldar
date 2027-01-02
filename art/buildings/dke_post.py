"""Dark Eldar listening post, tier 1: the Janus helm on its stem between two pairs of blades. Tier 2 adds turning guns."""
from kit import *
from common_dark_eldar import *


def post_materials(K):
    materials(K, crimson=True, plum=(52, 47, 78))
    K.mat("blade", (160, 157, 168), low=(124, 120, 131), rough=.38, metal=.3, bump=.3, scale=1.4, wear=0, grain=(1.6, 1.6, .3))
    K.mat("edge", (204, 204, 211), low=(178, 177, 186), rough=.3, metal=.3, bump=.12, scale=1, wear=0)
    K.mat("steel", (140, 138, 144), low=(108, 106, 111), high=(212, 212, 218), rough=.4, metal=.3, bump=.25, scale=1.2, wear=.9)
    K.mat("iron", (66, 63, 68), low=(46, 44, 48), high=(150, 148, 154), rough=.5, metal=.25, scale=1.2, wear=.9)
    K.mat("black", (40, 38, 42), low=(30, 28, 32), high=(104, 101, 108), rough=.5, metal=.15, scale=1.2)
    K.mat("night", (46, 42, 54), low=(34, 31, 40), high=(120, 116, 128), rough=.45, metal=.1, scale=1.2)
    K.mat("rust", (100, 52, 48), low=(68, 36, 34), high=(160, 104, 94), rough=.6, scale=2.4)
    K.mat("crimson", (108, 36, 36), low=(72, 24, 26), high=(190, 122, 114), rough=.4, metal=.1, scale=1.6)
    K.mat("pale", (172, 181, 178), low=(122, 128, 125), high=(226, 233, 230), rough=.5, scale=1.5)
    K.mat("lav", (118, 113, 134), low=(94, 90, 108), rough=.45, metal=.15, scale=.8)


ZZ = [(3.56, .60, -1.16), (3.50, .64, -1.235), (3.40, .665, -1.285), (3.28, .52, -1.29), (3.12, .385, -1.30), (2.96, .335, -1.33), (2.87, .34, -1.355),
      (2.77, .47, -1.39), (2.69, .41, -1.42), (2.44, .235, -1.48), (2.20, .11, -1.54), (1.99, .006, -1.60)]


def face(z):
    """Half width and front line of the mask at height z."""
    for (a, wa, ya), (b, wb, yb) in zip(ZZ, ZZ[1:]):
        if a >= z >= b:
            t = (a - z) / (a - b)
            return wa + (wb - wa) * t, ya + (yb - ya) * t
    return ZZ[-1][1:]


def on_face(x, z, d=0.0):
    w, y = face(z)
    return Vector((x, y + .95 * abs(x) ** 1.8 * w ** .2 - d, z))


def helm_two_faced(K, tris=3400, slit=False):
    """slit = narrow eyes without lower lids (tier 3). The bone helm over the beam, one face along -y and one along +y."""
    zc = 3.62
    parts = [("ball", (0, 0, zc), (.62, 1.10, .655)), ("ball", (0, .56, zc - .03), (.63, .62, .58)), ("ball", (0, -.56, zc - .03), (.63, .62, .58)),
             ("cut", (0, 0, 2.93), (.50, .92, .36))]
    for s in (-1, 1):
        parts += [("limb", [(-.60, s * .62, 3.50), (-.50, s * .92, 3.535), (-.27, s * 1.10, 3.565), (0, s * 1.165, 3.58), (.27, s * 1.10, 3.565), (.50, s * .92, 3.535), (.60, s * .62, 3.50)], [.12, .12, .115, .11, .115, .12, .12]),
                  ("limb", [(-.60, s * .55, 3.40), (-.56, s * .85, 3.36), (-.42, s * 1.10, 3.26)], [.13, .13, .08]),
                  ("limb", [(.60, s * .55, 3.40), (.56, s * .85, 3.36), (.42, s * 1.10, 3.26)], [.13, .13, .08]),
                  ("cut", (s * .72, 0, 3.32), (.40, .50, .44))]
    K.organic(parts, "pale", voxel=.034, tris=tris, smooth=3)
    for s in (0, 180):
        with K.at(rz(s)):
            # the mask: one curved, pointed shield from the forehead to the chin, with jaw barbs
            U = [-1, -.8, -.58, -.36, -.12, .12, .36, .58, .8, 1]
            L = []
            for z, w, y in ZZ:
                L.append([on_face(u * w, z) for u in U] + [on_face(u * w * .95, z, -.10 * min(w / .3, 1)) for u in U[::-1]])
            K.loft(L, "pale")
            for m in (-1, 1):                                   # slit eyes under a sharp brow
                eye = [(.10, 3.375), (.20, 3.35), (.36, 3.40), (.47, 3.475), (.30, 3.465), (.17, 3.425)]
                if slit:
                    eye = [(.09, 3.395), (.21, 3.378), (.36, 3.418), (.48, 3.480), (.33, 3.462), (.18, 3.432)]
                n = len(eye)
                pts = [on_face(m * x, z, .012) for x, z in eye] + [on_face(m * x, z, -.05) for x, z in eye]
                K.emit(pts, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], "black")
                K.tube([on_face(m * .03, 3.42, .0), on_face(m * .16, 3.46, .025), on_face(m * .33, 3.51, .03), on_face(m * .58, 3.55, .0)], [.014, .04, .042, .01], "pale", 6, 9)
                if not slit:
                    K.tube([on_face(m * .13, 3.325, .0), on_face(m * .28, 3.335, .014), on_face(m * .45, 3.41, .0)], [.008, .022, .006], "pale", 6, 6)
            for x, a, b in ((-.15, 3.20, 2.62), (0, 3.24, 2.50), (.15, 3.20, 2.62)):      # teeth: three slots between ridges
                K.tube([on_face(x, a), on_face(x * .95, (a + b) / 2, .004), on_face(x * .62, b)], [.014, .028, .008], "black", 6, 6)
            for x, a, b in ((-.215, 3.18, 2.72), (-.075, 3.26, 2.50), (.075, 3.26, 2.50), (.215, 3.18, 2.72)):
                K.tube([on_face(x, a), on_face(x * .95, (a + b) / 2, .004), on_face(x * .62, b)], [.014, .030, .01], "pale", 6, 6)
            # crest strip, comb slits on the crown
            top = lambda u, v: Vector((.63 * sin(u), -1.19 * sin(v) * cos(u), zc + .668 * cos(v) * cos(u)))
            patch(K, top, (-.17, .17, .20, .72), .028, "lav", 3, 6, .025, flip=-1)
            for m in (-1, 1):
                for i in range(3):
                    a = m * .62 + m * .10 * i
                    patch(K, top, (a - .022, a + .022, .24, .46), .02, "black", 1, 3, .006, flip=-1)
    # cap
    K.revolve([(.27, 4.20), (.27, 4.27), (.22, 4.31), (.16, 4.33), (.155, 4.50), (.20, 4.54), (.20, 4.58)], "iron", 16)
    K.revolve([(.21, 4.57), (.19, 4.62), (.12, 4.69), (.02, 4.80)], "plum", 16)


def shoulder(K):
    """Pod, thorns and crystal at x = 1.42; the blades hang outside it."""
    with K.at(T(1.42, 0, 0)):
        K.revolve([(.012, 2.54), (.10, 2.68), (.20, 2.92), (.255, 3.20), (.27, 3.56), (.33, 3.64), (.345, 3.72), (.30, 3.79), (.21, 3.80), (.19, 3.70, "black"), (.02, 3.69, "black")], "crimson", 12)
        K.ring((0, 0, 3.52), .275, .022, "iron", n=12, ns=5)
        for M in radial(6, 30):
            with K.at(M):
                blade(K, [(.27, 3.74), (.33, 3.85), (.38, 3.97)], [(.19, 3.72), (.27, 3.87), (.378, 3.971)], .09, "crimson", "crimson", n=4)
                K.tube([(.262, 0, 3.44), (.225, 0, 3.05), (.13, 0, 2.74)], [.02, .03, .012], "crimson", 5, 5)
        K.revolve([(.10, 3.66), (.155, 3.80), (.15, 3.92), (.05, 4.16), (.004, 4.27)], "pale", 6)
        for M in radial(6, 30):
            with K.at(M):
                with K.at(aim((.128, 0, 3.90), (1, 0, 4.15))):
                    K.box((0, 0, 0), (.03, .17, .03), "black", .006)


def arm_and_blades(K, kx, kz):
    """The two crescents outside the pod; kx, kz shrink them towards the arm for tier 1."""
    f = lambda P: [(1.69 + (x - 1.69) * kx, 3.40 + (z - 3.40) * kz) for x, z in P]
    # arm: steel crescent with a plum field
    ao, ai = f([(1.55, 3.66), (2.10, 3.62), (2.46, 3.86), (2.62, 4.10)]), f([(1.55, 3.12), (1.86, 2.98), (2.30, 3.14), (2.60, 4.06)])
    blade(K, ao, ai, .26, "blade", "edge", n=10, taper=.5)
    a, b = between(ao, ai, .26, .80, .04, .72)
    blade(K, a, b, .30, "plum", "plum", n=7, taper=.2)
    blade(K, f([(1.98, 3.16), (2.02, 2.92), (1.92, 2.66)]), f([(1.66, 3.16), (1.78, 2.94), (1.91, 2.665)]), .18, "blade", "edge", n=6)
    # upper crescent
    uo = f([(2.44, 6.24), (2.80, 5.78), (3.00, 5.22), (3.04, 4.72), (2.88, 4.14), (2.46, 3.56), (1.98, 3.40)])
    ui = f([(2.43, 6.22), (2.56, 5.74), (2.58, 5.22), (2.54, 4.72), (2.40, 4.20), (2.16, 3.84), (1.92, 3.58)])
    blade(K, uo, ui, .17, n=24, eo=.30, taper=.7)
    a, b = between(uo, ui, .46, .66, .14, .74)
    blade(K, a, b, .205, "steel", "steel", n=12, taper=.3)
    # lower crescent, thicker, in front of it, with a stepped inner row of plates
    lo = f([(3.29, 4.81), (3.27, 4.16), (3.10, 3.50), (2.84, 3.02), (2.54, 2.74), (2.22, 2.56)])
    li = f([(3.28, 4.79), (2.86, 4.30), (2.70, 3.78), (2.44, 3.36), (2.26, 3.02), (2.20, 2.58)])
    blade(K, lo, li, .24, n=20, eo=.34, taper=.7)
    a, b = between(lo, li, .50, .72, .16, .84)
    blade(K, a, b, .285, "iron", "iron", n=12, taper=.3)
    for t in (.52, .64, .76, .88):                              # barbed ribs across it
        p, q = (spline([(x, z, 0) for x, z in P], t) for P in (lo, li))
        d = (q - p).normalized()
        w = p.lerp(q, .40)
        e = q + d * .10
        with K.at(Matrix()):
            K.tube([(w.x, 0, w.y), (q.x, 0, q.y), (e.x, 0, e.y + .05)], [.12 * 1.35, .10 * 1.3, .01], "blade", 6, 4, flat=.32)
    P = lambda C, t, s: tuple(spline([(x, z, 0) for x, z in C[0]], t).lerp(spline([(x, z, 0) for x, z in C[1]], t), s))[:2]
    bolts(K, [P((uo, ui), .46, .52), P((uo, ui), .70, .56)], .045, .09)
    bolts(K, [P((lo, li), .24, .44), P((lo, li), .60, .46)], .045, .125)


def ring_tier1(K):
    """Eight-sided collar under the helm: z 1.80 - 2.79."""
    c = cos(radians(22.5))
    K.revolve([(.80, 1.72, "black"), (.98, 1.82), (1.06, 1.92), (1.07, 2.44), (1.10, 2.47, "iron"), (1.10, 2.53, "iron"), (1.05, 2.56), (.80, 2.76), (.62, 2.79)], "plum", 8, start=22.5)


def ring_faces(K, vents=True):
    for k in range(8):
        with K.at(rz(45 * k)):
            with K.at(wall((0, -.982, 1.93), (0, -.99, 2.44), (0, -1, 0))):
                if vents:
                    frame(K, rect(.40, .40), .06, .06, "iron")
                    louvres(K, .36, .36, 6, d=.04)
                else:
                    hexa = [(-.30, -.18), (.30, -.18), (.36, 0), (.30, .18), (-.30, .18), (-.36, 0)]
                    frame(K, hexa, .045, .05, "iron")
                    K.prism([(x * .8, y * .76) for x, y in hexa], -.02, .035, "plum", .015)
                for s in (-1, 1):
                    K.rivets([(s * .37, .20, .0), (s * .37, -.20, .0)], .022, "steel")
            with K.at(wall((0, -.985, 2.55), (0, -.74, 2.76), (0, -1, 0))):
                K.prism([(-.32, -.10), (.32, -.10), (.24, .10), (-.24, .10)], -.02, .03, "plum", .012)


def post(K, tier):
    big = tier > 1
    kp, kf = (1.0, 1.0) if big else (.90, .775)
    # ---- plinth: eight sides, a vent in each, grooved top
    R = 1.66 * kp
    K.revolve([(R * 1.0, 0), (R * 1.02, .05), (R * 1.0, .12), (R * .84, .50), (R * .80, .555), (R * .72, .57), (.70, .60)], "pale", 8, start=0)
    c = cos(radians(22.5))
    for k in range(8):
        with K.at(rz(22.5 + 45 * k)):
            with K.at(wall((0, -R * c, .12), (0, -R * .84 * c, .50), (0, -1, 0))):
                w, h = 1.02 * kp, .20
                frame(K, rect(w, h, 0, .0), .055, .055, "pale")
                K.box((0, 0, 0), (w, h, .02), "black", .004)
                for i in range(12):
                    K.box(((i + .5) * w / 12 - w / 2, 0, .012), (w / 12 * .62, h * .9, .035), "rust", 0)
            # raised paving on the top, a dark seam round it
            a, b = R * .78 * c, 1.0 * c * (.95 if big else .93)
            tw = lambda r: r * math.tan(radians(22.5))
            poly = [(-tw(a) + .07, -a), (tw(a) - .07, -a), (tw(b) - .07, -b), (-tw(b) + .07, -b)]
            K.prism(poly, .50, .605, "pale", .02)
            g = [(p[0] * .62, p[1] + (.0)) for p in poly]
            K.prism([(g[0][0], -a + .05), (g[1][0], -a + .05), (g[2][0], -b - .05), (g[3][0], -b - .05)], .55, .628, "pale", .015)
    # ---- stem
    K.revolve([(1.00, .52), (.98, .64, "iron"), (.90, .70, "iron"), (.84, .80), (.74, 1.05), (.66, 1.35), (.63, 1.62), (.68, 1.74, "iron"), (.80, 1.80, "iron")], "plum", 24)
    for k in range(4):
        with K.at(rz(90 * k)):                                  # raised shield on the stem between two fins
            S = lambda u, v: Vector((sin(u) * (.63 + .235 * (1 - v) ** 1.9), -cos(u) * (.63 + .235 * (1 - v) ** 1.9), .78 + .84 * v))
            patch(K, S, ((-.30, .06), (.30, .06), (.34, .95), (-.34, .95)), .035, "plum", 4, 6, .03)
            patch(K, S, ((-.10, .30), (.10, .30), (.03, .80), (-.03, .80)), .03, "iron", 2, 4, .015, lift=.03)
    # ---- fins with pale claws
    g = lambda P: [((1.40 + (x - 1.40) * kf) if x > 1.40 else x * (kp if x > 1 else 1), z) for x, z in P]
    for k in range(4):
        with K.at(rz(45 + 90 * k)):
            fo = g([(.62, 1.86), (.80, 1.42), (1.10, .98), (1.52, .78), (2.12, .72), (2.30, .64)])
            fi = g([(.50, 1.50), (.58, 1.10), (.80, .60), (1.32, .16), (1.86, .06), (2.22, .02)])
            blade(K, fo, fi, .20, "black", "iron", n=14, eo=.16, taper=.2)
            a, b = between(fo, fi, .34, .66, .24, .80)
            blade(K, a, b, .25, "night", "night", n=8, taper=.1)
            shoe_o = g([(2.02, .80), (2.20, .76), (2.62, .50), (3.38, .015)])
            shoe_i = g([(1.52, .02), (2.00, .0), (2.60, .03), (3.37, .0)])
            blade(K, shoe_o, shoe_i, .28, "pale", "pale", n=10, eo=.22, taper=.7)
            bolts(K, g([(2.18, .52), (1.98, .24)]), .035, .125)
            bolts(K, [(1.02, .82), (.76, 1.24)], .03, .10)
    # ---- neck with violet lights
    K.revolve([(.70, 2.70), (.66, 2.84), (.58, 3.05), (.66, 3.12), (.66, 3.22)], "black", 16)
    for M in radial(16):
        with K.at(M):
            K.tube([(.675, 0, 2.80), (.605, 0, 3.06)], [.052, .045], "core", 6, 1, flat=1.0)
    for M in radial(16, 11.25):
        with K.at(M):
            K.tube([(.70, 0, 2.76), (.62, 0, 3.10)], .042, "iron", 6, 1)
    # ---- beam through the helm
    for s in (0, 180):
        with K.at(rz(s)):
            sec = lambda x, d, z0, z1: [(x, -d, z0 + .10), (x, -d, z1 - .12), (x, -d * .65, z1), (x, d * .65, z1), (x, d, z1 - .12), (x, d, z0 + .10), (x, d * .6, z0), (x, -d * .6, z0)]
            K.loft([sec(-.05, .56, 3.02, 3.78), sec(.50, .52, 3.02, 3.76), sec(.56, .46, 3.06, 3.70), sec(1.22, .26, 3.14, 3.62)], "iron")
            for y in (-1, 1):
                K.tube([(.42, y * .53, 3.24), (.80, y * .43, 3.27), (1.26, y * .28, 3.30)], .065, "rust", 8, 6)
                K.tube([(.42, y * .51, 3.40), (.80, y * .41, 3.42), (1.26, y * .27, 3.43)], .045, "black", 6, 6)
                K.tube([(.55, y * .40, 3.70), (.90, y * .30, 3.68), (1.25, y * .18, 3.63)], .045, "steel", 6, 6)
                for x in (.72, .92, 1.10):
                    K.box((x, y * (.50 - (x - .5) * .29), 3.34), (.05, .10, .30), "steel", .015)
            for x in (.66, .84, 1.02):
                K.box((x, 0, 3.72 - (x - .56) * .12), (.09, .30, .07), "steel", .015)
            shoulder(K)
            arm_and_blades(K, *((1, 1) if big else (.75, .835)))
    helm_two_faced(K)


def guns(K):
    """Everything that turns in tier 2: the collar, its housings, hoses and the two splinter cannons."""
    c = cos(radians(22.5))
    for k in range(8):                                          # housings: cannon mounts at the sides, power packs behind
        if k in (2, 6):
            with K.at(rz(45 * k)):
                K.loft([[(x * w, y, 2.21 + z * h) for x, z in ((-1, -1), (1, -1), (1, .5), (.7, 1), (-.7, 1), (-1, .5))] for y, w, h in ((-.90, .30, .28), (-1.10, .27, .24), (-1.28, .20, .19))], "iron")
                with K.at(wall((0, -1.285, 2.09), (0, -1.285, 2.33), (0, -1, 0))):
                    frame(K, rect(.26, .22), .04, .04, "steel")
                    louvres(K, .24, .20, 4, d=.03)
                K.cyl((0, -1.22, 2.19), (0, -1.62, 2.19), .075, "black", n=10)
                K.ring((0, -1.40, 2.19), .09, .025, "steel", (0, 1, 0), 12, 6)
    for m in (-1, 1):
        with K.at(rz(180 + 45 * m)):
            K.box((0, -1.06, 2.21), (.46, .42, .56), "iron", .07)
            K.box((0, -1.28, 2.21), (.30, .06, .36), "black", .02)
            for z in (2.08, 2.17, 2.26, 2.35):
                K.box((0, -1.31, z), (.28, .05, .045), "steel", .012)
        K.cyl((m * .92, 1.02, 2.15), (m * 1.04, 1.13, 2.13), .13, "iron", n=12)
        H = [(m * .96, 1.06, 2.14), (m * 1.28, 1.16, 2.04), (m * 1.58, .92, 1.98), (m * 1.64, .56, 2.05), (m * 1.64, .34, 2.12)]
        K.tube(H, .075, "black", 8, 20)
        for i in range(2, 15):
            p, q = spline(H, i / 16), spline(H, i / 16 + .01)
            K.ring(p, .078, .018, "iron", q - p, 10, 5)
        with K.at(T(m * 1.72, 0, 2.12), scale(m, 1, 1)):
            cannon(K)


def cannon(K):
    """Splinter cannon along -y, its middle at the origin; +x is the outside."""
    side = lambda P, x0, x1, mat, bev: _slab_yz(K, P, x0, x1, mat, bev)
    # stock and receiver
    side([(.44, .10), (.34, .28), (.12, .24), (-.10, .12), (-.10, -.12), (.10, -.24), (.30, -.18), (.24, -.04)], -.10, .10, "crimson", .035)
    K.ball((.02, .10, .10), (.13, .20, .11), "lav", 12, 8)
    K.ring((.02, .10, .06), .17, .022, "iron", n=14, ns=5)
    side([(.0, .13), (-.22, .20), (-1.08, .17), (-1.20, .02), (-1.12, -.20), (-.34, -.17), (.0, -.10)], -.135, .135, "crimson", .04)
    side([(-.30, .10), (-.96, .08), (-1.02, -.02), (-.92, -.09), (-.36, -.07)], -.16, .16, "crimson", .02)
    side([(-.42, .045), (-.80, .035), (-.84, -.02), (-.44, -.03)], -.172, .172, "black", .008)
    for y in (-.50, -.60, -.70):
        K.box((0, y, .01), (.358, .045, .05), "rust", .008)
    K.box((0, -1.14, -.03), (.29, .07, .33), "steel", .025)
    # ribbed barrel with thorns
    K.cyl((0, -1.10, -.05), (0, -2.42, -.05), .085, "crimson", n=10)
    for i in range(9):
        y = -1.24 - i * .13
        K.cyl((0, y, -.05), (0, y - .075, -.05), .122, "crimson", n=8, bevel=.02)
    K.tube([(0, -1.14, .055), (0, -2.38, .055)], .042, "crimson", 6)
    for i in range(6):
        y = -1.26 - i * .20
        blade_yz(K, [(y + .10, .05), (y + .02, .13), (y - .06, .235)], [(y - .05, .05), (y - .045, .13), (y - .061, .234)], .055, "crimson", "crimson", 3)
    K.cyl((0, -2.38, -.05), (0, -2.48, -.05), .125, "crimson", n=10, bevel=.03)
    with K.at(aim((0, -2.46, -.05), (0, -3, -.05))):
        K.revolve([(.095, 0), (.09, .06), (.075, .10), (.082, .15), (.074, .17), (.045, .165, "black"), (.04, .06, "black"), (.002, .05, "black")], "pale", 10)
    # bayonet slung under it
    blade_yz(K, [(-1.02, -.20), (-1.40, -.215), (-1.90, -.21), (-2.50, -.13)], [(-1.06, -.30), (-1.36, -.37), (-1.92, -.345), (-2.49, -.135)], .055, "steel", "edge", 9)
    for y in (-1.20, -1.62):
        K.box((0, y, -.19), (.06, .09, .13), "iron", .015)


def _slab_yz(K, P, x0, x1, mat, bev):
    with K.at(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
        K.prism(P, x0, x1, mat, bev)


def blade_yz(K, outer, inner, t, body, edge, n):
    """blade() in the yz plane: points are (y, z)."""
    with K.at(rz(90)):
        blade(K, outer, inner, t, body, edge, n=n)
