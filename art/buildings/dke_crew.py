"""Crew of the dais: armoured figures from tubes, plates and blades. Local frame of every figure: feet at z 0, facing -y."""
from kit import *
from common_dark_eldar import *

V = Vector
FLESH = []                                                       # limbs waiting to be grown together by grow()


def limb(P, R_):
    FLESH.append(("limb", [V(p) for p in P], R_))


def blob(c, r_):
    FLESH.append(("ball", V(c), r_))


def grow(K, mat, tris, voxel=.024):
    """Everything collected so far becomes one skin."""
    K.organic(list(FLESH), mat, voxel=voxel, tris=tris, smooth=3)
    FLESH.clear()




def rows(K, R_, mat, n=10, p=.85):
    """Upright body through rows (z, rx, ry, cy)."""
    K.loft([[(rx_ * spow(cos(2 * pi * i / n), p), cy + ry_ * spow(sin(2 * pi * i / n), p), z) for i in range(n)] for z, rx_, ry_, cy in R_], mat)


def ridge(K, P, f, w, h, mat):
    """Knife ridge along points P, standing h towards f, w wide."""
    f = V(f).normalized()
    L = []
    for i, p in enumerate(P):
        p = V(p)
        d = (V(P[min(i + 1, len(P) - 1)]) - V(P[max(i - 1, 0)])).normalized()
        o = d.cross(f).normalized()
        k = (.25 if i in (0, len(P) - 1) else 1)
        L.append([p + o * w * k, p + f * h * (k if i else .7), p - o * w * k])
    K.loft(L, mat)


def leg(K, hip, knee, ankle, toe, s, m, trim, n=7):
    hip, knee, ankle, toe = V(hip), V(knee), V(ankle), V(toe)
    f = toe - ankle; f.z = 0; f.normalize()
    limb([hip, hip.lerp(knee, .4) + f * .025 * s, knee + V((0, 0, .06 * s)), knee], [.118 * s, .122 * s, .085 * s, .074 * s])
    limb([knee, knee.lerp(ankle, .35) - f * .045 * s, knee.lerp(ankle, .75) - f * .01 * s, ankle], [.076 * s, .092 * s, .060 * s, .052 * s])
    ridge(K, [hip.lerp(knee, .15) + f * .075 * s, hip.lerp(knee, .5) + f * .10 * s, hip.lerp(knee, .92) + f * .065 * s], f, .07 * s, .05 * s, m)
    ridge(K, [knee + V((0, 0, .15 * s)) + f * .09 * s, knee + f * .075 * s, knee.lerp(ankle, .5) + f * .05 * s, ankle + f * .05 * s], f, .075 * s, .075 * s, trim)
    K.tube([ankle - f * .07 * s, ankle.lerp(toe, .5) + V((0, 0, .01)), toe], [.058 * s, .062 * s, .018 * s], m, 6, 3, flat=1.0)
    limb([ankle + V((0, 0, .05 * s)), ankle - V((0, 0, ankle.z * .6)) + f * .02], [.058 * s, .058 * s])


def arm(K, sh, el, wr, s, m, trim, thorns=2):
    sh, el, wr = V(sh), V(el), V(wr)
    limb([sh, sh.lerp(el, .45), el], [.092 * s, .082 * s, .055 * s])
    limb([el, el.lerp(wr, .32), wr], [.058 * s, .072 * s, .042 * s])
    d = (wr - el).normalized()
    b = (el - (sh + wr) / 2).normalized()
    ridge(K, [el - d * .06 * s + b * .03 * s, el.lerp(wr, .35) + b * .045 * s, el.lerp(wr, .9) + b * .025 * s], b, .045 * s, .05 * s, trim)
    for i in range(thorns):
        q = el.lerp(wr, .05 + .28 * i)
        K.spike(q + b * .04 * s, q + b * .17 * s - d * .10 * s, .024 * s, trim, n=4, steps=2)
    K.tube([wr, wr + d * .05 * s, wr + d * .11 * s], [.040 * s, .050 * s, .026 * s], trim if thorns else m, 6, 2)


def pad(K, sd, x0, x1, z, r, m, trim, thorns=3, lift=.0, y=0.0):
    """Shoulder guard on the side sd: arched plate that runs out to a point, thorns along its crest."""
    L = []
    for t, k, dz in ((0, .55, .0), (.45, 1.0, .02 + lift * .3), (.8, .78, -.01 + lift * .7), (1.0, .18, -.05 + lift)):
        x = x0 + (x1 - x0) * t
        A = [(sd * x, y + r * k * sin(radians(a)), z + dz + r * .75 * k * cos(radians(a))) for a in (-95, -50, 0, 50, 95)]
        L.append(A + [(p[0], y + (p[1] - y) * .86, p[2] - .035) for p in A[::-1]])
    K.loft(L, m)
    K.loft([[(sd * (x0 + (x1 - x0) * t), y - .02, z + r * .75 * k + dz - .01), (sd * (x0 + (x1 - x0) * t), y, z + r * .75 * k + dz + .03), (sd * (x0 + (x1 - x0) * t), y + .02, z + r * .75 * k + dz - .01)] for t, k, dz in ((0, .55, 0), (.45, 1, .02 + lift * .3), (.8, .78, -.01 + lift * .7), (1.0, .18, -.05 + lift))], trim)
    for i in range(thorns):
        a = (i - (thorns - 1) / 2) * 48
        p = V((sd * (x0 + (x1 - x0) * .66), y + r * .85 * sin(radians(a)), z + lift * .5 + r * .62 * cos(radians(a))))
        K.spike(p, p + V((sd * .11, .06 * sin(radians(a)), .10)), .026, trim, n=4, steps=2)


def torso(K, z, s, m, trim, belt, wide=1.0):
    """Waist at z, shoulders .42 s above it; ribbed plates that overlap downwards."""
    q = lambda *R_: [(z + a * s, b * s * wide, c * s, d * s) for a, b, c, d in R_]
    blob((0, 0, z - .06 * s), (.155 * s * wide, .12 * s, .13 * s))
    blob((0, .005, z + .08 * s), (.130 * s * wide, .10 * s, .16 * s))
    blob((0, .015 * s, z + .29 * s), (.200 * s * wide, .135 * s, .17 * s))
    limb([(-.19 * s, .02 * s, z + .37 * s), (0, .03 * s, z + .40 * s), (.19 * s, .02 * s, z + .37 * s)], [.085 * s, .085 * s, .085 * s])
    for i, (a, w) in enumerate(((.03, .125), (.10, .135), (.17, .152))):        # belly plates: chevrons
        K.loft([[(x * w * s * wide, (-(.105 + .010 * i) + .10 * abs(x) ** 2) * s, z + (a + k + .05 * abs(x)) * s) for x in (-1, -.5, 0, .5, 1)] + [(x * w * s * wide, (-(.07) + .10 * abs(x) ** 2) * s, z + (a + k + .05 * abs(x)) * s) for x in (1, .5, 0, -.5, -1)] for k in (0, .055)], trim if i == 1 else m)
    for sd in (-1, 1):                                          # breast plate, two halves
        K.loft([[(sd * x * s * wide, (y + .01) * s, z + zz * s) for x, y, zz in Q] for Q in (((.012, -.105, .22), (.17, -.045, .26), (.19, -.03, .36), (.05, -.08, .40)), ((.018, -.165, .25), (.12, -.135, .27), (.15, -.115, .35), (.05, -.13, .38)))], m)
    rows(K, q((-.13, .145, .115, 0), (-.04, .150, .120, 0)), belt, 10)
    K.box((0, -.125 * s, z - .085 * s), (.09 * s, .05 * s, .09 * s), trim, 0, ry(45))


def gunner(K, m="amethyst", trim="lilac", suit="suit"):
    """Trueborn gunner, 2.23 high with his crest, feet together under him: he walks round with his gun on a narrow deck.
    Hands on side grips at (+-.17, -.50, 1.18)."""
    leg(K, (-.085, .02, .98), (-.135, -.10, .55), (-.135, .03, .10), (-.17, -.17, .03), 1, m, trim)
    leg(K, (.085, .02, .98), (.13, -.08, .54), (.135, .05, .10), (.165, -.14, .03), 1, m, trim)
    torso(K, 1.02, 1, m, trim, "black")
    for sd in (-1, 1):
        arm(K, (sd * .22, .03, 1.38), (sd * .36, -.16, 1.11), (sd * .185, -.40, 1.17), 1, m, trim)
        pad(K, sd, .13, .50, 1.40, .16, m, trim, 3)
    grow(K, suit, 860)
    head_crest(K, 1.60)


def head_crest(K, z):
    K.tube([(0, .01, z - .20), (0, .0, z - .05)], [.06, .055], "black", 7, 1)
    K.loft([[(x * w, y0 + y * w, z + dz) for x, y in ((-1, .2), (-.55, -.9), (0, -1.25), (.55, -.9), (1, .2), (.6, 1), (-.6, 1))] for dz, w, y0 in ((-.12, .055, -.02), (-.02, .10, -.01), (.07, .115, .0), (.17, .095, .015), (.30, .050, .03), (.44, .006, .04))], ["amethyst", "amethyst", "bright", "bright", "bright"])
    for sd in (-1, 1):
        K.box((sd * .048, -.108, z + .035), (.06, .03, .022), "crimson", 0, rz(sd * 32) @ ry(sd * 20))
        with K.at(T(0, .05, z), rz(-sd * 12)):                  # feathered crest: one swept blade with barbs behind
            blade(K, [(sd * .24, .60), (sd * .29, .34), (sd * .22, .10), (sd * .10, -.02)], [(sd * .235, .59), (sd * .20, .34), (sd * .13, .14), (sd * .06, .04)], .035, "lilac", "bright", n=5, eo=.3)
            for i in range(2):
                h = .20 + .15 * i
                K.spike((sd * (.24 + .012 * i), 0, h), (sd * (.30 - .01 * i), .06, h + .10), .018, "lilac", n=4, steps=1)
    rows(K, [(z - .20, .15, .12, .02), (z - .13, .17, .14, .03), (z - .10, .15, .12, .03)], "amethyst", 9)


def lord(K):
    """Vect: 2.43 high with the horns, hands out before him."""
    m, t = "plum", "steel"
    s = 1.12
    for sd in (-1, 1):
        leg(K, (sd * .11, .0, 1.12), (sd * .27, -.05, .68), (sd * .43, .06, .14), (sd * .47, -.26, .04), 1.22, m, t, 8)
    torso(K, 1.16, 1.18, m, t, "iron", 1.08)
    rows(K, [(1.38, .10, .02, -.18), (1.52, .16, .035, -.17), (1.63, .06, .02, -.13)], "lav", 8)
    for sd in (-1, 1):
        arm(K, (sd * .27, .04, 1.56), (sd * .44, .10, 1.27), (sd * .36, -.27, 1.14), 1.22, m, t, 2)
        pad(K, sd, .13, .56, 1.60, .19, m, t, 2, .16)
        K.box((sd * .30, .0, 1.36), (.09, .10, .07), "lav", 0)
        K.spike((sd * .21, -.06, 1.63), (sd * .40, -.05, 1.90), .05, t, (sd * .05, 0, .02), 5, 3)
    grow(K, m, 1150, .027)
    # cloth of office, front and back, with a hem
    for y0, w, sg in ((-.16, .13, -1), (.16, .20, 1)):
        P = [(1.05, 0, 1), (.80, .03, 1.05), (.50, .02, 1.25), (.10, .10, 1.5)]
        K.loft([[(x * w * k, y0 + sg * (d + .018 * cos(x * 7)), z) for x in (-1, -.5, 0, .5, 1)] + [(x * w * k, y0 + sg * (d - .025 + .018 * cos(x * 7)), z) for x in (1, .5, 0, -.5, -1)] for z, d, k in P], "cloth")
        K.box((0, y0 + sg * .10, .10), (w * 3.0, .035, .05), "steel", 0)
    # head: pale face, banded tall helm, two great horns, long hair
    z = 1.86
    K.tube([(0, .02, z - .22), (0, .0, z - .06)], [.075, .065], "skin", 7, 1)
    K.loft([[(x * w, y0 + y * w, z + dz) for x, y in ((-1, .1), (-.6, -.9), (0, -1.2), (.6, -.9), (1, .1), (.6, 1), (-.6, 1))] for dz, w, y0 in ((-.14, .035, -.06), (-.07, .078, -.03), (.02, .098, -.01), (.08, .10, 0))], "face")
    for sd in (-1, 1):
        K.box((sd * .04, -.112, z + .015), (.045, .02, .018), "black", 0, rz(sd * 25))
    for i in range(6):
        k = 1 - .10 * i
        rows(K, [(z + .06 + i * .058, .098 * k, .108 * k, .015 + i * .012), (z + .105 + i * .058, .118 * k, .128 * k, .015 + i * .012), (z + .128 + i * .058, .098 * k, .108 * k, .015 + i * .012)], "plum" if i % 2 == 0 else "iron", 8)
    for sd in (-1, 1):
        blade(K, [(sd * .22, .57 + z), (sd * .32, .32 + z), (sd * .26, .08 + z), (sd * .10, -.02 + z)], [(sd * .215, .56 + z), (sd * .19, .32 + z), (sd * .13, .12 + z), (sd * .09, .06 + z)], .055, "bone", "edge", n=7, eo=.3)
    K.tube([(0, .10, z + .22), (0, .20, z + .02), (0, .26, z - .35), (0, .32, z - .75), (0, .36, z - 1.02)], [.07, .12, .13, .09, .01], "hair", 7, 7, flat=1.4)


def incubus(K, sd):
    """Shrine warrior, 2.1 high: pale coat, horned mask, blades on his back, glaive upright in the outer hand (sd = side)."""
    m, t = "night", "lav"
    for a in (-1, 1):
        leg(K, (a * .09, .0, .95), (a * .17, -.10, .54), (a * .30, .04, .10), (a * .34, -.19, .03), 1.0, m, t, 6)
    torso(K, 1.0, 1.0, m, t, "iron", 1.05)
    # long pale coat: shoulder cape, body, wide hem with soft folds; open in front
    L = []
    for z, rx_, ry_, fl in ((1.44, .13, .10, 0), (1.36, .22, .145, 0), (1.18, .185, .135, .004), (1.02, .185, .145, .008), (.72, .30, .25, .018), (.38, .42, .36, .030), (.07, .54, .47, .042)):
        k = 20
        o = []
        for i in range(k + 1):
            a = radians(-66 + 312 * i / k)                      # gap towards -y
            f = 1 + (fl if i % 2 else -fl) / rx_
            o.append((cos(a) * rx_ * f, .02 + sin(a) * ry_ * f, z))
        L.append(o + [(x * .92, .02 + (y - .02) * .92, z_ + .008) for x, y, z_ in o[::-1]])
    K.loft(L, "cloth")
    K.ring((0, .02, 1.02), .185, .022, "steel", (0, 0, 1), 14, 4)
    for a in (-1, 1):
        pad(K, a, .12, .46, 1.42, .15, "night", "lav", 2, .05)
    arm(K, (sd * .22, .03, 1.38), (sd * .40, -.05, 1.12), (sd * .44, -.32, 1.02), 1, m, t, 1)
    arm(K, (-sd * .22, .03, 1.38), (-sd * .34, -.03, 1.08), (-sd * .20, -.30, .92), 1, m, t, 1)
    grow(K, m, 800)
    z = 1.62
    K.ball((0, .02, z + .05), (.105, .13, .12), "night", 9, 6)
    K.loft([[(x * w, y0 + .9 * abs(x) ** 2 * w, z + dz) for x in (-1, -.5, 0, .5, 1)] + [(x * w * .9, y0 + .05 + .9 * abs(x) ** 2 * w, z + dz) for x in (1, .5, 0, -.5, -1)] for dz, w, y0 in ((.13, .07, -.10), (.05, .10, -.135), (-.04, .07, -.14), (-.12, .045, -.13), (-.20, .008, -.11))], "bone")
    for a in (-1, 1):
        K.box((a * .042, -.128, z + .035), (.055, .03, .028), "black", 0, rz(a * 28) @ ry(a * 18))
        K.tube([(a * .08, .03, z + .09), (a * .20, .06, z + .16), (a * .20, .10, z + .34), (a * .13, .12, z + .46)], [.04, .038, .024, .004], "plum", 6, 6)
        with K.at(T(a * .10, .24, 0), rz(90)):                  # back blades
            blade(K, [(.02, 2.12), (.12, 1.86), (.12, 1.60), (.02, 1.30)], [(.015, 2.11), (.03, 1.86), (.03, 1.60), (-.06, 1.34)], .035, "steel", "edge", n=5, eo=.35)
    # glaive
    x, y = sd * .46, -.40
    K.cyl((x, y, .03), (x, y, 1.62), .022, "black", n=6)
    K.cyl((x, y, 1.50), (x, y, 1.66), .036, "crimson", n=6)
    K.spike((x, y, .10), (x, y, -.0), .03, "steel", n=4, steps=1)
    with K.at(T(x, y, 0), scale(sd, 1, 1)):
        blade(K, [(-.10, 2.34), (.09, 2.10), (.15, 1.84), (.05, 1.62)], [(-.105, 2.33), (-.03, 2.08), (-.02, 1.84), (-.03, 1.62)], .04, "steel", "edge", n=6, eo=.4)
        blade(K, [(-.17, 1.86), (-.10, 1.74), (.0, 1.68)], [(-.165, 1.85), (-.05, 1.66), (.0, 1.60)], .035, "crimson", "edge", n=3)


def captive(K, hair, tail):
    """Thrall in a corset and a long slit skirt, wrists chained before her; 1.78 high."""
    for sd in (-1, 1):                                          # legs, hips, arms and shoulders in one skin
        limb([(sd * .078, .015, .88), (sd * .085, -.015, .68), (sd * .080, -.01, .47)], [.098, .080, .052])
        limb([(sd * .080, -.01, .47), (sd * .082, .025, .34), (sd * .075, .02, .10)], [.052, .056, .034])
        blob((sd * .065, .045, .90), (.090, .085, .085))
        blob((sd * .062, -.075, 1.255), (.062, .055, .060))
        limb([(sd * .148, .012, 1.385), (sd * .205, .015, 1.26), (sd * .262, .005, 1.13)], [.050, .044, .034])
        limb([(sd * .262, .005, 1.13), (sd * .283, -.045, 1.0), (sd * .272, -.10, .83)], [.034, .037, .024])
        limb([(sd * .272, -.10, .83), (sd * .262, -.125, .74)], [.028, .017])
        limb([(sd * .03, .015, 1.44), (sd * .145, .012, 1.385)], [.042, .050])
        K.tube([(sd * .080, -.005, .43), (sd * .083, .025, .33), (sd * .075, .02, .10)], [.062, .064, .044], "black", 8, 4)
        K.tube([(sd * .075, .05, .07), (sd * .078, -.05, .05), (sd * .08, -.14, .025)], [.036, .040, .016], "black", 6, 3)
        K.ring((sd * .272, -.098, .845), .034, .013, "steel", (0, -.4, 1), 8, 4)
    blob((0, .01, 1.05), (.098, .076, .18)); blob((0, .005, 1.29), (.125, .078, .12))
    limb([(0, .015, 1.40), (0, .0, 1.58)], [.042, .036])
    grow(K, "skin", 900, .020)
    # laced corset with a raised cup line and steel stays
    rows(K, [(.93, .160, .125, .012), (1.03, .114, .092, .004), (1.13, .118, .096, 0), (1.24, .140, .128, -.018), (1.292, .140, .128, -.022)], "corset", 12)
    for z, a, b, c_ in ((.945, .160, .125, .012), (1.075, .118, .096, .002), (1.29, .143, .131, -.022)):
        rows(K, [(z - .011, a, b, c_), (z + .011, a, b, c_)], "steel", 12)
    for a0, a1 in ((-128, -52), (46, 134)):                     # two narrow hangings, the hips bare between them
        L = []
        for z, r in ((.93, .165), (.66, .19), (.36, .21), (.08, .25)):
            k = 6
            o = []
            for i in range(k + 1):
                a = radians(a0 + (a1 - a0) * i / k)
                q = r * (1 + (.06 if i % 2 else -.06) * (1 - z))
                o.append((cos(a) * q, sin(a) * q * .88, z))
            L.append(o + [(x * .90, y * .90, z_) for x, y, z_ in o[::-1]])
        K.loft(L, "night")
    for i in range(9):
        t = (i + .5) / 9 * 2 - 1
        K.box((t * .26, -.14 - .02 * (1 - t * t), .84 - .10 * (1 - t * t)), (.045, .016 if i % 2 else .03, .03 if i % 2 else .016), "steel", 0, ry(t * 18))
    z = 1.64
    K.ball((0, -.01, z), (.075, .088, .105), "skin", 9, 7)
    K.ball((0, .025, z + .025), (.088, .098, .105), hair, 9, 6)
    rows(K, [(1.44, .055, .055, .0), (1.47, .058, .058, 0), (1.49, .054, .054, 0)], "steel", 8)
    if tail:
        K.tube([(0, .09, z + .03), (0, .20, z + .02), (0, .33, z - .03), (0, .45, z - .12)], [.030, .038, .030, .004], hair, 6, 5)
    else:
        rows(K, [(z + .05, .092, .095, .03), (z - .06, .100, .090, .045), (z - .12, .085, .070, .055)], hair, 9)


def pilot(K):
    """Seated steersman: hips at the origin, hands on the bars at (+-.27, -.48, .26), feet on the rests."""
    m, t = "leather", "steel"
    for sd in (-1, 1):
        K.tube([(sd * .09, .02, .0), (sd * .15, -.24, .04), (sd * .20, -.46, .03)], [.11, .10, .075], m, 7, 3)
        K.tube([(sd * .20, -.46, .03), (sd * .27, -.48, -.22), (sd * .33, -.50, -.46)], [.078, .085, .05], "plum", 7, 3)
        ridge(K, [(sd * .20, -.53, .10), (sd * .24, -.56, -.05), (sd * .31, -.56, -.36)], (0, -1, 0), .06, .06, t)
        K.tube([(sd * .33, -.45, -.50), (sd * .35, -.60, -.53), (sd * .37, -.76, -.55)], [.055, .055, .015], "plum", 6, 3)
        arm(K, (sd * .20, .02, .46), (sd * .36, -.10, .24), (sd * .27, -.42, .27), 1, m, t, 1)
        pad(K, sd, .12, .50, .50, .15, "plum", t, 2, .04)
    grow(K, m, 400)
    rows(K, [(-.10, .14, .13, 0), (.05, .125, .10, .02), (.22, .15, .11, .03), (.38, .18, .115, .03), (.47, .09, .08, .02)], m, 9)
    rows(K, [(.42, .16, .13, .02), (.50, .20, .16, .04), (.54, .16, .13, .04)], "plum", 9)
    for z in (.08, .20, .32):
        K.box((0, -.09, z), (.16, .05, .05), "iron", 0)
    K.ball((0, .02, .70), (.105, .125, .135), "bone", 10, 7)
    K.loft([[(x, y, z) for x, y in ((-w, -.02), (0, -d), (w, -.02), (0, .02))] for z, w, d in ((.74, .10, .115), (.64, .085, .135), (.54, .02, .10))], "iron")
    ridge(K, [(0, .10, .60), (0, .12, .76), (0, .02, .86), (0, -.09, .80)], (0, .6, 1), .022, .05, "plum")
