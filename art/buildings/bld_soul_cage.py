from kit import *
from common_dark_eldar import *

K = Kit("dark-eldar", "bld_soul_cage")
materials(K)
bold(K, plum=(62, 56, 84), fade=fader(("z", 5.6, 8.0), ("r", 2.5, 3.0)))
K.mat("lav", (112, 105, 122), low=(78, 73, 86), high=(196, 190, 206), rough=.42, metal=.1, scale=1)
K.mat("bronze", (108, 86, 72), low=(66, 53, 45), high=(196, 162, 136), rough=.5, metal=.1, scale=2)
V3 = Vector


def soul(n, l, col):
    """Pale pink light in the tank, deep violet in its dome."""
    c, s, m, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeValToRGB")
    l.new(c.outputs["Object"], s.inputs[0]); l.new(s.outputs[2], m.inputs[0])
    m.inputs[1].default_value, m.inputs[2].default_value = 2.3, 6.3
    l.new(m.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0, srgb((186, 74, 214))
    e[1].position, e[1].color = 1, srgb((112, 14, 186))
    for p, q in ((.25, (222, 122, 236)), (.60, (214, 104, 236)), (.80, (166, 40, 216))):
        e.new(p).color = srgb(q)
    return r.outputs[0]


K.mat("soul", (214, 110, 236), rough=.25, bump=.04, glow=.42, dirt=0, wear=0, extra=soul)

# ---- tank in its cage ----------------------------------------------------------------------------------------------------------
K.revolve([(1.26, 2.2), (1.28, 5.10), (1.18, 5.52), (.92, 5.95), (.58, 6.28)], "soul", 16)
K.revolve([(.45, .92), (.95, 1.10), (1.30, 1.55), (1.40, 1.92), (1.58, 2.0, "iron"), (1.62, 2.12, "iron"), (1.58, 2.34, "iron"), (1.44, 2.42, "iron"), (1.20, 2.40, "iron")], "black", 16)
for z in (2.98, 3.62, 4.26, 4.90):
    K.ring((0, 0, z), 1.32, .10, "iron", n=16, ns=6, flat=1.1)
bar = [(1.31, 2.3), (1.33, 5.10), (1.23, 5.55), (.96, 6.00), (.56, 6.36)]
for M in radial(4, 45):
    with K.at(M):
        K.sweep([(r, 0, z) for r, z in bar], [(.06, -.13), (-.08, -.13), (-.16, -.05), (-.16, .05), (-.08, .13), (.06, .13)], "iron", up=(0, 1, 0))
        K.loft([[(r + .15, -.04, z), (r + .235, 0, z), (r + .15, .04, z)] for r, z in bar], "edge")
# ---- neck, crystal, the two antennae -------------------------------------------------------------------------------------------
K.revolve([(.78, 6.12), (.70, 6.24), (.56, 6.62), (.42, 7.34), (.38, 7.60), (.50, 7.66, "pale"), (.54, 7.74, "pale"), (.48, 7.82, "pale"), (.30, 7.82, "pale")], "plum", 8, start=22.5)
for M in radial(8):
    with K.at(M):
        K.tube([(.66, 0, 6.20), (.53, 0, 6.62), (.38, 0, 7.60)], [.06, .045, .035], "steel", 5, 2)
K.revolve([(.30, 7.78), (.35, 7.96), (.22, 8.22), (.012, 8.52)], "core", 6)
for s in (-1, 1):
    K.tube([(s * .36, 0, 7.36), (s * .62, 0, 7.34), (s * .75, 0, 7.52)], .055, "iron", 5, 3)
    with K.at(T(s * .75, 0, 0)):
        K.revolve([(.05, 7.42), (.14, 7.52), (.15, 7.60), (.15, 7.70), (.135, 7.71, "rust"), (.135, 7.88, "rust"), (.15, 7.89), (.15, 7.98), (.07, 8.08), (.05, 8.12)], "pale", 8)
        K.tube([(0, 0, 8.08), (0, 0, 9.68)], [.034, .008], "steel", 4, 1)


def skull(K):
    """Long war-mask skull, the face along +x at the origin (brow line), 1.6 high, .9 wide."""
    K.ball((-.42, 0, .22), (.66, .56, .52), "pale", 12, 7)
    Z = [(.52, .40, .00), (.34, .52, .16), (.14, .57, .22), (-.02, .50, .19), (-.22, .40, .17), (-.42, .34, .20), (-.70, .27, .24), (-1.02, .16, .27), (-1.38, .012, .30)]
    U_ = (-1, -.6, -.2, .2, .6, 1)
    X = lambda u, w, x: x - .42 * abs(u) ** 2 * (w / .57) ** 1.3
    K.loft([[(X(u, w, x), u * w, z) for u in U_] + [(X(u, w, x) - .16 * min(1, w * 3), u * w * .92, z) for u in U_[::-1]] for z, w, x in Z], "pale")
    for m in (-1, 1):                                           # slit eyes under a brow, teeth slots
        K.loft([[(x + dx, m * y, z + dz) for dx, dz in ((.0, h), (.035, 0), (.0, -h), (-.12, 0))] for y, z, x, h in ((.06, -.08, .222, .03), (.24, -.04, .175, .11), (.46, .09, -.02, .04))], "black")
        K.tube([(.23, m * .02, .02), (.19, m * .24, .09), (-.06, m * .50, .20)], [.045, .065, .03], "pale", 5, 4)
    for y, a, b in ((-.15, -.28, -.82), (0, -.24, -.98), (.15, -.28, -.82)):
        K.loft([[(x + .022 - .9 * y * y, y + w, z) for w in (-h, h)] + [(x - .09, y + h, z), (x - .09, y - h, z)] for z, x, h in ((a, .185, .024), ((a + b) / 2, .222, .058), (b, .262, .014))], "black")


crown_o = [(1.20, 5.10), (2.10, 5.20), (2.12, 5.80), (2.08, 6.50), (2.38, 7.30), (2.30, 8.00), (1.80, 8.68)]
crown_i = [(1.10, 5.60), (1.42, 5.85), (1.60, 6.20), (1.68, 6.70), (1.86, 7.26), (1.92, 7.86), (1.79, 8.66)]
for k in range(4):
    with K.at(rz(90 * k)):
        # ---- column: plum slab with straps, pale plate, crown horn and its hook to the neck
        slab(K, [(1.16, 2.02), (1.92, 2.02), (1.98, 3.4), (2.04, 5.05), (1.16, 5.35)], .40, "plum", .06)
        slab(K, [(1.62, 2.10), (2.02, 2.10), (2.10, 3.4), (2.14, 5.0), (1.98, 5.0), (1.86, 3.4)], .22, "steel", .04)
        for z in (2.72, 3.36, 4.00):
            slab(K, [(1.36, z), (2.00, z + .30), (2.02, z + .46), (1.36, z + .16)], .50, "steel", .03)
        slab(K, [(1.12, 4.62), (2.16, 4.42), (2.24, 5.00), (2.12, 5.62), (1.46, 5.92), (1.02, 5.98)], .32, "lav", .05)
        bolts(K, [(1.94, 4.72), (1.94, 5.38), (1.34, 5.40)], .07, .16, "rust", plain=True)
        blade(K, crown_o, crown_i, .42, "blade", "edge", n=15, eo=.34, ei=.20, taper=.6)
        blade(K, [(1.62, 6.62), (1.10, 6.78), (.92, 7.02), (.84, 7.42)], [(1.70, 6.02), (1.02, 6.22), (.66, 6.60), (.83, 7.40)], .30, "blade", "edge", n=8, eo=.26, taper=.5)
        blade(K, [(1.98, 7.36), (1.78, 7.36), (1.68, 7.62)], [(1.90, 6.90), (1.64, 7.02), (1.67, 7.61)], .20, "steel", "edge", n=4)
        bolts(K, [(1.86, 6.30), (2.08, 7.16)], .065, .15, plain=True)
        # ---- lower hook, black at the root and bright at the tip
        blade(K, [(1.86, 2.26), (2.56, 2.18), (3.04, 2.42), (3.02, 3.12), (2.84, 3.66), (2.56, 4.12)], [(1.86, 2.84), (2.30, 2.84), (2.56, 2.94), (2.62, 3.24), (2.62, 3.66), (2.55, 4.10)], .34, "blade", "edge", n=11, eo=.30, taper=.6)
        bolts(K, [(2.74, 2.66)], .075, .15, plain=True)
        # ---- skull, leg, foot blade
        with K.at(T(2.74, 0, 1.96), scale(1.06, 1.12, 1.0)):
            skull(K)
        lamellae(K, [(1.10, 1.45), (1.80, 1.30), (2.40, .98), (3.05, 1.12), (3.42, 1.08)], (.50, .56, .58, .50, .40), (.46, .50, .50, .44, .36), 6, "iron", "steel")
        blade(K, [(2.92, 1.62), (3.42, 1.42), (3.98, .98), (4.46, .52), (4.55, -.06)], [(3.02, .98), (3.40, .70), (3.84, .46), (4.22, .30), (4.52, -.07)], .46, "pale", "edge", n=11, eo=.24, ei=.12, taper=.7)
        bolts(K, [(3.36, 1.12), (3.92, .68)], .07, .20, plain=True)
    with K.at(rz(45 + 90 * k)):
        # ---- pale machine block under the tank between two legs
        K.loft([[(r, -w, z0), (r, w, z0), (r, w * .8, z1), (r, -w * .8, z1)] for r, w, z0, z1 in ((.90, .62, 1.10, 2.0), (1.62, .56, 1.12, 1.96), (1.82, .40, 1.24, 1.72))], "pale")
        with K.at(wall((1.80, 0, 1.28), (1.80, 0, 1.68), (1, 0, 0))):
            frame(K, rect(.50, .30), .07, .08, "steel")
            K.box((0, 0, .02), (.46, .26, .05), "black", 0)
            for y in (-.06, .06):
                K.box((0, y, .05), (.42, .06, .04), "rust", 0)
        slab(K, [(1.10, 1.92), (1.70, 1.92), (1.70, 2.06), (1.10, 2.06)], .70, "steel", .03)
        # ---- track of bronze links slung from leg to leg
        P = [(1.62, -1.62, 1.22), (1.40, -1.20, .62), (1.24, -.62, .26), (1.18, 0, .14), (1.24, .62, .26), (1.40, 1.20, .62), (1.62, 1.62, 1.22)]
        n = 13
        for i in range(n):
            a, b = spline(P, i / n), spline(P, (i + 1) / n)
            with K.at(aim(a, b, up=(1, 0, 0)), T(0, 0, (b - a).length / 2)):
                K.box((0, 0, 0), (.15, .34, (b - a).length * .74), "bronze", 0)
                K.box((0, 0, (b - a).length * .5), (.09, .20, (b - a).length * .5), "black", 0)
K.finish(tris=(2000, 15000))
