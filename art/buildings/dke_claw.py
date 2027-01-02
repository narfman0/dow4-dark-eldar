"""Dark Eldar bone claw: beast pens (8 in a ring, on short feet), gate (3 on shafts), cover (6 on shafts).
Local frame: the horn leans to +x, the louvred back looks to -x; z 0 = ground, tip at (1.63, 0, 5.23)."""
from kit import *
from common_dark_eldar import *

V3 = Vector


def claw_materials(K, k=1.0):
    """k = height scale of the claws in this building (the lilac tint sits round the gems, by height)."""
    def tint(n, l, col):
        c, s = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
        l.new(c.outputs["Object"], s.inputs[0])
        r = n.new("ShaderNodeValToRGB")
        m = n.new("ShaderNodeMapRange")
        l.new(s.outputs[2], m.inputs[0])
        m.inputs[1].default_value, m.inputs[2].default_value = 0, 4 * k
        l.new(m.outputs[0], r.inputs[0])
        e = r.color_ramp.elements
        e[0].position, e[0].color = 0, (0, 0, 0, 1)
        e[1].position, e[1].color = 1, (0, 0, 0, 1)
        for p, v in ((.20, .12), (.30, .34), (.365, .75), (.48, .62), (.60, .22), (.69, .72), (.78, .30), (.85, 0)):
            e.new(p).color = (v, v, v, 1)
        x = n.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MIX"
        l.new(r.outputs[0], x.inputs[0]); l.new(col, x.inputs[6]); x.inputs[7].default_value = srgb((172, 118, 186))
        # long dark streaks and a stained band low on the shaft, broken by the same streaks
        st, no, mr = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange")
        st.inputs["Scale"].default_value = (5.5, 5.5, .55)
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.0, 3
        l.new(c.outputs["Object"], st.inputs["Vector"]); l.new(st.outputs["Vector"], no.inputs["Vector"]); l.new(no.outputs[0], mr.inputs[0])
        for i, v in enumerate((.50, .68, 0, .62)):
            mr.inputs[i + 1].default_value = v
        ba, wa = n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
        wa.operation = "MULTIPLY_ADD"; l.new(no.outputs[0], wa.inputs[0]); wa.inputs[1].default_value = 1.1; l.new(s.outputs[2], wa.inputs[2])
        ba.operation = "COMPARE"; l.new(wa.outputs[0], ba.inputs[0]); ba.inputs[1].default_value, ba.inputs[2].default_value = -.72, .13
        mx, ha = n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
        ha.operation = "MULTIPLY"; l.new(ba.outputs[0], ha.inputs[0]); ha.inputs[1].default_value = .42
        mx.operation = "MAXIMUM"; l.new(mr.outputs[0], mx.inputs[0]); l.new(ha.outputs[0], mx.inputs[1])
        y = n.new("ShaderNodeMix"); y.data_type, y.blend_type = "RGBA", "MIX"
        l.new(mx.outputs[0], y.inputs[0]); l.new(x.outputs[2], y.inputs[6]); y.inputs[7].default_value = srgb((104, 82, 102))
        return y.outputs[2]
    K.mat("bone", (174, 167, 171), low=(138, 129, 135), high=(210, 203, 208), rough=.5, scale=.8, dirt=1, wear=1, grain=(2.2, 2.2, .22), extra=tint)
    K.mat("rim", (188, 182, 187), low=(160, 152, 158), high=(220, 214, 220), rough=.42, scale=.9, dirt=.8, wear=1)
    K.mat("neck", (104, 95, 104), low=(66, 57, 68), high=(172, 162, 174), rough=.55, scale=1.8, dirt=.9, wear=1)
    K.mat("horn", (168, 166, 174), low=(128, 125, 134), high=(206, 204, 213), rough=.38, bump=.35, scale=.8, dirt=.8, wear=0, grain=(3, 3, .4))
    K.mat("ridge", (196, 194, 204), low=(166, 163, 174), rough=.32, scale=1.2, wear=0, dirt=.3)
    K.mat("dark", (48, 39, 51), low=(30, 24, 33), high=(120, 104, 126), rough=.5, metal=.1, scale=1.8, wear=1)
    K.mat("glow", (170, 52, 200), low=(142, 38, 176), high=(206, 100, 230), rough=.3, bump=.05, glow=.8, dirt=0, wear=0)
    K.mat("heart", (230, 150, 242), low=(216, 124, 234), high=(246, 190, 252), rough=.3, bump=.05, glow=.8, dirt=0, wear=0)


def loop(xf, xb, w, z, n, slope=0.0, vee=0.0, peak=0.0, p=.80, flute=0.0):
    """Section from xb (back) to xf (front), half width w. slope lowers the front (-) or lifts it, vee = a chevron that
    dips at the middle of the front, peak = one that rises at the middle of the back."""
    c, r, L = (xf + xb) / 2, (xf - xb) / 2, []
    for i in range(n):
        a = 2 * pi * i / n
        k = 1 + flute * cos(a * 6)
        x, y = spow(cos(a), p) * k, spow(sin(a), p) * k
        q = abs(((a / pi + .5) % 1) - .5) * 2                   # 0 at front and back .. 1 at the sides
        L.append((c + r * x, w * y, z + slope * x - (vee if cos(a) > 0 else -peak) * (1 - q)))
    return L


def collar(K, xf, xb, w, z, h, n, vee, peak, mat="rim"):
    """Chevron band: flat face with a sharp lip above, sunk back under it. h = height of the face."""
    f = lambda d, zz, k=1: (xf + d, xb - d, w + d, zz, 0, vee * k, peak * k)
    rows = [f(-.06, z - .02, .7), f(.035, z, .8), f(.05, z + h * .62), f(.095, z + h * .78, 1.1), f(.085, z + h, 1.15), f(-.05, z + h * .92, 1.0)]
    stack(K, rows if n > 12 else [rows[0], rows[1], rows[3], rows[4], rows[5]], mat, n)


def stack(K, rows, mat, n, **kw):
    """Loft through rows (xf, xb, w, z[, slope[, vee]])."""
    K.loft([loop(*r[:4], n, *r[4:], **kw) for r in rows], mat)


def hoop(K, S, a0, a1, z, h, out, mat, n=6, vee=0.0, sink=.05):
    """Bar h high, `out` proud, round the skin S(angle, z) from angle a0 to a1 (degrees)."""
    L = []
    for i in range(n + 1):
        a = radians(a0 + (a1 - a0) * i / n)
        zz = z - vee * (1 - abs(2 * i / n - 1))
        p, N = _nrm(S, a, zz)
        L.append([p - N * sink + V3((0, 0, -h * .5)), p + N * out * .75 + V3((0, 0, -h * .5)), p + N * out + V3((0, 0, h * .05)), p + N * out * .45 + V3((0, 0, h * .5)), p - N * sink + V3((0, 0, h * .5))])
    K.loft(L, mat)


def _nrm(S, u, v):
    e = 1e-3
    N = (V3(S(u + e, v)) - V3(S(u - e, v))).cross(V3(S(u, v + e)) - V3(S(u, v - e)))
    N.z = 0
    return V3(S(u, v)), N.normalized()


def skin(xf, xb, w, p=.80):
    """S(angle, z) of an upright body; xf, xb, w = number or function of z."""
    f = lambda q, z: q(z) if callable(q) else q

    def S(a, z):
        F, B = f(xf, z), f(xb, z)
        return V3(((F + B) / 2 + (F - B) / 2 * spow(cos(a), p), f(w, z) * spow(sin(a), p), z))
    return S


def gem(K, x, y, z, r, s, lod):
    """Faceted stone in a bone bezel on the side s of the claw."""
    n = 8
    with K.at(aim((x, s * y, z), (x, s * (y + 1), z)), scale(.92, 1.12, 1)):
        bz = [(r * 1.30, -.10), (r * 1.30, .03), (r * 1.16, .08), (r * .95, .03)]
        K.revolve(bz if lod else [bz[0], bz[1], (r * 1.04, .075)], "rim", 14 if lod else n, start=22.5)
        K.revolve([(r * 1.0, .0), (r * .98, .07), (r * .80, .125), (r * .62, .145), (r * .56, .175, "heart"), (r * .28, .205, "heart")] if lod else
                  [(r * 1.0, .05), (r * .80, .125), (r * .60, .15), (r * .30, .20, "heart")], "glow", n, start=22.5)


def claw(K, shaft=False, lod=2):
    """lod 0 = lean (about 2,000 triangles), 2 = full."""
    n = (12, 16, 24)[lod]
    fl = 0 if lod == 0 else .035
    # ---- foot: a bell on the ground, or a long shaft that goes below it; its lip slants down towards the front
    if shaft:
        stack(K, [(.60, -.44, .43, -1.86), (.62, -.47, .455, -1.72), (.58, -.45, .42, -1.42)], "bone", n, flute=fl)
        stack(K, [(.53, -.40, .385, -1.50)][:lod] + [(.545, -.42, .40, -1.45 if lod == 0 else -1.38), (.52, -.41, .385, -.60, -.05), (.49, -.38, .345, .12, -.34)], "bone", n, flute=fl)
        lip, z0 = [(.46, -.38, .33, .06, -.36), (.525, -.43, .375, .10, -.38), (.535, -.435, .38, .22, -.39), (.575, -.475, .42, .27, -.40), (.565, -.465, .41, .36, -.41), (.40, -.34, .28, .33, -.38)], .0
    else:
        stack(K, [(.60, -.46, .50, 0), (.62, -.48, .52, .06), (.58, -.45, .48, .16), (.52, -.42, .43, .22), (.47, -.41, .39, .42, -.16)], "bone", n, flute=fl)
        lip, z0 = [(.45, -.40, .37, .38, -.20), (.52, -.45, .42, .42, -.22), (.53, -.455, .425, .52, -.24), (.575, -.50, .47, .56, -.25), (.565, -.49, .46, .65, -.26), (.38, -.34, .30, .62, -.22)], .34
    stack(K, lip if lod else [lip[0], lip[1], lip[3], lip[4], lip[5]], "rim", n)
    if lod:                                                     # cracks in the bone
        S = skin(lambda z: .53 - .02 * (z + 1.4), lambda z: -.42, lambda z: .39 - .012 * (z + 1.4)) if shaft else skin(lambda z: .60 - .22 * z, lambda z: -.46 + .10 * z, lambda z: .50 - .25 * z)
        for a, z1, ln in ((158, -.12, 1.15), (214, -.45, .8), (92, -.70, .75), (-84, -.35, .95), (28, -.62, .7)) if shaft else ((150, .33, .20), (215, .34, .22)):
            q = [S(radians(a + d), z1 - ln * t) for d, t in ((0, 0), (5, .35), (-3, .7), (2, 1))]
            K.tube(q, [.004, .030, .022, .004], "neck", 5, 5)
    # ---- neck with the glowing pit on its front
    core = skin(lambda z: .42 + (.06 - .42) * min(max((z - z0) / (1.25 - z0), 0), 1.1) ** 1.25, lambda z: -.33 - .05 * z, lambda z: .31 - .06 * max(z, 0), .9)
    zs = [z0 - .22 + (1.40 - z0 + .22) * i / (3 if lod == 0 else 8) for i in range(4 if lod == 0 else 9)]
    K.loft([[core(2 * pi * i / n, z) for i in range(n)] for z in zs], "neck")
    leaf = lambda k: [((u * k), z0 + .04 + (1.20 - z0) * (.46 + (v - .46) * (1 - (1 - k) * .62))) for u, v in ((0, 0), (.52, .10), (.86, .34), (.80, .60), (.46, .86), (0, 1), (-.46, .86), (-.80, .60), (-.86, .34), (-.52, .10))]
    st = 1 if lod == 0 else 2
    rim_on(K, core, leaf(1.12), .085, .075, "rim", step=st)
    pane(K, core, leaf(1.02), .026, "glow", step=1, rim=.96)
    pane(K, core, leaf(.56), .046, "heart", step=1, rim=.9)
    for i, z in enumerate((.80, .96) if lod else ()):           # sinews behind
        hoop(K, core, 118, 242, z, .075, .04, "neck" if i else "bone", 5, vee=.04)
    # ---- lower joint: louvres of light behind, dark works in front
    xb = lambda z: -.44 - .07 * sin(pi * min(max((z - 1.2) / 1.2, 0), 1))
    J = skin(.075, xb, .275)
    stack(K, [(.075, xb(z), .275, z) for z in ((1.26, 2.42) if lod == 0 else (1.26, 1.8, 2.42))], "dark", n)
    stack(K, [(.04, -.40, .24, 1.12, 0, -.06, -.03), (.125, -.50, .32, 1.16, 0, -.08, -.04), (.14, -.53, .335, 1.30, 0, -.09, -.05), (.05, -.42, .25, 1.36, 0, -.10, -.05)], "rim", n)
    patch(K, J, (radians(104), radians(256), 1.52, 2.32), .02, "glow", 6 if lod else 4, 1, .02)
    if lod:                                                     # the brightest part low in the light
        patch(K, J, (radians(128), radians(232), 1.60, 2.26), .040, "heart", 5, 1, .05)
    patch(K, J, (radians(108), radians(252), 1.27, 1.50), .10, "bone", 6 if lod else 4, 2 if lod else 1, .05)
    m = 3
    for i in range(m):
        z = 1.60 + (i + .5) * .72 / m
        hoop(K, J, 100, 260, z, .72 / m * .46, .15, "rim", 8 if lod else 3, vee=.07)
    for s in (-1, 1):                                           # cheek posts between light and works, claw plates in front
        a = 90 * s
        patch(K, J, (radians(a - 13), radians(a + 13), 1.55, 2.40), .085, "bone", *((2, 3) if lod else (1, 1)), .03)
        patch(K, J, ((radians(s * 6), 1.38), (radians(s * 62), 1.40), (radians(s * 62), 1.62), (radians(s * 6), 1.52)), .07, "bone", 2 if lod else 1, 1, .03, flip=s)
        if lod:
            for u, r in ((22, .034), (40, .026), (56, .032)):
                K.tube([J(radians(u * s), 1.5) , J(radians((u + 5) * s), 1.8) * 1.0 + V3((.03, 0, 0)), J(radians((u - 4) * s), 2.1) + V3((.02, 0, 0)), J(radians(u * s), 2.42)], r, "neck", 6, 6)
            K.box(J(radians(30 * s), 1.86) + V3((.02, 0, 0)), (.09, .14, .12), "neck", 0, rz(30 * s))
            K.box(J(radians(30 * s), 1.86) + V3((.045, 0, 0)), (.07, .07, .05), "heart", 0, rz(30 * s))
        else:
            for u in (32,):
                p = J(radians(u * s), 1.95)
                K.box(p, (.07, .11, .80), "neck", 0, rz(u * s))
    # ---- chevron collar, upper joint, its collar
    collar(K, .085, -.47, .275, 2.34, .27, n, .16, .06)
    U = skin(lambda z: .05 - .03 * (z - 2.5), lambda z: -.46, lambda z: .265 - .05 * (z - 2.5) - .02 * sin(pi * (z - 2.5)))
    K.loft([[U(2 * pi * i / n, z) for i in range(n)] for z in (2.40, 2.95, 3.42)], "bone")
    if lod:
        for s in (-1, 1):                                       # long plates that leave a seam before and behind
            patch(K, U, (radians(90 + s * 100 - 34 * 1.0), radians(90 + s * 100 + 34), 2.64, 3.20), .035, "bone", 3, 3, .03)
        for a, z1, ln in ((172, 3.12, .32), (196, 2.98, .24), (10, 3.10, .30)):
            K.tube([U(radians(a), z1) + V3((-.036 if a > 90 else .036, 0, 0)), U(radians(a + 3), z1 - ln * .5) + V3((-.04 if a > 90 else .04, 0, 0)), U(radians(a - 1), z1 - ln) + V3((-.036 if a > 90 else .036, 0, 0))], [.004, .013, .004], "neck", 5, 4)
    collar(K, .03, -.485, .235, 3.20, .25, n, .17, .10)
    for s in (-1, 1):
        gem(K, -.20, .30, 1.46, .205, s, lod)
        gem(K, -.21, .255, 2.82, .165, s, lod)
    # ---- horn: hollow underside, sharp bright back
    C, Rh = [(-.23, 3.28), (-.15, 3.78), (.06, 4.27), (.42, 4.69), (.95, 5.02), (1.63, 5.23)], [.225, .195, .158, .112, .064, .004]
    m, k = (9, 7) if lod == 0 else (20, 12)
    A, B = [], []
    for i in range(m + 1):
        t = i / m
        c, d = spline(C, t), (spline(C, min(t + .02, 1)) - spline(C, max(t - .02, 0))).normalized()
        o = V3((-d.y, d.x))                                     # outwards = the back of the curve
        r = max(spline([(x, 0) for x in Rh], t)[0], .003)
        if lod == 2 and .04 < t < .5:                           # growth rings at the root
            r *= 1 + .06 * (i % 2) * (1 - t * 1.8)
        A.append([(c.x + o.x * a * r, b * r, c.y + o.y * a * r) for a, b in ((1.10 * cos(2 * pi * j / k), .90 * sin(2 * pi * j / k)) for j in range(k))])
        B.append([(c.x + o.x * a * r, b * r, c.y + o.y * a * r) for a, b in ((.88, -.34), (1.30, 0), (.88, .34))])
    K.loft(A, "horn")
    K.loft(B, "ridge")
