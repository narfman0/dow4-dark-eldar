from kit import *
from common_dark_eldar import *

K = Kit("dark-eldar", "bld_foundry")
materials(K)
bold(K, plum=(66, 58, 92))
K.mat("deck", (98, 92, 118), low=(68, 64, 84), high=(196, 192, 214), rough=.42, metal=.1, scale=1.6)
V3 = Vector
C = cos(radians(18))


def glass(n, l, col):
    """Violet at the foot of the dome, pale pink at its crown."""
    c, s, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    m = n.new("ShaderNodeMapRange")
    l.new(c.outputs["Object"], s.inputs[0]); l.new(s.outputs[2], m.inputs[0])
    m.inputs[1].default_value, m.inputs[2].default_value = 2.80, 3.54
    l.new(m.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0, srgb((104, 14, 172))
    e[1].position, e[1].color = 1, srgb((222, 178, 232))
    for p, q in ((.36, (160, 40, 212)), (.62, (208, 104, 234))):
        x = e.new(p); x.color = srgb(q)
    return r.outputs[0]


K.mat("glass", (200, 90, 235), rough=.25, bump=.03, glow=.42, dirt=0, wear=0, extra=glass)

# ---- body: ten sides, corners at 0, 36, 72 ... degrees, waist under a wide deck ---------------------------------------------
PR = [(0, 2.20), (.34, 2.16), (.50, 2.06), (1.20, 1.80), (1.52, 1.78), (1.95, 2.02), (2.22, 2.40)]


def rad(z):
    for (a, ra), (b, rb) in zip(PR, PR[1:]):
        if z <= b:
            return ra + (rb - ra) * (z - a) / (b - a)
    return PR[-1][1]


K.revolve([(2.20, 0), (2.20, .08), (2.16, .34), (2.06, .50, "night"), (1.80, 1.20, "night"), (1.78, 1.52, "night"), (2.02, 1.95, "night"), (2.42, 2.20, "night"),
           (2.66, 2.26, "iron"), (2.76, 2.34, "iron"), (2.76, 2.44, "iron"), (2.70, 2.50, "iron"), (1.96, 2.64, "iron"), (1.90, 2.80, "iron"), (1.70, 2.82, "iron")], "pale", 10)

for k in range(10):
    face = -90 + 36 * k                                         # middle of a side; k = 0 is the gate
    with K.at(rz(36 * k)):                                      # local: side looks along -y
        door = k == 0
        a = lambda z: rad(z) * C
        w = lambda z: rad(z) * sin(radians(18))
        # plinth with a red vent
        if not door:
            with K.at(wall((0, -a(.04), .04), (0, -a(.46), .46), (0, -1, 0))):
                frame(K, rect(.92, .20), .10, .12, "pale")
                K.box((0, 0, .0), (.90, .18, .05), "black", 0)
                for y in (-.045, .045):
                    K.box((0, y, .035), (.86, .055, .05), "rust", 0)
        # leaning wall field, one diagonal brace, flared field under the deck
        with K.at(wall((0, -a(.52), .52), (0, -a(1.50), 1.50), (0, -1, 0))):
            H = .5 * sqrt(.98 ** 2 + (a(.52) - a(1.5)) ** 2)
            p = [(-w(.6) + .16, -H + .06), (w(.6) - .16, -H + .06), (w(1.4) - .14, H - .06), (-w(1.4) + .14, H - .06)]
            if not door:
                K.prism(p, -.03, .07, "plum", .035)
                m = 1 if k % 2 else -1
                for q0, q1 in ((V3((-m * (w(.6) - .20), -H + .10)), V3((m * (w(1.4) - .18), H - .10))),):
                    d = (q1 - q0).normalized(); o = V3((-d.y, d.x)) * .055
                    K.prism([q0 + o, q0 - o, q1 - o, q1 + o], .03, .14, "steel", .03)
                if k in (3, 5, 7):
                    with K.at(T(-m * .16, .16, .07)):
                        sign(K, .30, .045, "pale")
        with K.at(wall((0, -a(1.56), 1.56), (0, -a(2.14), 2.14), (0, -1, 0))):
            h = .31
            K.prism([(-w(1.6) + .14, -h), (w(1.6) - .14, -h), (w(2.1) - .16, h), (-w(2.1) + .16, h)], -.03, .06, "plum", .03)
            K.prism([(-.10, -.10), (.10, -.10), (.13, .12), (-.13, .12)], .03, .11, "iron", .02)
            K.box((0, .01, .11), (.13, .09, .03), "violet", 0)
        with K.at(wall((0, -a(1.44), 1.44), (0, -a(1.60), 1.60), (0, -1, 0))):       # belt round the waist
            K.box((0, 0, .04), (2 * w(1.5), .11, .13), "steel", .03)
        # deck tiles: worn plate outside, dark gutter with grille, a red hatch on every third
        s = sin(radians(18)) / C
        tile = lambda r0, r1, g: [(-r0 * s + g, -r0), (r0 * s - g, -r0), (r1 * s - g, -r1), (-r1 * s + g, -r1)]
        zz = lambda r: 2.50 + (2.70 * C - r) / ((2.70 - 1.96) * C) * .14
        sl = degrees(math.atan2(.14, .74 * C))
        with K.at(T(0, -2.32 * C, zz(2.32 * C)), rx(sl), T(0, 2.32 * C, 0)):
            K.prism(tile(2.62 * C, 2.24 * C, .17), -.05, .075, "deck", .03)
            K.prism(tile(2.17 * C, 1.99 * C, .15), -.05, .045, "iron", .02)
            for i in range(5):
                K.box(((i - 2) * .16, -2.08 * C, .05), (.055, .15, .05), "black", 0)
            if k % 3 == 1:
                K.box((.12, -2.42 * C, .08), (.26, .20, .07), "iron", .02)
                K.box((.12, -2.42 * C, .12), (.17, .12, .05), "rust", 0)
                K.box((-.26, -2.40 * C, .08), (.10, .10, .06), "steel", .015)

K.revolve([(2.77, 2.37), (2.81, 2.45), (2.72, 2.54), (2.62, 2.54), (2.62, 2.46), (2.77, 2.37)], "steel", 10, caps=False)
# ---- dome: glass cells in heavy ribs ------------------------------------------------------------------------------------------
DP = [(1.74, 2.74), (1.62, 2.96), (1.36, 3.18), (.98, 3.38), (.50, 3.50), (.10, 3.54)]
K.revolve(DP, "glass", 10)
K.revolve([(1.92, 2.66), (1.92, 2.84), (1.84, 2.90), (1.72, 2.88), (1.70, 2.70), (1.92, 2.66)], "iron", 10, caps=False)
for k in range(10):
    with K.at(rz(36 * k)):
        K.sweep([(r * 1.0, 0, z) for r, z in DP], [(-.085, -.07), (-.085, .05), (-.03, .12), (.03, .12), (.085, .05), (.085, -.07)], "iron", up=(.35, 0, 1))
        K.loft([[(r + .045 * (r > .3), y, z + dz) for y, dz in ((-.032, .09), (0, .185), (.032, .09))] for r, z in ((1.74, 2.78), (1.62, 3.0), (1.36, 3.20), (.98, 3.39), (.50, 3.51), (.06, 3.55))], "edge")
        with K.at(T(1.44, 0, 3.14)):                             # little horn on the rib
            thorn(K, .62, .24, .12, "steel", "edge", n=5, lean=.7)
        with K.at(rz(18)):                                      # thin bar across the glass, lead lines
            r, z = 1.44 * C, 3.13
            K.tube([(r + .0, -1.40 * sin(radians(18)), z), (r + .0, 1.40 * sin(radians(18)), z)], .042, "steel", 5, 1)
K.revolve([(.34, 3.48), (.32, 3.60), (.20, 3.66), (.06, 3.72)], "steel", 10)

# ---- corners: claw below, rib on the wall, great thorn on the deck --------------------------------------------------------------
for k in range(10):
    with K.at(rz(36 * k)):
        # rib up the wall into the deck
        K.sweep([(1.98, 0, .60), (1.78, 0, 1.20), (1.76, 0, 1.52), (2.00, 0, 1.95), (2.46, 0, 2.24)], [(-.12, -.06), (-.12, .08), (-.05, .16), (.05, .16), (.12, .08), (.12, -.06)], "iron", up=(1, 0, .15))
        # claw: plum wing with house sign, pale blade running out over the ground
        n, W, P = 7, [], []
        for i in range(n + 1):
            t = i / n
            x, z, h = 1.72 + 1.30 * t, spline([(1.34, 0), (1.12, 0), (1.02, 0), (.66, 0), (.20, 0)], t)[0], .30 * (1 - t) ** .8 + .03
            W.append([(x, y * h, k * z) for y, k in ((-1.0, .06), (-.80, .45), (-.22, .97), (.22, .97), (.80, .45), (1.0, .06))])
        K.loft(W, "plum")
        K.loft([[(x, -.045, z - .05), (x, 0, z + .07), (x, .045, z - .05)] for x, z in ((1.74, 1.34), (2.05, 1.13), (2.38, 1.03), (2.70, .70), (3.02, .24))], "edge")
        for i in range(n + 1):
            t = i / n
            x, h, z = 1.92 + 1.52 * t, .47 * (1 - t) ** 1.15 + .008, .44 * (1 - t) ** 1.0 + .012
            P.append([(x, y * h, k * z) for y, k in ((-1, 0), (-1, .22), (-.42, 1), (.42, 1), (1, .22), (1, 0))])
        K.loft(P, "pale")
        blade(K, [(2.10, 1.16), (2.26, 1.24), (2.32, 1.40)], [(2.44, .84), (2.38, 1.08), (2.325, 1.39)], .16, "steel", "edge", n=4)
        for s in (-1, 1):
            with K.at(scale(1, -s, 1), T(2.44, -.112, .60), rz(6), rx(76)):
                sign(K, .37, .05, "pale")
        # the crown: thorn with a broad three-edged foot, standing on the deck's corner
        with K.at(T(0, 0, 0)):
            blade(K, [(2.92, 2.40), (2.64, 2.78), (2.36, 3.24), (2.16, 3.72), (2.06, 4.18), (1.95, 4.61)], [(2.02, 2.60), (2.14, 2.80), (2.05, 3.22), (1.94, 3.70), (1.93, 4.16), (1.94, 4.60)],
                  .40, "blade", "edge", n=13, eo=.34, ei=.24, taper=.8)
            K.loft([[(2.96, 0, 2.38), (2.952, .01, 2.375), (2.95, 0, 2.36), (2.952, -.01, 2.375)], [(2.62, 0, 2.70), (2.58, .30, 2.52), (2.58, 0, 2.42), (2.58, -.30, 2.52)], [(1.98, 0, 2.86), (1.96, .15, 2.66), (1.96, 0, 2.50), (1.96, -.15, 2.66)]], "steel")
            bolts(K, [(2.34, 2.92)], .05, .18, plain=True)

# ---- gate: lintel, ogive hood with a horn, red door --------------------------------------------------------------------------------
def hood(t, s, d=0.0):
    q = abs(s)
    ya, za = -1.80 - 1.16 * t, 1.30 - .12 * t - d * 1.5
    yb = -2.02 - .36 * t
    g = (1 - q) ** 1.2
    return V3((math.copysign((.60 + .04 * t - d * .8) * q ** .94, s), yb + (ya - yb) * g, max(za * (1 - q) ** 1.05, 0)))


N = 6
SS = [-1 + i / N for i in range(2 * N + 1)]
K.loft([[hood(i / 3, s) for s in SS] + [hood(i / 3 * .97, s, .08) for s in SS[::-1]] for i in range(4)], "iron")
for sg in (-1, 1):
    f = lambda u, v, sg=sg: hood(u, sg * (1 - v))
    patch(K, f, ((.20, .24), (.86, .22), (.88, .88), (.20, .82)), .05, "pale", 3, 4, .05, flip=-sg)
    K.tube([hood(1, sg * (1 - v), -.01) for v in (0, .25, .5, .75, 1)], [.075, .06, .06, .06, .08], "steel", 6, 7)
K.tube([hood(t, 0, -.015) for t in (0, .5, 1)], [.075, .06, .08], "edge", 6, 4)
with K.at(T(0, -2.90, 1.18), rz(-90)):
    thorn(K, .58, .26, .13, lean=.7)
    K.box((0, 0, .02), (.22, .16, .14), "iron", .03)
for i in range(7):
    x = (i - 3) * .155
    h = max(1.05 * (1 - min(abs(x) / .56, .95)), .08)
    K.cyl((x, -2.16, 0), (x, -2.16 - .22 * h, h), .085, "rust", n=6, bevel=.01)
K.box((0, -1.90, 1.40), (1.02, .24, .13), "steel", .04)
K.box((0, -2.28, .03), (1.0, .36, .06), "iron", .02)
K.finish(tris=(2000, 45000))
