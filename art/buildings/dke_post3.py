"""Dark Eldar tower, tier 3: a leaner and bolder base for the listening post 3 (four splinter cannons) and the dark lance."""
from kit import *
from common_dark_eldar import *
from dke_post import post_materials, helm_two_faced, _slab_yz, blade_yz

V3 = Vector


def materials3(K):
    post_materials(K)
    bold(K, plum=(50, 45, 80))
    K.mat("plum", (50, 45, 80), low=(33, 30, 54), high=(136, 130, 166), rough=.34, metal=.1, scale=1, dirt=.8, wear=.8)
    K.mat("blade", (126, 122, 135), low=(88, 85, 96), high=(200, 200, 208), rough=.36, metal=.2, bump=.25, scale=1.2, wear=0, grain=(1.6, 1.6, .3), extra=fader(("z", 3.2, 6.0), low=.62))
    K.mat("edge", (212, 212, 220), low=(190, 190, 199), rough=.28, metal=.15, bump=.1, scale=1, wear=0, dirt=.3)
    K.mat("iron", (70, 67, 73), low=(46, 44, 49), high=(182, 179, 188), rough=.46, metal=.15, scale=1.2, wear=1)
    K.mat("crimson", (114, 35, 35), low=(72, 23, 25), high=(212, 146, 138), rough=.38, metal=.1, scale=1.6, wear=1)
    K.mat("maroon", (92, 37, 36), low=(56, 24, 24), high=(176, 104, 98), rough=.45, metal=.1, scale=1.6, wear=1)
    K.mat("bark", (66, 54, 51), low=(42, 34, 33), high=(148, 128, 122), rough=.5, metal=.1, scale=1.6, wear=1)


def count(K, name, t=[0]):
    n = sum(len(f.verts) - 2 for f in K.bm.faces)
    print("NEW part", name, n - t[0])
    t[0] = n


def hose(K, P, r, mat="black", n=7, rings=15):
    """Corrugated hose along a curve."""
    L, m = [], rings * 2
    u = None
    for i in range(m + 1):
        c = spline(P, i / m)
        d = (spline(P, min(i / m + .01, 1)) - spline(P, max(i / m - .01, 0))).normalized()
        u = (V3((0, 0, 1)) if u is None else u)
        u = (u - d * u.dot(d)).normalized()
        w, k = d.cross(u), r * (1.0 if i % 2 else .76)
        L.append([c + (u * cos(2 * pi * j / n) + w * sin(2 * pi * j / n)) * k for j in range(n)])
    K.loft(L, mat)


def base3(K, slats=9):
    """Everything that stands still: plinth, fins, stem, neck of light, beam, pods, blades, helm."""
    c = cos(radians(22.5))
    R = 1.88
    # ---- plinth
    K.revolve([(R, 0), (R * 1.02, .06), (R, .14), (R * .85, .54), (R * .81, .60), (R * .55, .62), (.9, .62)], "pale", 8, start=0)
    for k in range(8):
        with K.at(rz(22.5 + 45 * k)):
            with K.at(wall((0, -R * c, .14), (0, -R * .85 * c, .54), (0, -1, 0))):
                w, h = 1.10, .22
                frame(K, rect(w + .06, h + .06), .09, .09, "pale")
                K.box((0, 0, 0), (w, h, .03), "black", 0)
                for i in range(slats):
                    K.box(((i + .5) * w / slats - w / 2, 0, .02), (w / slats * .62, h * .92, .045), "rust", 0)
            a, b = R * .79 * c, 1.02 * c
            tw = lambda r: r * math.tan(radians(22.5))
            K.prism([(-tw(a) + .08, -a), (tw(a) - .08, -a), (tw(b) - .08, -b), (-tw(b) + .08, -b)], .55, .675, "pale", .035)
            K.prism([(-.24, -a + .10), (.24, -a + .10), (.15, -b - .10), (-.15, -b - .10)], .60, .725, "pale", .025)
    count(K, "plinth")
    # ---- stem
    K.revolve([(1.10, .58), (1.08, .70, "iron"), (.98, .76, "iron"), (.92, .86), (.80, 1.14), (.72, 1.44), (.70, 1.68), (.78, 1.78, "iron"), (.90, 1.84, "iron")], "plum", 20)
    for k in range(4):
        with K.at(rz(90 * k)):
            S = lambda u, v: V3((sin(u) * (.70 + .25 * (1 - v) ** 1.9), -cos(u) * (.70 + .25 * (1 - v) ** 1.9), .82 + .88 * v))
            patch(K, S, ((-.34, .05), (.34, .05), (.36, .95), (-.36, .95)), .06, "plum", 3, 4, .05)
            patch(K, S, ((-.12, .28), (.12, .28), (.03, .82), (-.03, .82)), .05, "steel", 1, 3, .02, lift=.045)
    # ---- four fins: dark arm with a bright back, broad pale claw
    for k in range(4):
        with K.at(rz(45 + 90 * k)):
            fo, fi = [(.66, 1.98), (.88, 1.50), (1.20, 1.10), (1.66, .92), (2.34, .88), (2.62, .74)], [(.52, 1.50), (.62, 1.10), (.88, .62), (1.44, .18), (2.06, .08), (2.52, .04)]
            blade(K, fo, fi, .30, "iron", "iron", n=11, eo=.15, taper=.2)
            a, b = between(fo, fi, .36, .72, .20, .74)
            blade(K, a, b, .36, "black", "black", n=6, taper=.1)
            K.loft([[(x, y * w, z * h) for y, z in ((-1, 0), (-1, .10), (-.30, .90), (0, 1), (.30, .90), (1, .10), (1, 0))] for x, w, h in ((1.86, .19, .80), (2.30, .235, .94), (2.70, .19, .66), (3.20, .115, .34), (3.82, .008, .014))], "pale")
            K.loft([[(x, -.035, z - .05), (x, 0, z + .07), (x, .035, z - .05)] for x, z in ((1.98, .86), (2.30, .93), (2.70, .65), (3.20, .33), (3.78, .03))], "edge")
            bolts(K, [(1.10, .84), (1.60, .56)], .05, .17, plain=True)
    count(K, "stem and fins")
    # ---- everything above is tier 2 grown by a tenth
    with K.at(scale(1.1)):
        K.revolve([(.76, 2.66), (.72, 2.82), (.60, 3.06), (.67, 3.12), (.67, 3.22)], "black", 14)
        for M in radial(14):
            with K.at(M):
                K.tube([(.735, 0, 2.76), (.625, 0, 3.05)], [.072, .058], "violet", 6, 1)
                K.tube([(.775, 0, 2.79), (.66, 0, 3.03)], [.045, .036], "core", 5, 1)
        for M in radial(14, 180 / 14):
            with K.at(M):
                K.tube([(.765, 0, 2.70), (.635, 0, 3.10)], .05, "iron", 5, 1)
        for s in (0, 180):
            with K.at(rz(s)):
                sec = lambda x, d, z0, z1: [(x, -d, z0 + .10), (x, -d, z1 - .12), (x, -d * .65, z1), (x, d * .65, z1), (x, d, z1 - .12), (x, d, z0 + .10), (x, d * .6, z0), (x, -d * .6, z0)]
                K.loft([sec(-.05, .56, 3.02, 3.78), sec(.50, .52, 3.02, 3.76), sec(.56, .46, 3.06, 3.70), sec(1.16, .28, 3.12, 3.62)], "iron")
                for y in (-1, 1):
                    K.tube([(.42, y * .53, 3.24), (1.20, y * .30, 3.30)], .075, "rust", 6, 1)
                    K.tube([(.55, y * .42, 3.68), (1.20, y * .20, 3.62)], .055, "steel", 5, 1)
                for x in (.68, .88, 1.08):
                    d = .52 - (x - .5) * .30
                    K.loft([[(x + e, -d - .04, 3.22), (x + e, -d - .04, 3.64), (x + e, -d * .6, 3.80 - (x - .5) * .16), (x + e, d * .6, 3.80 - (x - .5) * .16), (x + e, d + .04, 3.64), (x + e, d + .04, 3.22)] for e in (-.045, .045)], "steel")
        count(K, "neck and beam")
    with K.at(T(0, 0, .51), scale(1.1, 1.1, .98)):
        helm_two_faced(K, 2600, slit=True)
    count(K, "helm")
    for s in (0, 180):
        with K.at(rz(s)):
            with K.at(T(1.45, 0, 0)):                           # pod with its crown and crystal
                K.revolve([(.012, 2.72), (.13, 2.92), (.25, 3.25), (.30, 3.66), (.31, 3.92), (.40, 4.02), (.41, 4.12), (.34, 4.20), (.22, 4.20), (.20, 4.10, "black"), (.02, 4.09, "black")], "crimson", 10)
                K.ring((0, 0, 3.84), .325, .035, "steel", n=10, ns=5)
                for M in radial(6, 30):
                    with K.at(M):
                        blade(K, [(.37, 4.12), (.42, 4.25), (.47, 4.42)], [(.24, 4.10), (.32, 4.26), (.468, 4.425)], .14, "crimson", "crimson", n=3)
                K.revolve([(.13, 4.05), (.20, 4.22), (.19, 4.38), (.06, 4.66), (.005, 4.78)], "pale", 6)
            arm3(K)
    count(K, "pods and blades")


def arm3(K):
    """Shield on the pod and the two great blades, as wide and high as the old ones."""
    slab(K, [(1.56, 4.24), (2.10, 4.20), (2.40, 4.02), (2.24, 3.46), (2.02, 3.10), (1.86, 3.12), (1.56, 3.48)], .30, "steel", .06)
    slab(K, [(1.62, 4.10), (2.04, 4.08), (2.18, 3.94), (2.06, 3.50), (1.96, 3.32), (1.66, 3.58)], .38, "plum", .03)
    uo, ui = [(1.16, 7.41), (2.02, 6.56), (2.50, 5.60), (2.68, 4.72), (2.60, 4.00)], [(1.15, 7.39), (1.62, 6.46), (1.86, 5.56), (1.88, 4.76), (1.80, 3.96)]
    lo, li = [(3.28, 6.21), (3.43, 5.36), (3.33, 4.46), (2.96, 3.66), (2.22, 3.04)], [(3.27, 6.19), (3.06, 5.20), (2.68, 4.52), (2.26, 4.10), (1.98, 3.46)]
    blade(K, uo, ui, .34, n=16, eo=.38, ei=.16, taper=.7)
    with K.at(T(0, -.07, 0)):
        blade(K, lo, li, .42, n=16, eo=.40, ei=.14, taper=.7)
    P = lambda C, t, s: tuple(spline([(x, z, 0) for x, z in C[0]], t).lerp(spline([(x, z, 0) for x, z in C[1]], t), s))[:2]
    bolts(K, [P((uo, ui), .84, .60), P((uo, ui), .62, .64)], .075, .155, plain=True)
    bolts(K, [P((lo, li), .55, .60), P((lo, li), .84, .50)], .07, .21, plain=True)


def collar3(K):
    """The turning collar with vents, gun mounts at the sides, power pack and hoses behind."""
    K.revolve([(.86, 1.74, "black"), (1.02, 1.80, "black"), (1.26, 2.02, "night"), (1.29, 2.46, "night"), (1.34, 2.50, "iron"), (1.34, 2.60, "iron"), (1.28, 2.64), (.88, 2.94), (.72, 3.00)], "plum", 8, start=22.5)
    K.revolve([(1.33, 2.49), (1.375, 2.55), (1.33, 2.61), (1.28, 2.55), (1.33, 2.49)], "steel", 8, start=22.5, caps=False)
    c = cos(radians(22.5))
    for k in range(8):
        with K.at(rz(45 * k)):
            if k in (0, 1, 7):
                with K.at(wall((0, -1.26 * c, 2.04), (0, -1.29 * c, 2.44), (0, -1, 0))):
                    h = [(-.33, -.15), (.33, -.15), (.43, 0), (.33, .15), (-.33, .15), (-.43, 0)]
                    frame(K, h, .08, .09, "steel")
                    K.prism(h, -.03, .015, "black", 0)
                    for i in range(3):
                        K.box((0, (i - 1) * .085, .03), (.62 if i != 1 else .74, .055, .05), "rust", 0)
            with K.at(wall((0, -1.27 * c, 2.66), (0, -.88 * c, 2.93), (0, -1, 0))):
                K.prism([(-.42, -.17), (.42, -.17), (.29, .17), (-.29, .17)], -.03, .05, "plum", .02)
    for m in (-1, 1):
        with K.at(scale(m, 1, 1)):                              # mount: wedge with a red vent looking forwards
            sec = lambda x, y0, y1, z0, z1: [(x, y0, z0), (x, y1, z0), (x, y1, z1 - .06), (x, y1 - .08, z1), (x, y0 + .08, z1), (x, y0, z1 - .06)]
            K.loft([sec(1.05, -.55, .70, 1.86, 2.68), sec(1.26, -.50, .66, 1.90, 2.66), sec(1.56, -.24, .52, 2.02, 2.52)], "iron")
            with K.at(wall((1.41, -.375, 2.02), (1.41, -.375, 2.48), (.65, -.75, 0))):
                frame(K, rect(.28, .32), .07, .07, "steel")
                K.box((0, 0, .0), (.28, .32, .04), "black", 0)
                for i in range(3):
                    K.box((0, (i - 1) * .10, .03), (.26, .06, .05), "rust", 0)
            K.box((1.62, .10, 2.27), (.36, .34, .26), "plum", .04)
            hose(K, [(.62, 1.34, 2.46), (1.10, 1.58, 2.46), (1.60, 1.22, 2.42), (1.84, .62, 2.44), (1.86, .26, 2.44)], .095)
            hose(K, [(.62, 1.34, 2.16), (1.04, 1.52, 2.14), (1.52, 1.14, 2.08), (1.78, .58, 2.12), (1.82, .24, 2.16)], .095)
            # tank with its red neck
            with K.at(aim((.48, 1.50, 2.36), (.50, 2.4, 2.26))):
                K.revolve([(.24, 0), (.25, .14), (.21, .22), (.23, .25), (.14, .36), (.08, .38)], "pale", 10)
                K.cyl((0, 0, .34), (0, 0, .50), .085, "rust", n=8)
            K.tube([(.50, 1.98, 2.30), (.46, 2.10, 2.24), (.18, 2.10, 2.24)], .05, "black", 5, 4)
    K.loft([[(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)] for x, y, z0, z1 in ((.78, 1.0, 1.98, 2.80), (.80, 1.36, 2.02, 2.70), (.70, 1.56, 2.10, 2.58))], "steel")
    for x in (-.42, .42):
        with K.at(T(x, 1.17, 2.75), rx(-15.5)):
            K.box((0, 0, .0), (.46, .26, .09), "black", 0)
            K.box((-.08, 0, .04), (.16, .16, .08), "iron", .02)
            K.box((.13, 0, .04), (.10, .16, .06), "rust", 0)
    for x in (-.14, 0, .14):                                    # plum fins
        _slab_yz(K, [(1.45, 2.20), (2.20, 2.20), (2.28, 2.30), (2.28, 2.46), (2.10, 2.52), (1.45, 2.60)], x - .045, x + .045, "plum", .02)
    count(K, "collar")


def cannon3(K):
    """Splinter cannon along -y, axis at z 0, thorns up; y .42 .. -2.62."""
    side = lambda P, x0, x1, mat, bev: _slab_yz(K, P, x0, x1, mat, bev)
    side([(.44, .06), (.40, .30), (.22, .30), (.10, .16), (-.12, .13), (-.12, -.12), (.08, -.17), (.30, -.12)], -.12, .12, "crimson", .04)
    K.ball((0, .04, .13), (.155, .17, .10), "lav", 8, 6)
    side([(.0, .14), (-.18, .23), (-1.02, .20), (-1.22, .04), (-1.12, -.17), (-.30, -.17), (.0, -.11)], -.15, .15, "crimson", .05)
    side([(-.28, .11), (-.92, .09), (-1.00, -.02), (-.90, -.10), (-.34, -.08)], -.185, .185, "crimson", .03)
    side([(-.40, .05), (-.76, .04), (-.80, -.03), (-.42, -.03)], -.20, .20, "black", 0)
    K.cyl((0, -1.08, 0), (0, -2.40, 0), .118, "crimson", n=8)
    for i in range(7):
        y = -1.24 - i * .165
        K.cyl((0, y, 0), (0, y - .115, 0), .140, "crimson", n=8, bevel=.015)
        with K.at(rz(90)):
            blade(K, [(y + .03, .09), (y - .02, .18), (y - .075, .29)], [(y - .12, .09), (y - .10, .18), (y - .076, .289)], .11, "crimson", "crimson", n=2, eo=.35)
    K.box((0, -1.14, .02), (.33, .10, .40), "steel", .03)
    with K.at(aim((0, -2.38, 0), (0, -3, 0))):
        K.revolve([(.15, 0), (.15, .07), (.085, .10), (.085, .24, "pale"), (.05, .25, "pale"), (.045, .10, "black"), (.004, .09, "black")], "crimson", 8)


def lance(K):
    """Dark lance along -y, axis at z 0; y .56 .. -3.18."""
    side = lambda P, x0, x1, mat, bev: _slab_yz(K, P, x0, x1, mat, bev)
    side([(.56, -.04), (.52, .20), (.30, .32), (-.10, .30), (-.40, .18), (-.52, .02), (-.46, -.16), (-.10, -.19), (.18, -.24), (.36, -.32), (.42, -.14)], -.12, .12, "maroon", .05)
    side([(.34, .12), (-.06, .16), (-.34, .06), (-.20, -.08), (.16, -.12)], -.165, .165, "maroon", .04)
    side([(.24, .30), (.20, .42), (-.18, .42), (-.24, .28)], -.09, .09, "maroon", .03)
    side([(-.36, .13), (-.62, .20), (-.90, .13), (-.98, -.02), (-.86, -.16), (-.50, -.20), (-.34, -.10)], -.135, .135, "maroon", .05)
    side([(-.52, .07), (-.80, .05), (-.80, -.05), (-.54, -.07)], -.16, .16, "black", 0)
    blade_yz(K, [(-.80, -.08), (-1.20, -.10), (-1.78, -.12)], [(-.76, -.24), (-1.20, -.23), (-1.77, -.13)], .15, "crimson", "edge", 5)
    K.cyl((0, -.90, 0), (0, -2.80, 0), .085, "bark", n=8)
    for i in range(8):
        y = -1.06 - i * .205
        K.cyl((0, y + .02, 0), (0, y - .06, 0), .115, "bark", n=8, bevel=.02)
        with K.at(rz(90)):
            blade(K, [(y + .06, .06), (y + .0, .15), (y - .07, .27)], [(y - .10, .06), (y - .085, .15), (y - .071, .269)], .10, "bark", "bark", n=2, eo=.35)
    K.loft([[(x * w, y, z * h) for x, z in ((-1, -.6), (-.5, -1), (.5, -1), (1, -.6), (1, .6), (.5, 1), (-.5, 1), (-1, .6))] for y, w, h in ((-2.66, .09, .09), (-2.74, .118, .112), (-3.08, .135, .13), (-3.10, .135, .13))], "bark")
    side([(-3.05, -.12), (-3.10, -.12), (-3.18, .13), (-3.05, .13)], -.125, .125, "bark", 0)
    K.ball((0, -3.09, -.02), (.06, .07, .06), "core", 6, 4)
