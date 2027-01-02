from kit import *
from common_dark_eldar import *

K = Kit("dark-eldar", "bld_generator")
materials(K)
bold(K, plum=(62, 55, 88), fade=fader(("z", 2.35, 3.75)))
V3 = Vector


def orb(n, l, col):
    """Deep violet below, pale pink on top."""
    c, s, m, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeValToRGB")
    l.new(c.outputs["Object"], s.inputs[0]); l.new(s.outputs[2], m.inputs[0])
    m.inputs[1].default_value, m.inputs[2].default_value = 1.35, 2.50
    l.new(m.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0, srgb((112, 18, 180))
    e[1].position, e[1].color = 1, srgb((220, 160, 232))
    for p, q in ((.34, (172, 52, 222)), (.62, (216, 124, 238))):
        e.new(p).color = srgb(q)
    return r.outputs[0]


K.mat("orb", (210, 110, 235), rough=.22, bump=.04, glow=.36, dirt=0, wear=0, extra=orb)

# ---- pale ring: eight sides between eight claws, vents in the sides ----------------------------------------------------------
K.revolve([(1.44, 0), (1.47, .06), (1.42, .30), (1.26, .50), (1.18, .56), (1.02, .57, "iron"), (.98, .50, "iron")], "pale", 8, start=0)
c = cos(radians(22.5))
for k in range(8):
    with K.at(rz(22.5 + 45 * k)):
        with K.at(wall((0, -1.42 * c, .30), (0, -1.26 * c, .50), (0, -1, 0)), T(0, .0, 0)):
            p = [(-.27, -.075), (.27, -.075), (.23, .075), (-.23, .075)]
            frame(K, p, .055, .07, "pale")
            K.prism(p, -.02, .012, "black", 0)
            for y in (-.035, .035):
                K.box((0, y, .02), (.44, .035, .035), "rust", 0)
        with K.at(wall((0, -1.47 * c, .06), (0, -1.42 * c, .30), (0, -1, 0))):
            K.prism([(-.40, -.09), (.40, -.09), (.34, .07), (.12, .07), (.06, .0), (-.06, .0), (-.12, .07), (-.34, .07)], -.02, .05, "pale", .015)
    with K.at(rz(45 * k)):                                      # claw: wedge with a knife ridge
        K.loft([[(x, y * w, z * h) for y, z in ((-1, 0), (-1, .16), (-.38, .82), (0, 1), (.38, .82), (1, .16), (1, 0))] for x, w, h in ((1.10, .30, .60), (1.45, .29, .54), (1.70, .19, .34), (1.95, .08, .15), (2.19, .006, .012))], "pale")
        K.loft([[(x, -.03, z - .04), (x, 0, z + .06), (x, .03, z - .04)] for x, z in ((1.12, .62), (1.45, .55), (1.70, .35), (1.95, .16), (2.16, .03))], "edge")

# ---- skirt of dark blades over the machine, neck, cup ---------------------------------------------------------------------------
K.revolve([(1.02, .50), (.98, .60), (.84, .84), (.70, 1.06), (.62, 1.14)], "black", 24)
for M in radial(24, 7.5):
    with K.at(M):
        blade(K, [(1.10, .54), (1.00, .82), (.80, 1.12)], [(.92, .54), (.80, .82), (.66, 1.12)], .075, "plum", "steel", n=3, eo=.3, taper=.1)
for M in radial(24, 0):
    with K.at(M):
        K.box((.90, 0, .76), (.05, .10, .10), "steel", 0, ry(-32))
        K.box((.79, 0, .95), (.05, .08, .07), "rust", 0, ry(-32))
K.revolve([(.70, 1.06), (.80, 1.08), (.84, 1.14), (.80, 1.20), (.66, 1.22), (.66, 1.06)], "iron", 24, caps=False)
K.ball((0, 0, 1.74), .74, "orb", 24, 16)
S = lambda u, v: V3((.745 * cos(u) * cos(v), .745 * sin(u) * cos(v), 1.74 + .745 * sin(v)))
for k in range(8):                                              # pointed petals that hold the orb
    u = radians(45 * k + 22.5)
    P = [(u - .34, -.86), (u + .34, -.86), (u + .34, -.40), (u + .20, .20), (u, .78), (u - .20, .20), (u - .34, -.40)]
    pane(K, S, P, .075, "steel", step=2, rim=.88)
    Q = [(u + (x - u) * .56, -.46 + (y + .46) * .62) for x, y in P]
    pane(K, S, Q, .12, "plum", step=2, rim=.86)
    p = S(u, -.52) * 1.0
    n = (p - V3((0, 0, 1.74))).normalized()
    K.ball(p + n * .11, .05, "core", 6, 4)

# ---- the four arms -----------------------------------------------------------------------------------------------------------------
for k in range(4):
    with K.at(rz(90 * k)):
        # shoulder: bracket from the cup over the skirt
        blade(K, [(.62, 1.86), (.92, 1.86), (1.20, 1.66), (1.40, 1.44), (1.32, .92)], [(.62, 1.30), (.84, 1.38), (1.02, 1.24), (1.16, 1.06), (1.315, .915)], .24, "plum", "edge", n=9, eo=.24, taper=.3)
        a, b = between([(.62, 1.86), (.92, 1.86), (1.20, 1.66), (1.40, 1.44), (1.32, .92)], [(.62, 1.30), (.84, 1.38), (1.02, 1.24), (1.16, 1.06), (1.315, .915)], .36, .76, .16, .80)
        blade(K, a, b, .30, "pale", "pale", n=6, taper=.2)
        K.cyl((1.34, -.17, 1.42), (1.34, .17, 1.42), .13, "iron", n=10, bevel=.03)
        K.cyl((1.34, -.20, 1.42), (1.34, .20, 1.42), .06, "edge", n=8)
        # lower plate with three barbs
        slab(K, [(1.32, 1.50), (1.42, 1.20), (1.70, 1.17), (1.96, 1.13), (2.06, 1.26), (2.04, 1.40), (2.26, 1.42), (2.38, 1.56), (2.36, 1.72), (2.66, 1.86), (2.62, 2.10), (1.60, 1.95)], .17, "steel", .035)
        slab(K, [(1.46, 1.50), (1.52, 1.32), (1.86, 1.27), (1.90, 1.50), (2.18, 1.56), (2.20, 1.78), (1.70, 1.80)], .215, "iron", .02)
        # upper plate: plum with a sunk pale flash and bright edge
        para = [(1.30, 1.38), (2.62, 1.98), (3.00, 3.17), (2.88, 3.17), (2.06, 2.72), (1.50, 2.30)]
        slab(K, para, .23, "plum", .04)
        slab(K, [(2.58, 1.94), (2.66, 1.94), (3.02, 3.18), (2.94, 3.18)], .11, "edge", .02)
        slab(K, [(2.86, 3.24), (2.90, 3.12), (2.08, 2.67), (1.52, 2.25), (1.44, 2.30), (2.04, 2.77)], .28, "steel", .02)
        slab(K, [(1.28, 1.36), (1.44, 1.42), (2.64, 1.96), (2.60, 2.04), (1.40, 1.51)], .28, "steel", .02)
        A = [V3(p) for p in ((1.30, 1.38), (2.62, 1.98), (3.00, 3.17), (1.50, 2.30))]
        q = lambda a, b: tuple(A[0].lerp(A[1], a).lerp(A[3].lerp(A[2], a), b))[:2]
        slab(K, [q(.09, .13), q(.93, .13), q(.93, .89), q(.12, .86)], .262, "black", .01)
        slab(K, [q(.14, .20), q(.84, .19), q(.87, .40), q(.50, .43), q(.88, .62), q(.88, .83), q(.20, .79), q(.18, .59), q(.54, .59), q(.14, .39)], .325, "pale", .02)
        # the great blade and the small one
        blade(K, [(2.44, 2.86), (2.38, 3.18), (2.16, 3.66), (1.78, 4.14), (1.25, 4.53)], [(1.52, 2.24), (1.74, 2.82), (1.70, 3.36), (1.52, 3.92), (1.245, 4.52)], .30, "blade", "edge", n=15, eo=.34, ei=.20, taper=.7)
        blade(K, [(3.00, 3.12), (2.92, 3.42), (2.70, 3.68), (2.34, 3.90)], [(2.38, 2.86), (2.50, 3.16), (2.50, 3.46), (2.335, 3.89)], .24, "blade", "edge", n=9, eo=.36, ei=.18, taper=.7)
        bolts(K, [(2.02, 3.02), (1.98, 3.42), (2.66, 3.24)], .055, .13, plain=True)
        bolts(K, [(2.20, 1.72), (1.62, 1.42)], .045, .105, plain=True)
        with K.at(aim((2.80, 0, 2.48), (3.6, 0, 2.23))):         # lights in the outer edge
            for y in (-.36, .36):
                K.box((0, y, .015), (.07, .16, .05), "core", 0)
K.finish(tris=(2000, 15000))
