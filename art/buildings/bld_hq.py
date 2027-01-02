from kit import *
from common_dark_eldar import *

K = Kit("dark-eldar", "bld_hq")
materials(K, shade=lambda r, z: ((2.3, 4.5, r), (9.2, 12.0, z)))
C = cos(radians(22.5))

# ---- tower core: eight sides, a wall between every two ribs ----------------------------------------------------------
K.revolve([(2.30 / C, .0), (2.30 / C, .06), (2.16 / C, .10, "black"), (2.12 / C, .62, "black"), (2.05 / C, .72, "iron"), (1.80 / C, 3.30, "plum"),
           (1.98 / C, 3.36, "iron"), (1.98 / C, 3.50, "iron"), (1.80 / C, 3.60, "iron"), (.98 / C, 7.30, "plum"), (.90 / C, 7.40, "iron")], "iron", 8, start=22.5)
# collar
K.revolve([(1.0, 7.22), (1.24, 7.28), (1.30, 7.36), (1.30, 7.46), (1.22, 7.50, "iron"), (1.22, 7.62, "iron"), (1.28, 7.66), (1.22, 7.82), (1.02, 7.90), (.80, 7.84)], "pale", 32)
# neck with glowing slits
K.revolve([(.92, 7.80), (.92, 7.95), (.84, 8.02), (.78, 8.12), (.62, 8.9), (.52, 9.55), (.55, 9.62), (.62, 9.70), (.64, 9.80), (.60, 9.90), (.50, 9.94), (.48, 9.86)], "plum", 24)
K.ring((0, 0, 9.83), .60, .06, "iron", n=24, ns=6)
K.ring((0, 0, 8.03), .84, .05, "iron", n=24, ns=6)
for M in radial(12, 15):
    with K.at(M):
        K.tube([(.79, 0, 8.16), (.625, 0, 8.95), (.53, 0, 9.56)], [.044, .038, .03], "core", 6, 5)
for M in radial(12, 0):
    with K.at(M):
        K.tube([(.79, 0, 8.06), (.62, 0, 8.95), (.54, 0, 9.62)], [.06, .05, .045], "iron", 6, 5)


def orb(n, l, col):
    c, s, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMapRange")
    l.new(c.outputs["Object"], s.inputs[0]); l.new(s.outputs[2], r.inputs[0])
    r.inputs[1].default_value, r.inputs[2].default_value = 9.98, 10.42
    m = n.new("ShaderNodeMix"); m.data_type = "RGBA"
    l.new(r.outputs[0], m.inputs[0])
    m.inputs[6].default_value, m.inputs[7].default_value = srgb((150, 44, 190)), srgb((236, 158, 244))
    return m.outputs[2]


K.mat("orb", (200, 90, 225), rough=.25, bump=.03, glow=.55, dirt=0, wear=0, extra=orb)
K.ball((0, 0, 9.96), .52, "orb", 24, 9, half=True)

# ---- the eight walls -------------------------------------------------------------------------------------------------
hexa = lambda w, h, p, y=0: [(0, y - h / 2), (w / 2, y - h / 2 + p), (w / 2, y + h / 2 - p), (0, y + h / 2), (-w / 2, y + h / 2 - p), (-w / 2, y - h / 2 + p)]
for k in range(8):
    door = k in (0, 4)
    with K.at(rz(45 * k)):
        with K.at(wall((0, -1.80, 3.60), (0, -.98, 7.30), (0, -1, 0))):
            H = 1.895
            for s in (-1, 1):
                K.prism([(s * .27, -H + .5), (s * .56, -H + .5), (s * .49, -.45), (s * .27, -.45)], -.02, .06, "plum", .02)
                K.prism([(s * .27, -.36), (s * .485, -.36), (s * .40, .75), (s * .27, .75)], -.02, .05, "plum", .02)
                K.box((s * .43, -1.0, .06), (.13, .42, .06), "rust", .015)
                K.box((s * .40, .05, .05), (.10, .5, .06), "rust", .015)
            K.cyl((.46, -.62, .03), (.46, -.62, .11), .07, "iron", n=8)
            window(K, hexa(.32, 3.0, .24, -.06), .08, .15)
            for y in (-1.2, 1.05):
                for s in (-1, 1):
                    K.box((s * .26, y, .08), (.11, .10, .13), "steel", .025)
            K.prism([(-.62, -H + .02), (.62, -H + .02), (.58, -H + .30), (0, -H + .14), (-.58, -H + .30)], -.02, .10, "iron", .03)
        with K.at(wall((0, -2.05, .72), (0, -1.80, 3.30), (0, -1, 0))):
            H = 1.296
            for s in (-1, 1):
                K.prism([(s * .50, -H), (s * .84, -H), (s * .74, H), (s * .46, H)], -.02, .09, "plum", .025)
            # chevron
            K.prism([(0, .10), (.80, 1.27), (-.80, 1.27)], -.02, .15, "steel", .04)
            K.prism([(0, .36), (.60, 1.21), (-.60, 1.21)], .10, .20, "pale", .03)
            window(K, [(0, .76), (.18, 1.10), (-.18, 1.10)], .035, .25, "iron", ("violet",), depth=.22)
            if not door:
                K.prism([(-.42, -1.2), (.42, -1.2), (.40, .28), (.10, -.12), (-.10, -.12), (-.40, .28)], -.02, .05, "plum", .02)
                window(K, [(-.21, -.90), (.21, -.90), (0, -.36)], .055, .14, "iron", ("violet", "core"), .55)
                K.box((0, -1.08, .05), (.70, .06, .08), "iron", .015)
        if not door:                                            # plinth vent
            with K.at(wall((0, -2.12, .06), (0, -2.10, .66), (0, -1, 0))):
                frame(K, [(-.66, -.20), (.66, -.20), (.66, .20), (-.66, .20)], .17, .24, "pale")
                with K.at(T(0, 0, .09)):
                    louvres(K, 1.2, .28, 3)

# ---- ribs, buttresses, feet and the eight great blades ---------------------------------------------------------------
crescent_o = [(3.89, 9.78), (4.42, 8.55), (4.72, 7.30), (4.80, 6.25), (4.62, 5.35), (4.14, 4.78)]
crescent_i = [(3.86, 9.76), (3.98, 8.55), (3.82, 7.45), (3.40, 6.45), (2.95, 5.80), (3.00, 4.85)]
arm = [(2.30, 3.75), (2.62, 3.22), (3.96, 4.28), (4.06, 4.98), (3.55, 6.00), (2.85, 5.62), (2.34, 5.35)]
chisel_o = [(2.78, 2.52), (3.04, 2.86), (3.42, 3.16), (3.86, 3.58), (4.24, 4.28)]
chisel_i = [(2.76, 2.53), (2.76, 2.98), (3.12, 3.40), (3.66, 3.98), (4.22, 4.30)]
for k in range(8):
    with K.at(rz(22.5 + 45 * k)):
        # rib fin against the tower, with pale fields
        fin = [(1.75, 3.35), (2.52, 3.35), (2.42, 5.55), (1.78, 7.70), (1.42, 8.28), (1.22, 7.55), (1.05, 7.30)]
        slab(K, fin, .17, "iron", .03)
        slab(K, [(2.14, 5.05), (2.38, 5.45), (1.78, 7.58), (1.46, 8.00), (1.42, 7.30)], .25, "steel", .04)
        slab(K, [(2.12, 5.35), (2.25, 5.55), (1.73, 7.33), (1.55, 7.55), (1.54, 7.25)], .30, "pale", .02)
        K.tube([(1.40, 0, 8.24), (1.79, 0, 7.66), (2.20, 0, 6.35), (2.44, 0, 5.45)], [.05, .075, .075, .06], "bright", 6, 8, flat=1.4)
        # arm: thick plate, sunk dark field, pale chisel end
        slab(K, arm, .26, "steel", .05)
        fld = [(2.52, 3.98), (2.84, 3.66), (3.72, 4.36), (3.66, 4.95), (3.28, 5.42), (2.58, 5.12)]
        for s in (-1, 1):
            with K.at(scale(1, -s, 1), T(0, -.135, 0), rx(90)):
                K.sweep([(p[0], p[1], 0) for p in fld], [(-.05, -.05), (.05, -.05), (.05, .03), (0, .06), (-.05, .03)], "iron", closed=True)
                K.prism(fld, -.025, .012, "black", .005)
                K.prism([(2.60, 4.02), (2.86, 3.80), (3.58, 4.40), (3.54, 4.66), (2.66, 4.44)], 0, .05, "night", .02)
        blade(K, chisel_o, chisel_i, .30, "bright", "edge", n=10, taper=1)
        # crescent with a dark fuller
        blade(K, crescent_o, crescent_i, .24, n=16, taper=.7)
        a, b = between(crescent_o, crescent_i, .42, .62, .18, .80)
        blade(K, a, b, .27, "iron", "iron", n=9, taper=.4)
        blade(K, [(4.70, 5.60), (4.72, 5.18), (4.62, 4.66)], [(4.34, 5.30), (4.44, 5.00), (4.60, 4.65)], .16, "edge", n=5)
        bolts(K, [(4.40, 7.05), (4.12, 5.50)], .10, .115)
        bolts(K, [(3.90, 4.62)], .06, .13)
        # buttress and claw foot
        buttress(K, [(2.22, 3.65), (2.32, 2.75), (2.50, 1.85), (2.86, 1.05), (3.20, .50)], (.90, .92, 1.0, 1.12, 1.05), (.34, .40, .48, .56, .54), 4)
        claw_foot(K, [(2.80, 1.52), (3.22, 1.42), (3.62, 1.06), (4.05, .52), (4.74, .06)], [(2.70, .0), (3.10, .0), (3.45, .06), (3.95, .12), (4.72, .04)], .56,
                  [(3.22, 1.02), (3.52, .72), (3.15, .5)])

# ---- the four claws round the orb ------------------------------------------------------------------------------------
co = [(1.00, 13.10), (1.62, 12.20), (1.98, 11.10), (1.80, 10.25), (1.66, 9.50), (1.36, 8.62)]
ci = [(.985, 13.08), (1.20, 12.10), (1.40, 11.20), (1.27, 10.40), (1.16, 9.70), (1.26, 8.68)]
for k in range(4):
    with K.at(rz(90 * k)):
        blade(K, co, ci, .20, n=18, taper=.7)
        a, b = between(co, ci, .42, .64, .16, .70)
        blade(K, a, b, .235, "iron", "iron", n=9, taper=.4)
        bolts(K, [(1.68, 11.0)], .08, .10)
        blade(K, [(1.84, 10.55), (1.98, 10.15), (1.96, 9.70)], [(1.62, 10.20), (1.78, 9.98), (1.94, 9.69)], .14, "edge", n=5)
        slab(K, [(.48, 9.02), (.95, 9.00), (1.42, 9.10), (1.50, 9.72), (.95, 9.62), (.50, 9.42)], .24, "iron", .035)
        for s in (-1, 1):
            slab(K, [(.68, 9.12), (1.08, 9.13), (1.12, 9.50), (.70, 9.38)], .05, "black", .01, s * .125)

# ---- two gates: flared ogive hoods with a horn on the prow -----------------------------------------------------------
def hood(t, s, d=0.0):
    """t 0 at the tower .. 1 at the prow; s -1 .. 1 across; d = inwards."""
    q = abs(s)
    ya, za = -1.80 - 2.0 * t, 2.95 - .50 * t - .10 * sin(pi * t) - d * 2.2
    w = 1.10 + .12 * t - d * .8
    yb = -2.0 - 1.15 * t
    g = (1 - q) ** 1.3
    return Vector((math.copysign(w * q ** .92, s), yb + (ya - yb) * g, max(za * (1 - q) ** (1.22 + .25 * t), 0)))


for k in (0, 180):                                              # the front one stands 1.45 up, where the units come out
    with K.at(rz(k), T(0, -.35, 1.45) if k == 0 else Matrix()), (K.group("hood", at=(.44, .56), way="rise") if k == 0 else K.at(Matrix())):
        N = 8
        S = [-1 + i / N for i in range(2 * N + 1)]
        L = []
        for i in range(6):
            t = i / 5
            L.append([hood(t, s) for s in S] + [hood(t * .97, s, .15) for s in S[::-1]])
        K.loft(L, "plum")
        for sg in (-1, 1):
            f = lambda u, v, sg=sg: hood(u, sg * (1 - v))
            patch(K, f, ((.12, .22), (.90, .30), (.90, .86), (.12, .86)), .07, "pale", 5, 5, .06, flip=-sg)
            K.tube([hood(1, sg * (1 - v), -.02) for v in (0, .2, .4, .6, .8, 1)], [.10, .09, .085, .085, .09, .11], "steel", 6, 10)
            K.tube([hood(.95, sg * (1 - v), .10) for v in (0, .2, .4, .6, .8, 1)], .06, "iron", 5, 8)
        K.tube([hood(t, 0, -.03) for t in (0, .33, .66, 1)], [.10, .09, .09, .12], "steel", 6, 8)
        top = hood(1, 0)
        with K.at(rz(-90)):                                     # the horn is a small blade in the plane of the ridge
            x, z = -top.y, top.z
            blade(K, [(x - .10, z + 1.25), (x + .16, z + .80), (x + .22, z + .35), (x + .12, z - .20)], [(x - .11, z + 1.24), (x - .06, z + .78), (x - .10, z + .30), (x - .30, z - .02)], .20, n=9)
            blade(K, [(x - .05, z + .14), (x + .20, z + .02), (x + .42, z - .34)], [(x - .05, z - .18), (x + .12, z - .16), (x + .41, z - .35)], .18, "edge", n=5)
        if k == 0:
            gate_rods(K, 2.05, 1.9, -2.95, .08, 9, -.25)
            continue
        # ribbed curtain inside
        for i in range(13):
            x = (i - 6) * .158
            q = min(abs(x) / 1.05, .97)
            h = max(2.2 * (1 - q) ** 1.2, .10)
            K.cyl((x, -2.75, 0), (x, -2.75 - .30 * h / 2.2, h), .10, "rust", n=6, bevel=.01)
        K.box((0, -2.85, .05), (2.1, .75, .10), "iron", .03)

K.finish()
