from kit import *
from common_dark_eldar import *
from dke_crew import *

K = Kit("dark-eldar", "bld_dais")
materials(K, crimson=True)
bold(K, plum=(70, 61, 112), glow=.85)


def quilt(n, l, col):
    """Tread plate: dark grooves in diamonds between pale pillows."""
    c = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(c.outputs["Object"], s.inputs[0])

    def m(op, a, b=None):
        x = n.new("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if hasattr(v, "is_output"):
                l.new(v, x.inputs[i])
            else:
                x.inputs[i].default_value = v
        return x.outputs[0]
    yz = m("ADD", s.outputs[1], s.outputs[2])
    f = lambda q: m("ABSOLUTE", m("SUBTRACT", m("FRACT", m("MULTIPLY", q, 4.6)), .5))
    d = m("MAXIMUM", f(m("ADD", s.outputs[0], yz)), f(m("SUBTRACT", s.outputs[0], yz)))
    r = n.new("ShaderNodeMapRange"); l.new(d, r.inputs[0])
    for i, v in enumerate((.30, .43, 1.0, .12)):
        r.inputs[i + 1].default_value = v
    x = n.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs[0].default_value = 1
    l.new(col, x.inputs[6]); l.new(r.outputs[0], x.inputs[7])
    return x.outputs[2]


K.mat("tread", (150, 157, 156), low=(108, 114, 114), high=(214, 221, 220), rough=.45, metal=.15, scale=1.4, extra=quilt)
K.mat("ivory", (164, 170, 168), low=(118, 124, 125), high=(226, 232, 230), rough=.42, scale=1.5, dirt=.95, wear=1, grain=(1.5, .35, 1.5))
K.mat("bronze", (108, 100, 98), low=(72, 66, 66), high=(182, 174, 168), rough=.5, metal=.15, scale=1.4, wear=1)
K.mat("amethyst", (66, 40, 94), low=(42, 25, 62), high=(150, 116, 184), rough=.35, metal=.1, scale=1.6, wear=1)
K.mat("suit", (50, 40, 72), low=(32, 25, 48), high=(128, 112, 162), rough=.42, metal=.1, scale=1.8, wear=1)
K.mat("lilac", (146, 112, 160), low=(98, 70, 112), high=(214, 186, 224), rough=.4, scale=1.6)
K.mat("cloth", (176, 182, 182), low=(134, 141, 143), high=(218, 224, 224), rough=.75, scale=1.2, grain=(3, 3, .4), dirt=.9)
K.mat("skin", (204, 164, 142), low=(174, 130, 110), high=(228, 194, 172), rough=.55, scale=2, wear=.2, bump=.05)
K.mat("face", (204, 190, 172), low=(160, 142, 128), high=(228, 216, 200), rough=.5, scale=2, wear=.3)
K.mat("bone", (190, 190, 182), low=(140, 140, 134), high=(232, 232, 226), rough=.5, scale=1.6)
K.mat("hair", (46, 42, 44), low=(28, 25, 27), high=(112, 104, 106), rough=.5, scale=2, grain=(5, 5, .5))
K.mat("blond", (126, 94, 62), low=(82, 58, 40), high=(188, 154, 112), rough=.5, scale=2, grain=(5, 5, .5))
K.mat("corset", (128, 140, 150), low=(86, 96, 106), high=(204, 214, 222), rough=.35, metal=.15, scale=2)
K.mat("leather", (64, 58, 60), low=(42, 38, 40), high=(140, 132, 134), rough=.55, scale=1.8)
K.mat("crimson", (180, 78, 70), low=(134, 52, 48), high=(228, 156, 144), rough=.4, scale=1.6, wear=1)
K.mat("shade", (112, 114, 120), low=(78, 80, 88), high=(206, 210, 212), rough=.5, scale=1.5, wear=1)
K.mat("trim", (172, 172, 184), low=(136, 135, 148), high=(226, 226, 234), rough=.34, metal=.2, scale=1.2, wear=.5)
V3 = Vector
YZ = rz(90)                                                      # blade()/slab() outlines given as (y, z); their local y is -x
FLAT = rx(-90)                                                   # outlines given as (x, y), thickness up


def count(name, t=[0]):
    n = sum(len(f.verts) - 2 for f in K.bm.faces)
    print("NEW part", name, n - t[0])
    t[0] = n


def bar(P, w, h, mat, up=(0, 0, 1), lip=None):
    K.sweep(P, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h * .25), (w * .2, h / 2), (-w * .2, h / 2), (-w / 2, h * .25)], mat, up=up)
    if lip:
        K.sweep(P, [(-w * .14, h * .42), (w * .14, h * .42), (0, h * .78)], lip, up=up)


# ---- prow shell: u from the cockpit's rear end to the tip, v from the gunwale / ridge down to the lower edge ------------------------
TOP = [(.86, -1.72, 3.78), (.63, -2.35, 3.66), (.37, -2.98, 3.50), (.012, -3.62, 3.34), (.012, -4.46, 2.78), (.012, -5.32, 2.35)]
LOW = [(1.12, -1.72, 2.46), (1.03, -2.35, 2.32), (.85, -2.98, 2.24), (.60, -3.62, 2.19), (.27, -4.46, 2.21), (.02, -5.32, 2.26)]


def S(u, v):
    x = min(max(u, 0), 1) * 5
    i = min(int(x), 4)
    a, b = V3(TOP[i]).lerp(V3(TOP[i + 1]), x - i), V3(LOW[i]).lerp(V3(LOW[i + 1]), x - i)
    k = sin(pi * min(max(v, 0), 1)) * .05 * (1 - .9 * u ** 2)
    return a.lerp(b, v) + V3((k, -k * .25, k * .45))


def scale_plate(u0, u1, v0, v1, h, mat="ivory", tooth=.0, d=.022, cu=.022, cv=.075):
    """One chevron tile of the prow: corners cut away (the dark skin shows as diamonds), its front edge stands proud."""
    m, w = (v0 + v1) / 2, v1 + tooth
    P = [(u0, v0 + cv), (u0 + cu, v0), (u1 - cu, v0), (u1, v0 + cv), (u1 + d, m), (u1, w - cv), (u1 - cu, w), (u0 + cu, v1 + tooth * .25), (u0, v1 - cv), (u0 + d, m)]
    c = ((u0 + u1) / 2 + d / 2, m)
    H = lambda u: .022 + h * min(max((u - u0) / (u1 - u0), 0), 1)
    f = lambda k, a, b: [p + N * (a + b * H(q[0])) for q in P for p, N in [_sk(c[0] + (q[0] - c[0]) * k, c[1] + (q[1] - c[1]) * k)]]
    K.loft([f(1, -.05, 0), f(1, 0, .75), f(.93, .006, 1)], ["shade", mat])


def _sk(u, v):
    e = 2e-3
    a, b, c, d = (S(min(u + e, 1), v), S(max(u - e, 0), v), S(u, v + e), S(u, v - e))
    n = (a - b).cross(c - d).normalized()
    if n.x < 0:
        n = -n
    p = S(u, min(max(v, 0), 1))
    if v > 1:                                                   # teeth of the lower edge run on downwards
        p = p + (S(u, 1) - S(u, .9)).normalized() * (v - 1) * 1.3
    return p, n


with K.on("raider_hull"):
    for mx in (1, -1):
        with K.at(scale(mx, 1, 1)):
            L = []
            for i in range(13):
                u = i / 12
                o = [S(u, v / 5) for v in range(6)]
                L.append(o + [V3((max(p.x - .10, .004), p.y + .03, p.z - .05)) for p in o[::-1]])
            K.loft(L, "plum")
            U = (.004, .175, .335, .49, .635, .77, .885)
            for r_, (v0, v1) in enumerate(((.035, .345), (.355, .665), (.675, .985))):
                for i in range(len(U) - 1):
                    s_ = (.0, .018, .036)[r_]
                    a, b = U[i] + (s_ if i else 0), U[i + 1] + s_ - .007
                    scale_plate(a, b, v0, v1, .055, tooth=.12 if r_ == 2 and i in (1, 3) else .02 if r_ == 2 else 0)
            f = lambda k, e: [_sk(.94 + (u - .94) * k, .5 + (v - .5) * k)[0] + _sk(.94, .5)[1] * e for u, v in ((.90, .03), (.985, .10), (.992, .9), (.935, .97), (.925, .5))]
            K.loft([f(1, -.03), f(1, .035), f(.9, .045)], "ivory")
            for u in (.075, .115):                               # gill slits
                pane(K, S, [(u, .75), (u + .018, .75), (u + .022, .89), (u + .004, .89)], .075, "black", step=1)
            # gunwale: dark lip with a bright knife edge, then the steel rail that rises to the rear post
            g = [S(u, 0) + V3((-.03, 0, .02)) for u in (0, .1, .2, .3, .4, .5, .585)]
            K.sweep([tuple(p) for p in g], [(-.11, -.12), (.10, -.12), (.10, .02), (.02, .09), (-.11, .04)], "plum")
            K.loft([[p + V3((-.035, 0, .05)), p + V3((0, 0, .125)), p + V3((.05, 0, .045))] for p in g], "trim")
            bar([(.52, -2.62, 3.72), (.74, -2.00, 4.06), (.96, -1.34, 4.44)], .075, .11, "steel", lip="edge")
            blade_pts = [(1.14, -1.12, 2.22), (1.12, -1.22, 2.90), (1.05, -1.32, 3.60), (.97, -1.36, 4.47)]
            K.sweep(blade_pts, [(-.06, -.05), (.06, -.05), (.05, .05), (0, .10), (-.05, .05)], "steel", up=(0, 1, 0))
            K.sweep([(.98, -1.50, 2.40), (.98, -1.56, 3.10), (.92, -1.60, 3.72), (.90, -1.55, 4.18)], [(-.05, -.04), (.05, -.04), (.05, .04), (-.05, .04)], "iron", up=(0, 1, 0))
            K.box((1.03, -1.44, 2.92), (.05, .34, .06), "iron", 0); K.box((.97, -1.48, 3.66), (.05, .28, .06), "iron", 0)
            # under the shell: bracket and the big side claw
            with K.at(T(.98, -1.88, 2.22), rz(-4), ry(-42), YZ):
                blade(K, [(.18, .30), (-.10, .20), (-.52, .10), (-.92, .12)], [(.10, -.02), (-.18, -.10), (-.56, -.10), (-.90, .06)], .26, "ivory", "edge", n=6, eo=.2)
                for k in range(3):
                    K.box((-.18 - k * .17, 0, .05), (.055, .29, .15), "black", 0, ry(-18))
                blade(K, [(.04, -.14), (-.40, -.20), (-.86, -.34), (-1.40, -.36), (-1.95, -.42)], [(.02, -.17), (-.40, -.42), (-.84, -.54), (-1.40, -.50), (-1.94, -.435)], .11, "ivory", "trim", n=12, ei=.40, eo=.12, taper=.6)
                blade(K, [(-.98, -.12), (-.98, -.24), (-1.04, -.36)], [(-.97, -.12), (-.80, -.26), (-.78, -.38)], .10, "ivory", "trim", n=3)
                K.box((-.30, 0, -.14), (.26, .16, .22), "iron", .03)
    # ridge of the prow and its beak
    P = [(0, -3.56, 3.40), (0, -4.02, 3.12), (0, -4.46, 2.84), (0, -4.92, 2.60), (0, -5.55, 2.25)]
    K.loft([[(-.075 * k, y, z - .06), (0, y, z + .07 * k), (.075 * k, y, z - .06), (0, y, z - .16 * k)] for (x, y, z), k in zip(P, (1.0, .75, .6, .45, .05))], "trim")
    count("prow")
    # boom under the beak: a barbed frame
    with K.at(YZ):
        blade(K, [(-3.74, 2.44), (-3.80, 1.90), (-3.84, 1.41)], [(-3.96, 2.44), (-3.98, 1.90), (-4.06, 1.60)], .15, "plum", "trim", n=4, eo=.24, ei=.16, taper=.1)
        blade(K, [(-6.54, 1.945), (-5.60, 1.72), (-4.70, 1.56), (-3.85, 1.42)], [(-6.52, 1.955), (-5.60, 1.93), (-4.76, 1.80), (-4.02, 1.62)], .15, "plum", "trim", n=10, eo=.22, ei=.16, taper=.5)
        blade(K, [(-6.40, 1.955), (-5.50, 2.00), (-4.84, 2.05), (-4.46, 2.42)], [(-6.38, 1.95), (-5.50, 1.90), (-4.72, 1.84), (-4.20, 2.40)], .145, "plum", "trim", n=9, eo=.24, ei=.10, taper=.5)
        blade(K, [(-5.90, 1.90), (-5.30, 1.86), (-4.80, 1.80)], [(-5.88, 1.86), (-5.30, 1.77), (-4.80, 1.68)], .175, "bronze", "bronze", n=4)
        blade(K, [(-3.90, 2.34), (-4.20, 2.32), (-4.40, 2.34)], [(-3.90, 2.20), (-4.20, 2.18), (-4.36, 2.18)], .12, "bronze", "trim", n=2)
    count("boom")

    # ---- hull ---------------------------------------------------------------------------------------------------------------------
    H = [(3.35, .42, .30, 3.02, 2.22), (2.60, .64, .46, 3.02, 2.16), (1.0, .72, .52, 3.02, 2.10), (-.25, .74, .54, 3.02, 2.10), (-.85, 1.02, .74, 2.84, 2.12), (-1.75, .92, .70, 2.80, 2.16), (-2.9, .58, .42, 2.80, 2.18), (-3.75, .10, .06, 2.80, 2.24)]
    K.loft([[(b, y, z0), (a, y, z0 + (z1 - z0) * .42), (a * .95, y, z1), (-a * .95, y, z1), (-a, y, z0 + (z1 - z0) * .42), (-b, y, z0)] for y, a, b, z1, z0 in H], "night")
    for mx in (1, -1):
        with K.at(scale(mx, 1, 1)):
            bar([(.66, 2.55, 2.99), (.74, 1.0, 2.99), (.77, -.25, 2.99)], .13, .15, "plum", lip="edge")
            for y in (2.05, 1.45, .85, .25):                    # ribbed flank: plates and a dark vent
                K.box((.70, y, 2.70), (.10, .46, .30), "plum", .03, ry(-4))
                K.box((.755, y, 2.70), (.03, .30, .12), "black", 0, ry(-4))
                K.box((.775, y, 2.70), (.02, .26, .03), "steel", 0, ry(-4))
            K.tube([(.74, 2.3, 2.44), (.78, 1.2, 2.42), (.80, .1, 2.42), (.86, -.3, 2.46)], .045, "rust", 6, 6)
            # shoulder in front of the side deck
            K.loft([[(.62, y, 2.10), (x, y, 2.16), (x, y, 2.30), (.70, y, zt)] for y, x, zt in ((-.22, .80, 2.62), (-.70, 1.18, 2.66), (-1.02, 1.38, 2.62), (-1.46, 1.16, 2.60))], "plum")
            K.sweep([(.80, -.22, 2.31), (1.18, -.70, 2.31), (1.385, -1.02, 2.31), (1.17, -1.46, 2.31)], [(-.05, -.03), (.04, -.03), (0, .05)], "edge")
            # steering jet on its clamp, ball joint above
            K.cyl((1.02, -.20, 2.66), (1.02, -.98, 2.66), .15, "plum", n=12)
            for y in (-.27, -.50, -.86):
                K.cyl((1.02, y + .05, 2.66), (1.02, y - .05, 2.66), .178, "crimson" if y != -.50 else "steel", n=12)
            K.cyl((1.02, -.96, 2.66), (1.02, -1.02, 2.66), .10, "violet", n=10)
            K.box((.86, -.42, 2.60), (.26, .22, .16), "iron", .03)
            K.tube([(.92, -.72, 2.72), (.92, -.78, 2.82), (.92, -.80, 2.90)], .07, "iron", 7, 3)
            K.ball((.92, -.80, 2.96), .135, "ivory", 10, 7)
            K.ring((.92, -.80, 2.96), .135, .025, "steel", (0, 0, 1), 12, 5)
    # fighting deck: tread plate in a raised rim
    out = [(-.72, 2.45), (-.72, -.02), (-.86, -.30), (.86, -.30), (.72, -.02), (.72, 2.45)]
    K.prism(out, 2.94, 3.06, "tread", .015)
    K.sweep([(x, y, 3.06) for x, y in ((-.72, .2), (-.75, -.04), (-.90, -.34), (.90, -.34), (.75, -.04), (.72, .2))], [(-.06, -.10), (.06, -.10), (.05, .03), (0, .06), (-.05, .03)], "steel")
    # gunner's well in the prow: slatted floor
    K.prism([(-.98, -.36), (-.94, -1.5), (-.50, -2.9), (-.12, -3.45), (.12, -3.45), (.50, -2.9), (.94, -1.5), (.98, -.36)], 2.72, 2.885, "night", .01)
    for i in range(9):
        y = -.56 - i * .26
        w = .90 if y > -1.45 else .90 - (-1.45 - y) * .315
        K.box((0, y, 2.895), (2 * w, .13, .05), "plum" if i % 3 == 1 else "iron", .012)
    with K.at(T(0, -2.60, 2.90)):                               # turntable the gunner stands on
        K.revolve([(.47, 0), (.47, .025), (.43, .04), (.40, .032, "tread"), (.10, .032, "tread")], "steel", 18)
    K.prism([(-.33, -3.10), (.33, -3.10), (.10, -3.62), (-.10, -3.62)], 3.10, 3.27, "night", .02)
    count("hull")

    # ---- side decks -------------------------------------------------------------------------------------------------------------------
    for mx in (1, -1):
        with K.at(scale(mx, 1, 1)):
            K.prism([(.76, 2.98), (.76, -.42), (1.70, -.56), (1.70, .5), (1.68, 1.6), (1.84, 2.72)], 2.08, 2.155, "tread", .012)
            with K.at(T(0, 0, 2.115), FLAT):
                o = [(1.92, -1.40), (1.81, -.50), (1.80, .50), (1.80, 1.60), (1.98, 2.75), (2.51, 4.30)]
                i_ = [(1.80, -1.32), (1.66, -.50), (1.65, .50), (1.64, 1.60), (1.74, 2.75), (2.49, 4.27)]
                blade(K, o, i_, .17, "plum", "trim", n=16, eo=.16, ei=.10, taper=.3)
                for y, x in ((-.95, 1.84), (-.2, 1.80), (.55, 1.80), (1.3, 1.80), (2.05, 1.82), (2.8, 1.99)):   # barbs
                    blade(K, [(x + .12, y + .26), (x + .05, y + .06), (x - .02, y - .06)], [(x + .115, y + .255), (x - .02, y + .16), (x - .08, y + .06)], .10, "steel", "edge", n=2, eo=.4)
                # open front bracket and rear fork
                blade(K, [(1.94, -1.40), (1.50, -1.24), (1.14, -1.06)], [(1.86, -1.24), (1.50, -1.10), (1.16, -.92)], .13, "iron", "steel", n=4, eo=.3)
                blade(K, [(1.14, -1.08), (.98, -.74), (.88, -.40)], [(1.28, -1.02), (1.12, -.70), (1.04, -.38)], .13, "iron", "steel", n=4, eo=.3)
                blade(K, [(1.44, -1.16), (1.42, -.84), (1.40, -.46)], [(1.54, -1.16), (1.52, -.84), (1.50, -.46)], .09, "plum", "steel", n=3)
                blade(K, [(2.50, 4.28), (2.02, 3.62), (1.58, 3.36), (1.36, 3.42)], [(2.48, 4.29), (1.94, 3.80), (1.52, 3.52), (1.36, 3.54)], .13, "iron", "steel", n=8, eo=.3, taper=.4)
                blade(K, [(1.46, 3.50), (1.40, 3.20), (1.10, 3.02), (.74, 2.94)], [(1.34, 3.52), (1.28, 3.30), (1.06, 3.14), (.74, 3.08)], .13, "iron", "steel", n=6, eo=.3)
                for x, y0, y1 in ((1.42, 2.80, 3.42), (1.72, 2.66, 3.56)):
                    blade(K, [(x, y1), (x, y0)], [(x + .10, y1), (x + .10, y0)], .10, "plum", "steel", n=1)
            for y in (2.4, 1.3, .3):                            # brackets to the hull
                K.tube([(.50, y, 2.36), (.66, y, 2.20), (.98, y, 2.05), (1.5, y, 2.06)], [.07, .06, .05, .03], "iron", 6, 6)
            K.tube([(1.30, 2.6, 2.02), (1.28, 1.2, 1.99), (1.30, -.3, 2.02), (1.42, -.9, 2.05)], .04, "crimson", 6, 6)
            with K.at(T(1.34, -.72, 2.36), YZ):                 # small keel blade below the front bracket
                blade(K, [(.42, -.28), (.05, -.30), (-.34, -.28), (-.72, -.22)], [(.41, -.30), (.10, -.52), (-.24, -.56), (-.70, -.235)], .08, "plum", "edge", n=6, ei=.34)
    count("decks")

    # ---- engines -------------------------------------------------------------------------------------------------------------------------
    for x, z, r, y0, y1 in ((.34, 3.00, .215, 2.66, 4.16), (-.34, 3.00, .215, 2.66, 4.16), (.50, 2.60, .22, 2.68, 4.04), (-.50, 2.60, .22, 2.68, 4.04)):
        with K.at(T(x, y0, z), rx(-90)):
            h = y1 - y0
            K.revolve([(r * .45, 0), (r * .84, .04), (r * .98, .16), (r * 1.0, .30, "plum"), (r * 1.05, .31), (r * 1.05, .37), (r * .90, .39, "ivory"), (r * .90, h - .46, "plum"), (r * 1.05, h - .44), (r * 1.05, h - .37), (r * 1.0, h - .35), (r * .98, h - .12, "plum"), (r * .86, h - .03), (r * .72, h, "iron"), (r * .62, h - .10, "violet"), (r * .2, h - .14, "core")], "steel", 12)
            for M in radial(3, 30 if x > 0 else 30):
                with K.at(M):
                    K.box((r * .92, 0, h * .5), (.06, .13, h * .44), "bronze", .015)
    with K.at(T(0, 3.0, 2.50), rx(-90)):
        K.revolve([(.30, 0), (.40, .10), (.42, .6), (.42, 1.02), (.46, 1.06, "steel"), (.46, 1.16, "steel"), (.42, 1.20, "steel"), (.40, 1.52, "plum"), (.36, 1.86, "plum"), (.33, 1.90, "steel"), (.29, 1.88, "iron"), (.27, 1.62, "violet"), (.10, 1.50, "core")], "plum", 14, sx=1.0, sy=.98)
        for k, M in enumerate(radial(7, 90)):                   # torn petals of the nozzle
            with K.at(M):
                blade(K, [(.36, 2.09 - .05 * (k % 2)), (.43, 1.80), (.44, 1.46)], [(.345, 2.08 - .05 * (k % 2)), (.33, 1.84), (.34, 1.46)], .24, "plum", "trim", n=4, eo=.3)
        for s in (-1, 1):
            K.box((s * .42, .04, 1.38), (.06, .20, .20), "bronze", .015)
    # keel fin with its two hooks
    with K.at(YZ):
        blade(K, [(3.20, 2.30), (3.34, 1.94), (3.42, 1.60), (3.30, 1.34)], [(3.90, 2.30), (3.78, 1.94), (3.72, 1.60), (3.92, 1.30)], .15, "ivory", "edge", n=8, eo=.18, ei=.18, taper=.2)
        K.box((3.56, 0, 1.90), (.18, .17, .42), "black", .02)
        blade(K, [(4.66, 1.74), (4.20, 1.92), (3.70, 2.02)], [(4.64, 1.72), (4.16, 1.72), (3.72, 1.70)], .12, "ivory", "trim", n=5, eo=.24, ei=.26, taper=.6)
        blade(K, [(4.22, 1.18), (3.94, 1.34), (3.60, 1.38), (3.26, 1.18), (2.90, 1.12), (2.32, .835)], [(4.20, 1.165), (3.86, 1.10), (3.50, 1.00), (3.10, .90), (2.70, .83), (2.33, .815)], .13, "ivory", "trim", n=14, eo=.16, ei=.34, taper=.6)
        blade(K, [(3.24, 1.70), (3.10, 1.58), (3.16, 1.30)], [(3.23, 1.69), (3.30, 1.52), (3.36, 1.34)], .11, "ivory", "edge", n=3)
    count("engines")

    # ---- mast with the round opening for the steersman, jib, tail wings ---------------------------------------------------------------------
    M_ = [(5.26, 6.22), (4.62, 5.99), (3.70, 5.74), (2.95, 5.52), (2.66, 4.86), (2.94, 5.06), (3.26, 5.17), (3.58, 5.10), (3.84, 4.88), (3.99, 4.55), (4.00, 4.16), (3.86, 3.86), (3.60, 3.70), (2.60, 3.62), (2.40, 3.40), (2.40, 2.98), (4.30, 2.98), (4.56, 3.40), (4.40, 3.80), (4.34, 4.28), (4.46, 4.72), (4.74, 5.02), (5.12, 5.18), (4.82, 5.44), (4.94, 5.84)]
    with K.at(YZ):
        slab(K, M_, .21, "plum", .035)
        for s in (-1, 1):                                       # sunk-looking bronze fields, riveted
            for q in ([(4.50, 5.82), (4.08, 5.70), (3.50, 5.54), (3.66, 5.34), (4.02, 5.12), (4.22, 4.88), (4.34, 4.98), (4.42, 5.20), (4.62, 5.34), (4.56, 5.56)], [(4.22, 4.62), (4.14, 4.50), (4.14, 4.14), (4.04, 3.96), (4.14, 3.88), (4.26, 3.94), (4.22, 4.24)], [(4.38, 3.34), (4.28, 3.62), (4.10, 3.68), (3.86, 3.54), (3.90, 3.24)], [(3.74, 3.52), (2.66, 3.46), (2.60, 3.24), (3.76, 3.24)]):
                with K.at(T(0, s * .105, 0), rx(90)):
                    K.prism(q, -.025, .022, "bronze", 0)
                    K.sweep([(y, z, 0) for y, z in q], [(-.018, -.02), (.018, -.02), (.018, .035), (-.018, .035)], "steel", closed=True)
            K.loft([[(y, s * .10, z), (y, s * .145, z), (y + dy, s * .13, z + dz), (y + dy, s * .10, z + dz)] for y, z, dy, dz in ((2.68, 4.86, .02, .10), (2.96, 5.05, -.03, .09), (3.27, 5.16, 0, .10), (3.60, 5.09, .05, .09), (3.85, 4.88, .08, .06), (4.00, 4.55, .09, .02), (4.01, 4.16, .09, -.02), (3.87, 3.86, .07, -.06), (3.60, 3.70, .02, -.09), (2.62, 3.62, 0, -.09))], "steel")
        ridge(K, [(5.27, 0, 6.21), (4.62, 0, 5.99), (3.70, 0, 5.74), (2.95, 0, 5.52), (2.0, 0, 5.30), (1.05, 0, 5.03)], (-.25, 0, 1), .055, .06, "trim")
        ridge(K, [(5.12, 0, 5.18), (4.74, 0, 5.02), (4.46, 0, 4.72), (4.34, 0, 4.28), (4.40, 0, 3.80), (4.56, 0, 3.40)], (1, 0, -.2), .055, .06, "trim")
        # jib: two bars that meet in a long point, open between
        blade(K, [(1.05, 5.03), (2.0, 5.30), (3.10, 5.58)], [(1.06, 5.00), (2.0, 5.17), (3.10, 5.36)], .17, "plum", "steel", n=8, taper=.5)
        blade(K, [(1.05, 5.02), (1.9, 5.12), (2.6, 5.14), (3.0, 5.22)], [(1.06, 4.995), (1.9, 4.98), (2.66, 4.84), (3.0, 5.06)], .15, "plum", "edge", n=8, ei=.30, taper=.5)
        blade(K, [(2.30, 5.36), (2.16, 5.06)], [(2.42, 5.38), (2.30, 5.04)], .11, "steel", "steel", n=1)
        blade(K, [(5.27, 6.23), (4.90, 6.17), (4.62, 6.06)], [(5.25, 6.20), (4.96, 6.02), (4.70, 5.94)], .15, "steel", "edge", n=3)
    count("mast")
    z_ = lambda x, y: 5.50 + (y - 4.4) * .20 + .10 * (x / 2.4) ** 2 * (1 if y > 4.6 else -.6)
    for mx in (1, -1):
        with K.at(scale(mx, 1, 1)):
            F = [(.02, 4.62), (.36, 4.36), (.68, 4.52), (1.04, 4.28), (1.38, 4.44), (1.62, 4.12), (1.86, 3.77)]
            B_ = [(.02, 5.42), (.40, 5.52), (.72, 5.44), (1.08, 5.56), (1.40, 5.46), (1.86, 5.62), (2.40, 6.24)]
            for P, w0, sg in ((F, .20, 1), (B_, .20, -1)):       # scalloped bars: pale above, plum edge below
                q = [(x, y, z_(x, y)) for x, y in P]
                w = [.17, .16, .16, .15, .14, .11, .01]
                K.loft([[(x, y - sg * .02, z + .055), (x, y + sg * k, z + .05), (x, y + sg * k, z - .05), (x, y - sg * .02, z - .055), (x, y - sg * .10 * min(1, k * 8), z)] for (x, y, z), k in zip(q, w)], "ivory")
                K.loft([[(x, y - sg * .02, z + .06), (x, y - sg * .11 * min(1, k * 8), z - .02), (x, y - sg * .02, z - .10)] for (x, y, z), k in zip(q, w)], "plum")
            for a, b, w in (((.10, 4.62), (.10, 5.46), .15), ((.69, 4.52), (.71, 5.46), .13), ((1.39, 4.42), (1.41, 5.48), .12)):
                p, q = V3((*a, z_(*a))), V3((*b, z_(*b)))
                K.loft([[c + V3((-w / 2, 0, -.045)), c + V3((-w * .2, 0, .06)), c + V3((w * .2, 0, .06)), c + V3((w / 2, 0, -.045))] for c in (p, q)], "ivory")
                K.loft([[c + V3((-.02, 0, .055)), c + V3((0, 0, .085)), c + V3((.02, 0, .055))] for c in (p, q)], "edge")
            O = [(1.87, 3.77), (1.98, 4.40), (2.10, 5.05), (2.24, 5.65), (2.40, 6.24)]
            K.loft([[(x - w, y, z_(x, y) - .05), (x - w, y, z_(x, y) + .05), (x + .0, y, z_(x, y) + .075), (x + w * .8, y, z_(x, y) - .01), (x, y, z_(x, y) - .06)] for (x, y), w in zip(O, (.008, .075, .095, .08, .008))], "ivory")
            K.loft([[(x + w * .3, y, z_(x, y) + .06), (x + w * 1.4, y, z_(x, y) - .02), (x + w * .3, y, z_(x, y) - .08)] for (x, y), w in zip(O, (.01, .12, .16, .12, .01))], "plum")
            # torn membranes hanging in the frame
            for x0, x1 in ((.16, .64), (.76, 1.34), (1.47, 1.96)):
                a = [(x0, 5.42), ((x0 + x1) / 2, 5.50), (x1, 5.42)]
                b = [(x0, 5.00), ((x0 + x1) / 2, 5.28), (x1, 4.86)]
                K.loft([[(x, y, z_(x, y) + .012) for x, y in a] + [(x, y, z_(x, y) + .012) for x, y in b[::-1]], [(x, y, z_(x, y) - .012) for x, y in a] + [(x, y, z_(x, y) - .012) for x, y in b[::-1]]], "night")
    count("wings")

    # ---- steersman's place -------------------------------------------------------------------------------------------------------------------
    K.box((0, 3.10, 3.18), (.92, 1.46, .22), "plum", .04)
    K.box((0, 3.10, 3.30), (.80, 1.30, .05), "black", .01)
    K.box((0, 3.56, 3.80), (.42, .50, .14), "leather", .04)
    K.box((0, 3.52, 3.55), (.30, .36, .42), "iron", .03)
    K.box((0, 3.80, 4.20), (.44, .13, .74), "leather", .05, rx(-8))
    for s in (-1, 1):
        K.tube([(s * .22, 3.70, 3.86), (s * .30, 3.82, 4.2), (s * .24, 3.90, 4.62), (s * .16, 3.92, 4.84)], [.05, .06, .045, .006], "steel", 6, 7)
        K.box((s * .35, 2.72, 3.38), (.16, .40, .05), "steel", .012, rx(-8))
        K.tube([(0, 2.62, 4.12), (s * .16, 2.70, 4.22), (s * .27, 2.86, 4.25), (s * .30, 3.02, 4.25)], .032, "steel", 6, 6)
    with K.at(YZ):
        slab(K, [(2.30, 3.05), (2.34, 3.90), (2.16, 4.40), (2.36, 4.52), (2.70, 4.34), (2.66, 3.95), (2.72, 3.40), (2.78, 3.05)], .42, "plum", .04)
        slab(K, [(2.40, 3.30), (2.44, 3.92), (2.32, 4.32), (2.42, 4.38), (2.60, 4.24), (2.56, 3.92), (2.62, 3.30)], .48, "bronze", .02)
    K.box((0, 2.56, 4.46), (.30, .20, .03), "violet", 0, rx(-28)); K.box((0, 2.56, 4.475), (.20, .06, .03), "core", 0, rx(-28))
    with K.group("crew_pilot", at=(.70, .76), way="put"), K.at(T(0, 3.44, 3.98)):
        pilot(K)
    count("pilot")

    # ---- dais, throne ----------------------------------------------------------------------------------------------------------------------------
    K.box((0, 1.38, 3.125), (1.44, 1.80, .13), "iron", .02)
    K.box((0, 1.36, 3.185), (1.26, 1.66, .03), "black", .008)
    for i in range(3):
        K.box((0, .66 + i * .17, 3.20), (1.10, .05, .02), "bronze", 0)
    K.sweep([(-.70, 2.2, 3.19), (-.70, .50, 3.19), (.70, .50, 3.19), (.70, 2.2, 3.19)], [(-.05, -.12), (.05, -.12), (.05, .02), (0, .045), (-.05, .02)], "edge")
    for s in (-1, 1):
        K.box((s * .55, 1.58, 3.52), (.34, .98, .66), "plum", .035)
        K.box((s * .55, 1.56, 3.875), (.38, 1.04, .075), "ivory", .025)
        K.box((s * .55, 1.56, 3.93), (.24, .84, .04), "corset", .015)
        K.box((s * .55, 1.07, 3.50), (.25, .05, .52), "tread", .012)
        K.box((s * .735, 1.58, 3.50), (.04, .78, .48), "tread", .012)
        K.box((s * .365, 1.58, 3.50), (.04, .78, .48), "tread", .012)
        with K.at(T(0, 1.02, 0)):
            blade(K, [(s * .72, 4.10), (s * .77, 3.92), (s * .73, 3.70)], [(s * .71, 4.09), (s * .64, 3.94), (s * .60, 3.82)], .09, "steel", "edge", n=3)
        with K.at(T(0, 2.10, 0)):                               # great pale horns of the back
            blade(K, [(s * .60, 4.98), (s * .80, 4.52), (s * .84, 4.10), (s * .72, 3.62)], [(s * .595, 4.965), (s * .60, 4.52), (s * .57, 4.14), (s * .46, 3.74)], .16, "ivory", "edge", n=12, eo=.34, taper=.6)
    K.loft([[(-w, 2.02, z), (w, 2.02, z), (w, 2.24, z), (-w, 2.24, z)] for z, w in ((3.18, .56), (3.95, .54), (4.18, .48))], "plum")
    K.box((0, 2.005, 3.74), (.78, .07, .78), "tread", .02)
    K.sweep([(-.52, 2.12, 4.16), (-.26, 2.10, 4.27), (0, 2.08, 4.31), (.26, 2.10, 4.27), (.52, 2.12, 4.16)], [(-.16, -.07), (.16, -.07), (.17, .03), (.08, .08), (-.08, .08), (-.17, .03)], "plum")
    for x, h in ((-.42, .24), (-.22, .32), (0, .42), (.22, .32), (.42, .24)):
        K.spike((x, 2.10, 4.26 - abs(x) * .2), (x * 1.12, 2.10, 4.32 + h), .055, "steel", n=5, steps=2)
    count("throne")

    # ---- crew that stands on the hull ------------------------------------------------------------------------------------------------------------------
    with K.group("crew_lord", at=(.90, .97), way="put"), K.at(T(0, .86, 3.20)):
        lord(K)
    count("lord")
    for s in (-1, 1):
        with K.group(f"crew_incubus{s}", at=(.84 + .02 * s, .91 + .02 * s), way="put"), K.at(T(s * 1.10, 2.02, 2.16)):
            incubus(K, s)
    count("incubi")
    with K.group("crew_captives", at=(.78, .84), way="put"), K.at(T(.42, -.34, 3.06), rz(180)):
        captive(K, "blond", True)
    with K.group("crew_captives", at=(.78, .84), way="put"), K.at(T(-.42, -.34, 3.06), rz(180)):
        captive(K, "hair", False)
    count("captives")


# ---- the three guns: pivot at the origin, firing towards -y; the gunner stands close behind the pivot and turns with it -------------
def gun(yaw, pitch, at, foot, length, gy, column=False):
    with K.on(yaw), K.at(T(*at)):
        z = foot - at[2]
        if column:                                              # front gun: turned column out of the well floor
            K.revolve([(.15, z - .02), (.15, z + .05), (.105, z + .09), (.085, z + .14, "plum"), (.075, z + .56, "plum"), (.095, z + .58), (.095, z + .64), (.065, z + .67), (.065, -.30, "iron"), (.11, -.26), (.11, -.18), (.07, -.14)], "steel", 9)
        else:
            K.revolve([(.14, z), (.14, z + .05), (.09, z + .10), (.065, z + .16), (.065, -.30), (.11, -.26, "steel"), (.11, -.18, "steel"), (.07, -.14)], "iron", 9)
        for s in (-1, 1):                                       # fork
            K.loft([[(s * x, -y, zz), (s * x, y, zz), (s * (x + .05), y * .8, zz), (s * (x + .05), -y * .8, zz)] for x, y, zz in ((.02, .10, -.24), (.13, .11, -.12), (.145, .07, .10))], "steel")
        with K.group("crew_" + yaw.split("_")[2], at=(.74, .80), way="put"), K.at(T(0, gy, foot - at[2])):
            gunner(K)
    with K.on(pitch), K.at(T(*at)):
        L = length
        St = [(.065, .05, .06, .21), (.02, .085, .0, .26), (-.12, .10, -.03, .27), (-.36, .105, -.02, .29), (-.56, .085, .02, .26), (-.76, .10, .02, .29), (-.86, .115, .03, .28), (-.94, .06, .08, .24)]
        K.loft([[(-w * .55, y, a), (w * .55, y, a), (w, y, a + (b - a) * .35), (w * .8, y, b - .03), (0, y, b + .02), (-w * .8, y, b - .03), (-w, y, a + (b - a) * .35)] for y, w, a, b in St], ["crimson", "crimson", "plum", "plum", "crimson", "crimson", "crimson"])
        for s in (-1, 1):
            K.box((s * .098, -.46, .13), (.03, .24, .10), "steel", .01)
            K.box((s * .115, -.46, .13), (.02, .15, .04), "violet", 0)
            K.cyl((s * .08, gy - .49, foot - at[2] + 1.155), (s * .235, gy - .49, foot - at[2] + 1.155), .024, "black", n=6)
        with K.at(YZ):
            blade(K, [(.10, .37), (-.12, .34), (-.44, .31)], [(.09, .35), (-.08, .24), (-.42, .24)], .06, "steel", "edge", n=4)
            blade(K, [(-.60, .10), (-1.00, .06), (-1.42, .06)], [(-.60, .0), (-.96, -.03), (-1.41, .045)], .10, "crimson", "crimson", n=5)
        c = .165
        K.cyl((0, -.90, c), (0, -L + .22, c), .046, "black", n=8)
        m = 8
        for i in range(m):                                      # ribs of the barrel with saw teeth on top
            y = -1.00 - i * (L - 1.30) / (m - 1)
            with K.at(T(0, y, c), rx(90)):
                K.revolve([(.044, -.018), (.056, -.010), (.056, .010), (.044, .018)], "iron", 8)
            K.spike((0, y + .02, c + .05), (0, y - .03, c + .15), .034, "iron", n=4, steps=1)
        with K.at(T(0, -L + .27, c), rx(90)):
            K.revolve([(.050, 0), (.078, .03), (.082, .17), (.070, .19, "steel"), (.074, .27, "steel"), (.045, .27, "black"), (.04, .20, "black")], "iron", 10)


gun("raider_turret_left_horiz", "raider_turret_left_vert", (1.31, -.06, 3.18), 2.155, 2.03, .26)
gun("raider_turret_right_horiz", "raider_turret_right_vert", (-1.31, -.06, 3.18), 2.155, 2.03, .26)
gun("raider_turret_front_horiz", "raider_turret_front_vert", (0, -2.60, 3.94), 2.92, 1.90, .235, True)
count("guns")


# ---- does everybody stay aboard while the guns turn? ----------------------------------------------------------------------------------------
def well(y, z):
    """Half width of the front well at (y, z), inner face of the shell, or of the gunwale at rim height."""
    u = min(range(0, 101), key=lambda k: abs(S(k / 100, .3).y - y)) / 100
    top, low = S(u, 0), S(u, 1)
    v = (top.z - z) / (top.z - low.z)
    return S(u, max(v, 0)).x - (.14 if v < .12 else .11)


def turned(bone, at, arc):
    P = [v.co.copy() for v in K.bm.verts if v[K.lay] == K.bones.index(bone)]
    for d in range(-arc, arc + 1, 5):
        M = T(*at) @ rz(d) @ T(*at).inverted()
        yield d, [M @ p for p in P]


worst = min((well(p.y, p.z) - abs(p.x), d, tuple(round(q, 2) for q in p)) for d, P in turned("raider_turret_front_horiz", (0, -2.60, 3.94), 90) for p in P if p.z < S(.24, 0).z + .10)
print("NEW front gunner: least room to the well's wall, arc +-90:", round(worst[0], 3), "m at", worst[1:])
worst = max((abs(p.x), d, tuple(round(q, 2) for q in p)) for d, P in turned("raider_turret_front_horiz", (0, -2.60, 3.94), 90) for p in P)
print("NEW front gunner: farthest out sideways at any height:", worst)
for sd, bone in ((1, "raider_turret_left_horiz"), (-1, "raider_turret_right_horiz")):
    X = [(sd * p.x, d) for d, P in turned(bone, (sd * 1.31, -.06, 3.18), 50) for p in P if p.z < 2.45]
    print("NEW side gunner's feet:", bone, "x", [round(q, 2) if isinstance(q, float) else q for q in (*min(X), *max(X))], "deck .76 to 1.80")
from mathutils.bvhtree import BVHTree


def tree(bones, M=Matrix()):
    ids = {K.bones.index(b) for b in bones}
    F = [f for f in K.bm.faces if f.verts[0][K.lay] in ids]
    return BVHTree.FromPolygons([M @ v.co for f in F for v in f.verts], [tuple(range(k, k + n)) for k, n in ((sum_, len(f.verts)) for sum_, f in zip(np.cumsum([0] + [len(f.verts) for f in F]).tolist(), F))]), F


hull, HF = tree(["raider_hull"])
for side, at, arc in (("front", (0, -2.60, 3.94), 90), ("left", (1.31, -.06, 3.18), 50), ("right", (-1.31, -.06, 3.18), 50)):
    for what in ("horiz", "vert"):
        hits = {}
        for d in range(-arc, arc + 1, 5):
            t, _ = tree([f"raider_turret_{side}_{what}"], T(*at) @ rz(d) @ T(*at).inverted())
            for _a, h in t.overlap(hull):
                c = HF[h].calc_center_median()
                if c.z > (3.0 if side == "front" else 2.26):       # not the floor they stand on
                    hits.setdefault(d, set()).add((round(c.x, 1), round(c.y, 1), round(c.z, 1), K.mats[HF[h].material_index].name))
        print("NEW turning", side, {"horiz": "gunner", "vert": "gun"}[what], "touches the hull at:", {d: sorted(v)[:4] for d, v in hits.items()} or "nowhere")
assert not FLESH, "limbs left over that no figure has grown"
K.finish(tris=(2000, 45000))
