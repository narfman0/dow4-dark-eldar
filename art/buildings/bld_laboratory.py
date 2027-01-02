from kit import *
from common_dark_eldar import *

K = Kit("dark-eldar", "bld_laboratory")
materials(K)
bold(K, plum=(62, 56, 92), fade=fader(("z", 2.7, 4.4), low=.5))
K.mat("pale", (172, 180, 177), low=(142, 149, 147), high=(222, 229, 227), rough=.48, scale=.6, dirt=.9, wear=1)
K.mat("works", (64, 60, 65), low=(40, 37, 42), high=(168, 163, 170), rough=.5, metal=.15, scale=1.2, wear=1)
K.mat("shine", (88, 81, 124), low=(66, 60, 96), high=(176, 170, 202), rough=.32, metal=.1, scale=1.1, wear=1)
V3 = Vector
SPK = ((-1, 0), (-1, .14), (-.34, .80), (0, 1), (.34, .80), (1, .14), (1, 0))


def spike_claw(rows):
    """Pale ground claw along +x: rows (x, half width, height), with a knife ridge on its back."""
    K.loft([[(x, y * w, z * h) for y, z in SPK] for x, w, h in rows], "pale")
    K.loft([[(x, -.035, h - .06), (x, 0, h + .06), (x, .035, h - .06)] for x, w, h in rows[:-1]] + [[(rows[-1][0] - .04, y, z) for y, z in ((-.006, .02), (0, .035), (.006, .02))]], "edge")




def count(name, t=[0]):
    n = sum(len(f.verts) - 2 for f in K.bm.faces)
    print("NEW part", name, n - t[0])
    t[0] = n


# ---- hull: stations from the tower (front, -y) to the porch: ridge point, eave point, wall foot; both sides mirrored ----
ST = [((0, -2.30, 3.62), (.95, -2.95, 3.22), (1.30, -3.10, 0)),
      ((0, -.95, 3.46), (1.92, -1.75, 2.98), (2.34, -2.00, 0)),
      ((0, -.10, 3.36), (2.50, 0, 2.82), (2.98, 0, 0)),
      ((0, .85, 3.16), (2.55, 1.55, 2.58), (2.98, 1.78, 0)),
      ((0, 1.95, 2.86), (1.95, 2.95, 2.34), (2.30, 3.40, 0)),
      ((0, 3.35, 2.42), (.72, 3.55, 2.18), (1.10, 3.90, 0))]
ST = [tuple(V3(p) for p in s) for s in ST]


def roof(i):
    a, b = ST[i], ST[i + 1]
    return lambda u, t: a[0].lerp(b[0], u).lerp(a[1].lerp(b[1], u), t) + V3((.10 * sin(pi * min(max(t, 0), 1)), 0, .20 * sin(pi * min(max(t, 0), 1)) * (.62 + .38 * sin(pi * min(max(u, 0), 1)))))


def side(i):
    a, b = ST[i], ST[i + 1]
    n = (b[1] - a[1]).cross(V3((0, 0, 1))).normalized()
    return lambda u, t: a[1].lerp(b[1], u).lerp(a[2].lerp(b[2], u), t) - (V3((0, 0, 0)) - n) * (.10 * sin(pi * min(max(u, 0), 1)) * sin(pi * min(max(t, 0), 1)) - .06 * sin(pi * min(max(t, 0), 1)))


L = []
for i in range(5):
    R_, W_ = roof(i), side(i)
    for u in (0, .25, .5, .75) + ((1,) if i == 4 else ()):
        h = [R_(u, t / 4) for t in range(5)] + [W_(u, t / 4) for t in range(1, 5)]
        L.append([V3((-p.x, p.y, p.z)) for p in h[:0:-1]] + h)
K.loft(L, "night")
K.sweep([(p.x, p.y, p.z) for p in (roof(i)(u, 0) for i in range(5) for u in (0, .5))] + [(0, 3.35, 2.42)], [(-.15, -.10), (-.15, .10), (-.08, .19), (.08, .19), (.15, .10), (.15, -.10)], "iron")
P = [roof(i)(u, 0) + V3((0, 0, .17)) for i in range(5) for u in (0, .5)] + [V3((0, 3.35, 2.59))]
K.loft([[p + V3((-.05, 0, -.02)), p + V3((0, 0, .07)), p + V3((.05, 0, -.02))] for p in P], "steel")
count("hull")

for mx in (1, -1):
    with K.at(scale(mx, 1, 1)):
        for i in range(5):
            Rf, Wf = roof(i), side(i)
            # ---- roof bay: plum pillow, sunk seam, raised field with a crescent
            a, b = (.10, .90) if i else (.35, .90)
            patch(K, Rf, ((a, .10), (b, .10), (b, .93), (a, .93)), .065, "plum", 4, 5, .07, flip=-1)
            if i:
                patch(K, Rf, ((a + .14, .22), (b - .14, .22), (b - .09, .84), (a + .09, .84)), .05, "shine", 3, 4, .05, lift=.06, flip=-1)
                c = [(.24, .78), (.34, .60), (.52, .46), (.74, .36), (.60, .50), (.46, .62), (.36, .72)]
                decal(K, Rf, c, .150, "steel", flip=-1, sink=-.08)
                pane(K, Rf, [(.60, .70), (.72, .60), (.74, .76), (.64, .80)], .15, "iron", flip=-1, step=1)
            # ---- wall bay: window slash, arched field, pale skirt with a vent
            patch(K, Wf, (.07, .93, .05, .66), .06, "plum", 4, 5, .06, flip=-1)
            w = [(.20, .135), (.50, .175), (.84, .11), (.85, .235), (.50, .205), (.20, .235)] if i not in (0, 4) else [(.22, .13), (.50, .165), (.78, .13), (.78, .235), (.50, .20), (.22, .235)]
            rim_on(K, Wf, w, .06, .15, "iron", flip=-1, step=1)
            decal(K, Wf, w, .085, "violet", flip=-1)
            m = [sum(q[j] for q in w) / 6 for j in (0, 1)]
            decal(K, Wf, [(m[0] + (u - m[0]) * .88, m[1] + (v - m[1]) * .55) for u, v in w], .10, "core", flip=-1)
            arc = [(.5 + .31 * cos(pi * k / 8), .42 - .12 * sin(pi * k / 8)) for k in range(9)] + [(.19, .62), (.81, .62)]
            rim_on(K, Wf, arc[:9] + [(.19, .625), (.81, .625)], .05, .10, "plum", flip=-1, step=1)
            patch(K, Wf, (.27, .73, .40, .60), .035, "night", 2, 2, .04, lift=.05, flip=-1)
            patch(K, Wf, ((.04, .68), (.96, .68), (.99, 1.0), (.01, 1.0)), .17, "pale", 4, 3, .06, flip=-1)
            v = [(.24, .77), (.76, .77), (.72, .90), (.28, .90)]
            rim_on(K, Wf, v, .07, .25, "pale", flip=-1, step=2)
            pane(K, Wf, v, .175, "black", flip=-1, step=1)
            for k in range(3):
                patch(K, Wf, (.27, .73, .783 + k * .039, .808 + k * .039), .04, "rust", 2, 1, .01, lift=.175, flip=-1)
            e = [Wf(u, 0) for u in (0, .33, .67, 1)]             # eave beam with a bright lip
            K.sweep([(p.x, p.y, p.z) for p in e], [(-.10, -.10), (.12, -.10), (.15, .02), (.05, .11), (-.12, .10)], "iron")
        count("bays")
        # ---- ribs over the roof, fins down the wall, claws at the ground, horns on the eave
        for i, (ang, tip) in enumerate(((None, 0), (-38, 1.25), (0, 2.06), (31.4, 2.11), (62.3, 2.26))):
            if ang is None:
                continue
            rd, e, f = ST[i]
            Rf = roof(i)
            q = [Rf(0, t) for t in (.02, .25, .5, .75, .97)]
            K.sweep([(p.x, p.y, p.z) for p in q], [(-.13, -.10), (-.13, .08), (-.06, .15), (.06, .15), (.13, .08), (.13, -.10)], "iron")
            K.loft([[p + V3((0, -.045, .13)), p + V3((0, 0, .20)), p + V3((0, .045, .13))] for p in q], "steel")
            ze = e.z
            with K.at(T(e.x, e.y, 0), rz(ang)):
                fo = [(.14, ze + .10), (.26, ze * .74), (.50, ze * .52), (.86, ze * .36), (min(1.30, tip), .52)]
                fi = [(-.18, ze + .02), (-.05, ze * .62), (.05, ze * .34), (.25, ze * .12), (min(.95, tip), .02)]
                blade(K, fo, fi, .30, "iron", "steel", n=9, eo=.16, taper=.2)
                a, b = between(fo, fi, .30, .72, .12, .80)
                blade(K, a, b, .355, "black", "black", n=5, taper=.1)
                if i > 1:
                    spike_claw([(.70, .20, .98), (1.00, .27, .74), (1.30, .22, .52), (1.70, .12, .27), (tip + .02, .006, .012)])
                # horn
                with K.at(T(-.02, 0, ze + .06)):
                    blade(K, [(-.02, 1.86), (.20, 1.22), (.30, .66), (.16, .30), (.02, -.06)], [(-.03, 1.85), (-.02, 1.20), (-.10, .72), (-.10, .40), (-.30, .02)], .22, n=11, eo=.36, taper=.6)
                    blade(K, [(-.32, .84), (-.10, .70), (.06, .50)], [(-.31, .83), (-.14, .52), (.04, .36)], .15, "steel", "edge", n=4)
                    blade(K, [(.50, .36), (.46, .02), (.18, -.40)], [(.48, .35), (.18, .14), (-.06, -.12)], .26, "steel", "edge", n=6, eo=.3)
                    bolts(K, [(.13, .62), (.14, .0)], .055, .115, plain=True)
                # clamp halfway down
                with K.at(T(.34, 0, ze * .56)):
                    blade(K, [(.40, .42), (.30, .12), (.34, -.12), (.42, -.34)], [(.38, .41), (.0, .22), (-.02, -.10), (.40, -.33)], .38, "steel", "edge", n=6, eo=.24, taper=.4)
                    bolts(K, [(.14, .10), (.15, -.08)], .045, .185, plain=True)
        count("ribs")

        # ---- brazier on its claw-shaped base
        with K.at(T(2.40, -3.0, 0)):
            K.revolve([(1.02, 0), (1.06, .06), (1.02, .20), (.93, .32), (.84, .34)], "pale", 12, start=15)
            K.revolve([(.80, .30), (.80, .42), (.75, .48, "plum"), (.75, .78, "plum"), (.84, .84, "steel"), (.90, .90, "steel"), (.90, 1.0, "steel"), (.80, 1.05, "steel"), (.70, 1.03, "steel"), (.64, .90, "iron"), (.60, .70, "violet"), (.34, .52, "violet"), (.08, .48, "core")], "iron", 20)
            for k in range(-1, 2):
                h = sqrt(.70 ** 2 - (k * .32) ** 2)
                K.box((k * .32, 0, .965), (.065, 2 * h, .055), "iron", 0)
                K.box((0, k * .32, .985), (2 * h, .065, .055), "iron", 0)
                for j in range(-1, 2):
                    if abs(k) + abs(j) < 2:
                        K.revolve([(.055, 1.0), (.045, 1.06), (.003, 1.22)], "edge", 5) if (k, j) == (0, 0) else K.spike((k * .32, j * .32, 1.0), (k * .32, j * .32, 1.2), .05, "edge", n=5, steps=2)
            for M in radial(8, 22.5):
                with K.at(M):
                    blade(K, [(1.10, 1.38), (1.10, 1.02), (.98, .74), (.86, .50)], [(1.08, 1.37), (.88, 1.06), (.78, .74), (.76, .50)], .17, "steel", "edge", n=6, eo=.3, taper=.4)
                    bolts(K, [(.93, .88)], .035, .08, plain=True)
        count("brazier")
        # rib A foot runs out into the base; side claw of the tower in front of it
        with K.at(T(1.92, -1.75, 0), rz(-38)):
            K.loft([[(x, y * w, z * h) for y, z in ((-1, 0), (-1, .5), (-.4, 1), (.4, 1), (1, .5), (1, 0))] for x, w, h in ((.45, .22, .60), (.95, .50, .46), (1.45, .62, .30))], "pale")
        with K.at(T(.98, -3.60, 0), rz(-19)):
            fo, fi = [(.10, 2.7), (.24, 1.95), (.50, 1.35), (.86, .92), (1.2, .58)], [(-.30, 2.6), (-.26, 1.6), (-.2, .9), (.0, .3), (.9, .02)]
            blade(K, fo, fi, .30, "works", "steel", n=8, eo=.18, taper=.2)
            spike_claw([(.60, .20, 1.10), (.92, .30, .84), (1.22, .24, .58), (1.55, .14, .30), (1.92, .006, .012)])

# ---- tower: cross-shaped shaft of dark works --------------------------------------------------------------------------------
TW = [(0, .40, -4.55, .80, -3.85, 1.95, -3.30, 1.50, -2.1), (1.3, .34, -4.32, .62, -3.68, 1.40, -3.30, 1.10, -2.1), (2.6, .30, -3.98, .50, -3.50, 1.05, -3.30, .92, -2.1), (4.45, .29, -3.72, .46, -3.42, .88, -3.30, .80, -2.0)]


def lerp_row(z):
    for a, b in zip(TW, TW[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return [p + (q - p) * t for p, q in zip(a, b)]


L = []
for z in (0, .65, 1.3, 1.95, 2.6, 3.5, 4.45):
    _, a, b, c, d, e, f, g, h = lerp_row(z)
    q = [(a, b), (c, d), (e, f), (g, h)]
    L.append([(x, y, z) for x, y in q] + [(-x, y, z) for x, y in q[::-1]])
K.loft(L, "works")
for mx in (1, -1):
    with K.at(scale(mx, 1, 1)):
        row = lambda z: lerp_row(z)
        edge = lambda i, z, o=0: V3((row(z)[1 + 2 * i] + o, row(z)[2 + 2 * i], z))
        zs = (1.2, 2.0, 2.8, 3.6, 4.4)
        # worn corner bars of the shaft
        K.sweep([tuple(edge(2, z)) for z in (.3, 1.2, 2.0, 2.8, 3.6, 4.4)], [(-.07, -.09), (.07, -.09), (.09, .0), (.0, .10), (-.09, .0)], "iron", up=(1, 0, 0))
        K.loft([[edge(2, z) + V3((.07, -.04, 0)), edge(2, z) + V3((.15, 0, 0)), edge(2, z) + V3((.07, .04, 0))] for z in (.3, 1.2, 2.0, 2.8, 3.6, 4.35)], "steel")
        K.sweep([tuple(edge(0, z)) for z in zs], [(-.05, -.06), (.05, -.06), (.05, .06), (-.05, .06)], "iron", up=(1, 0, 0))
        # pipes and boxes in the notch between prow and fin
        for off, r_, m in ((.10, .055, "steel"), (.24, .04, "rust"), (.36, .05, "iron")):
            K.tube([edge(1, z, off) + V3((0, -.02 + .03 * sin(z * 5 + off * 20), 0)) for z in zs], r_, m, 6, 12)
        for j, z in enumerate((1.55, 1.95, 2.35, 2.72, 3.10, 3.48, 3.86, 4.18)):
            p = edge(1, z, .20)
            K.box((p.x + (.08 if j % 2 else -.04), p.y - .02, z), (.26 if j % 2 else .18, .16, .16 if j % 3 else .24), ("iron", "steel", "black", "iron")[j % 4], .02)
            if j % 3 == 1:
                K.cyl((p.x, p.y - .02, z), (p.x, p.y - .14, z), .075, "steel", n=8)
            if j in (2, 5):
                K.box((p.x + .03, p.y - .10, z + .02), (.09, .06, .07), "violet", 0)
        # works on the flank behind the fin
        for j, z in enumerate((3.55, 3.82, 4.10, 4.32)):
            x = row(z)[7] + .03
            K.box((x, -2.62 - .10 * (j % 2), z), (.16, .55 if j % 2 else .34, .15), ("iron", "steel", "iron", "rust")[j], .02)
        for y in (-3.02, -2.86, -2.30):
            K.tube([(row(z)[7] + .05, y, z) for z in (3.2, 3.8, 4.42)], .05, "iron" if y < -2.9 else "steel", 6, 4)
# two barbed plates on the prow
for y, z, k in ((-3.86, 3.52, .95), (-4.16, 2.12, .95)):
    with K.at(T(0, y, z), rz(-90), scale(k)):
        blade(K, [(.50, .56), (.40, .16), (.46, -.18), (.56, -.44)], [(.48, .55), (-.12, .34), (-.14, -.20), (.54, -.43)], .20, "steel", "edge", n=8, eo=.26, taper=.4)
        bolts(K, [(.12, .16), (.13, -.10)], .055, .10, plain=True)
# foot of the prow with its red grille
K.loft([[(a, b, z), (c, d, z), (c, -3.5, z), (-c, -3.5, z), (-c, d, z), (-a, b, z)] for z, a, b, c, d in ((0, .34, -5.22, 1.02, -4.02), (.22, .35, -5.20, 1.02, -4.02), (.30, .32, -5.10, .96, -4.0), (1.18, .30, -4.55, .72, -3.86), (1.36, .33, -4.52, .74, -3.84), (1.48, .28, -4.38, .64, -3.8))], "pale")
with K.at(wall((0, -5.10, .30), (0, -4.55, 1.18), (0, -1, 0))):
    frame(K, rect(.42, .74), .09, .10, "pale")
    K.box((0, 0, .0), (.42, .74, .03), "black", 0)
    for i in range(6):
        K.box((0, (i - 2.5) * .12, .04), (.42, .065, .07), "rust", 0)
for s in (1, -1):
    with K.at(scale(s, 1, 1), wall((.64, -4.55, .30), (.51, -4.205, 1.18), (1, -.6, 0))):
        frame(K, [(-.30, -.32), (.36, -.32), (.22, .30), (-.30, .30)], .08, .09, "pale")
        K.prism([(-.30, -.32), (.36, -.32), (.22, .30), (-.30, .30)], -.02, .015, "black", 0)
        for i in range(5):
            K.box((-.01, (i - 2) * .12, .035), (.54, .065, .06), "rust", 0)
count("tower")

# ---- head: skull mask that looks back over the roof, beak to the front -------------------------------------------------------
parts = [("ball", (0, -2.52, 5.22), (.80, .92, .86)), ("ball", (0, -2.95, 5.25), (.82, .55, .82))]
for m in (-1, 1):
    parts += [("limb", [(m * .80, -3.10, 5.08), (m * .70, -2.35, 4.98), (m * .40, -1.76, 4.84), (0, -1.50, 4.64)], [.09, .10, .10, .09]), ("ball", (0, -2.2, 5.05), (.62, .72, .62)),
              ("limb", [(m * .82, -3.12, 4.56), (m * .76, -2.35, 4.44), (m * .47, -1.74, 4.30), (0, -1.52, 4.22)], [.17, .16, .15, .13]),
              ("limb", [(m * .82, -3.15, 4.44), (m * .74, -2.45, 4.36)], [.13, .12]), ("limb", [(m * .82, -3.15, 4.85), (m * .76, -2.85, 4.80)], [.14, .08])]
K.organic(parts, "pale", voxel=.042, tris=3800, smooth=4)
JW = [(-1.62, 4.36, .60), (-1.52, 4.18, .68), (-1.42, 4.00, .63), (-1.28, 3.84, .58), (-1.08, 3.72, .58), (-.82, 3.62, .62), (-.50, 3.54, .48)]


def jaw(s, x, d=0.0):
    i = min(int(max(s, 0)), 5)
    a, b = V3(JW[i]), V3(JW[i + 1])
    p = a.lerp(b, s - i)
    return V3((x, p.x - .80 * abs(x) ** 1.8 + d * .75, p.y + d * .62)), p.z


U = (-1, -.75, -.45, -.15, .15, .45, .75, 1)
K.loft([[jaw(i, u * JW[i][2])[0] for u in U] + [jaw(i, u * JW[i][2] * .94, -.16)[0] for u in U[::-1]] for i in range(7)], "pale")
for x in (-.38, -.19, 0, .19, .38):
    K.tube([jaw(.9 + abs(x), x, .0)[0], jaw(2.8, x * .92, .004)[0], jaw(4.8 - abs(x), x * .98, .0)[0]], [.012, .034, .014], "black", 6, 8)
for x in (-.475, -.285, -.095, .095, .285, .475):
    K.tube([jaw(1.0, x, -.01)[0], jaw(2.8, x * .92, .012)[0], jaw(4.9, x * .98, -.01)[0]], [.02, .055, .02], "pale", 6, 8)
for m in (-1, 1):                                               # slit eyes
    K.tube([(m * .03, -1.62, 4.43), (m * .30, -1.68, 4.57), (m * .56, -1.95, 4.68), (m * .72, -2.40, 4.71)], [.05, .125, .115, .03], "black", 8, 10)
# front block with side grilles, beak with the big one
for m in (-1, 1):
    with K.at(scale(m, 1, 1)):
        K.loft([[(x0, -3.42, z), (x1, -3.38, z), (x1 + .02, -3.0, z), (x0, -2.9, z)] for z, x0, x1 in ((4.28, .20, .90), (4.42, .20, .95), (5.10, .20, .94), (5.55, .20, .80), (5.90, .20, .52))], "pale")
        with K.at(T(.62, -3.405, 4.95), rx(90)):
            p = [(-.13, -.40), (.15, -.40), (.15, .12), (.0, .42), (-.13, .34)]
            frame(K, p, .07, .09, "pale")
            K.prism(p, -.03, .02, "black", 0)
            for i in range(7):
                K.box((.01, -.34 + i * .10, .035), (.27, .05, .06), "rust", 0)
bk = [(-3.10, .46, 4.30), (-3.55, .40, 4.50), (-3.78, .33, 4.92), (-3.98, .30, 5.28), (-4.28, .275, 5.60), (-4.66, .25, 5.78)]
K.loft([[(-w, y, z), (w, y, z), (w, y, 6.03), (w * .6, y, 6.12), (-w * .6, y, 6.12), (-w, y, 6.03)] for y, w, z in bk], "pale")
g = [(y - .025, w, z) for y, w, z in bk[1:5]]
for i in range(9):                                              # ribbed grille wrapped round the underside of the beak
    t = .10 + i * .095
    c = spline(g, t)
    d = (spline(g, min(t + .03, 1)) - spline(g, t - .03)).normalized()
    n_ = V3((0, d.z, -d.x)); n_ = -n_ if n_.y > 0 else n_
    with K.at(T(0, c.x, c.z)):
        K.box(tuple(n_ * .005), (2 * c.y - .13, .09, .055), "rust", 0, rx(degrees(atan2(d.z, d.x))))
for m in (-1, 1):
    with K.at(scale(m, 1, 1)):                                  # side of the beak: sunk triangle of slats in a rim
        p = [(-3.52, 4.86), (-3.52, 5.72), (-4.18, 5.72), (-3.90, 5.34), (-3.72, 4.98)]
        X = lambda y: .40 + (y + 3.55) * .165
        F = lambda u, v: V3((X(u), u, v))
        rim_on(K, F, p, .075, .06, "pale", flip=1, step=1)
        pane(K, F, p, .012, "black", flip=1, step=1)
        for i in range(7):
            z = 5.02 + i * .10
            y1 = -3.72 - .40 * max(min((z - 4.98) / .74, 1), 0) ** .9
            K.box((X((y1 - 3.56) / 2) + .012, (y1 - 3.56) / 2, z), (.045, abs(y1 + 3.56) - .06, .05), "rust", 0, rz(9.4))
        # the tall horn
        with K.at(T(0, -3.30, 0)):
            blade(K, [(.72, 8.80), (.95, 7.90), (1.13, 7.05), (1.10, 6.45), (.98, 6.22)], [(.71, 8.78), (.76, 7.85), (.70, 7.05), (.55, 6.72), (.64, 6.42)], .28, n=16, eo=.36, taper=.6)
            blade(K, [(1.02, 6.62), (.84, 6.22), (.74, 5.86), (.92, 5.60)], [(.60, 6.52), (.46, 6.22), (.44, 5.80), (.56, 5.30)], .30, "steel", "edge", n=7, eo=.2, taper=.4)
            blade(K, [(1.18, 5.84), (1.10, 5.58), (.92, 5.12)], [(1.16, 5.83), (.86, 5.70), (.74, 5.34)], .32, "steel", "edge", n=6, eo=.28)
            bolts(K, [(.80, 6.66), (.68, 6.14)], .075, .15, plain=True)
count("head")


# ---- porch at the back ---------------------------------------------------------------------------------------------------------
def hood(t, s, d=0.0):
    q = abs(s)
    ya, za = 3.10 + 1.92 * t, 2.42 - .26 * t - d * 1.8
    yb = 3.60 + .72 * t
    g = (1 - q) ** 1.25
    return V3((math.copysign((1.30 - d * .8) * q ** .92, s), yb + (ya - yb) * g, max(za * (1 - q) ** (1.05 + .12 * t), 0)))


S = [-1 + i / 7 for i in range(15)]
K.loft([[hood(i / 4, s) for s in S] + [hood(i / 4 * .97, s, .12) for s in S[::-1]] for i in range(5)], "plum")
for sg in (-1, 1):
    f = lambda u, v, sg=sg: hood(u, sg * (1 - v))
    tr = [(.18, .20), (.86, .30), (.86, .88), (.14, .80)]
    patch(K, f, tr, .08, "pale", 4, 5, .06, flip=sg)
    rim_on(K, f, tr, .06, .11, "iron", flip=sg, step=2)
    K.tube([hood(1, sg * (1 - v), -.02) for v in (0, .2, .4, .6, .8, 1)], [.13, .10, .095, .095, .10, .12], "bright", 6, 9)
    K.tube([hood(.95, sg * (1 - v), .09) for v in (0, .2, .4, .6, .8, 1)], .055, "iron", 5, 7)
K.sweep([(0, 3.05 + .4 * i, 2.44 - .054 * i) for i in range(6)], [(-.12, -.10), (-.12, .08), (-.06, .16), (.06, .16), (.12, .08), (.12, -.10)], "iron")
for i in range(11):
    x = (i - 5) * .21
    h = max(1.86 * (1 - min(abs(x) / 1.17, .97)) ** 1.05, .10)
    K.cyl((x, 3.95, 0), (x, 3.95 + .30 * h, h), .105, "rust", n=6, bevel=.01)
with K.at(T(0, 4.86, 2.18), rz(90)):
    blade(K, [(-.02, 1.86), (.20, 1.22), (.30, .66), (.16, .30), (.10, -.06)], [(-.03, 1.85), (-.02, 1.20), (-.10, .72), (-.10, .40), (-.30, .02)], .22, n=11, eo=.36, taper=.6)
    blade(K, [(-.32, .84), (-.10, .70), (.06, .50)], [(-.31, .83), (-.14, .52), (.04, .36)], .15, "steel", "edge", n=4)
    blade(K, [(.38, .42), (.36, .06), (.12, -.34)], [(.36, .41), (.12, .16), (-.10, -.08)], .28, "steel", "edge", n=6, eo=.3)
    bolts(K, [(.13, .62), (.10, .02)], .055, .115, plain=True)
count("porch")
K.finish(tris=(2000, 45000))
