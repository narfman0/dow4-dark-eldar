"""Shared Dark Eldar parts: colours, blades, claws, skin patches, windows, buttresses, skull masks."""
from stagekit import *


def materials(K, crimson=False, shade=None, plum=(84, 73, 106)):
    """shade(r, z) -> ((dark, light, r or z), ...): steel goes from dark at its root to bright at its tips, over the
    distance from the z axis and / or the height; the brightest wins."""
    def fade(n, l, col):
        if not shade:
            return col
        c, s = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
        l.new(c.outputs["Object"], s.inputs[0])
        f = n.new("ShaderNodeCombineXYZ"); l.new(s.outputs[0], f.inputs[0]); l.new(s.outputs[1], f.inputs[1])
        ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; l.new(f.outputs[0], ln.inputs[0])
        got = None
        for lo, hi, sock in shade(ln.outputs["Value"], s.outputs[2]):
            r = n.new("ShaderNodeMapRange"); l.new(sock, r.inputs[0])
            for i, v in enumerate((lo, hi, .42, 1.04)):
                r.inputs[i + 1].default_value = v
            if got is None:
                got = r.outputs[0]
            else:
                m = n.new("ShaderNodeMath"); m.operation = "MAXIMUM"
                l.new(got, m.inputs[0]); l.new(r.outputs[0], m.inputs[1]); got = m.outputs[0]
        m = n.new("ShaderNodeMix"); m.data_type, m.blend_type = "RGBA", "MULTIPLY"
        m.inputs[0].default_value = 1
        l.new(col, m.inputs[6]); l.new(got, m.inputs[7])
        return m.outputs[2]
    K.mat("steel", (144, 140, 151), low=(106, 102, 113), high=(214, 214, 222), rough=.4, metal=.3, bump=.25, scale=.7, wear=.9, grain=(1.6, 1.6, .3), extra=fade)
    K.mat("blade", (140, 136, 147), low=(102, 98, 109), high=(214, 214, 222), rough=.38, metal=.3, bump=.3, scale=1.0, wear=0, grain=(1.6, 1.6, .3), extra=fade)
    K.mat("bright", (164, 162, 172), low=(142, 140, 150), high=(224, 224, 232), rough=.36, metal=.3, bump=.2, scale=.7)
    K.mat("night", (56, 48, 70), low=(44, 38, 55), high=(120, 112, 138), rough=.42, metal=.1, scale=.8)
    K.mat("edge", (196, 196, 205), low=(168, 167, 177), high=(240, 240, 245), rough=.3, metal=.3, bump=.12, scale=.7, wear=0, extra=fade)
    K.mat("iron", (74, 69, 80), low=(52, 48, 57), high=(160, 156, 168), rough=.48, metal=.3, scale=.8, wear=.8)
    K.mat("black", (46, 42, 52), low=(36, 33, 41), high=(106, 100, 114), rough=.5, metal=.15, scale=.8)
    K.mat("plum", plum, low=tuple(c * .74 for c in plum), high=(162, 152, 188), rough=.4, metal=.1, scale=.7, dirt=.5)
    K.mat("pale", (172, 182, 178), low=(134, 142, 139), high=(224, 232, 229), rough=.5, scale=.8)
    K.mat("rust", (134, 68, 58), low=(98, 50, 45), high=(186, 122, 106), rough=.6, scale=1.5)
    K.mat("violet", (150, 44, 192), low=(128, 34, 170), high=(190, 90, 225), rough=.3, bump=.05, glow=.55, dirt=0, wear=0)
    K.mat("core", (222, 122, 240), low=(208, 104, 230), high=(240, 160, 250), rough=.3, bump=.05, glow=.55, dirt=0, wear=0)
    if crimson:
        K.mat("crimson", (146, 46, 44), low=(110, 34, 35), high=(208, 126, 118), rough=.4, metal=.1, scale=1.2)


# ---- blades: all in the local xz plane (x outwards, z up), thickness along y ----------------------------------------
def blade(K, outer, inner, t, body="blade", edge="edge", n=20, eo=.24, ei=.16, wref=None, taper=.35, sym=False):
    """Curved blade between two edge curves [(x, z), ...] with equal parameter; hollow-ground cutting edges in `edge`.
    t = thickness at its widest; eo/ei = share of the width taken by the outer/inner bevel."""
    O = [spline([(p[0], p[1], 0) for p in outer], i / n) for i in range(n + 1)]
    I = [spline([(p[0], p[1], 0) for p in inner], i / n) for i in range(n + 1)]
    W = [(a - b).length for a, b in zip(O, I)]
    wref = wref or max(W)
    V, F, M = [], [], []
    # the small step behind the cutting edge keeps the two colours on separate texture islands (no saw-tooth line)
    sec = [(0, 0), (eo, .56), (eo + .012, 1), (1 - ei, .9), (1, 0), (1 - ei, -.9), (eo + .012, -1), (eo, -.56)]
    ms = [edge, body, body, body, body, body, body, edge]
    if sym:                                                     # a leaf: both edges ground
        sec = [(0, 0), (eo, .56), (eo + .012, 1), (.988 - eo, 1), (1 - eo, .56), (1, 0), (1 - eo, -.56), (.988 - eo, -1), (eo + .012, -1), (eo, -.56)]
        ms = [edge, body, body, body, edge, edge, body, body, body, edge]
    for a, b, w in zip(O, I, W):
        h = t / 2 * max(min(1, w / wref) ** taper, .04) if w > .012 else .004
        for s, y in sec:
            p = a.lerp(b, s)
            V.append((p.x, y * h, p.y))
    k = len(sec)
    for i in range(n):
        for j in range(k):
            F.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)); M.append(ms[j])
    F.append(tuple(range(k))[::-1]); M.append(body)
    F.append(tuple(range(n * k, n * k + k))); M.append(body)
    K.emit(V, F, M)


def between(outer, inner, a, b, t0=0.0, t1=1.0, n=6):
    """The strip of a blade from share a to share b of its width, t0..t1 of its length: curves for an inlay."""
    f = lambda P, t: spline([(p[0], p[1], 0) for p in P], t)
    A, B = [], []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        o, q = f(outer, t), f(inner, t)
        A.append(tuple(o.lerp(q, a))[:2]); B.append(tuple(o.lerp(q, b))[:2])
    return A, B


def slab(K, poly, t, mat, bevel=.03, y=0.0):
    """Outline [(x, z), ...] in the xz plane, t thick, centred on y."""
    with K.at(T(0, y, 0), rx(90)):
        K.prism(poly, -t / 2, t / 2, mat, bevel)


def shrink(poly, k, dx=0.0, dz=0.0):
    cx, cy = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
    return [(cx + (p[0] - cx) * k + dx, cy + (p[1] - cy) * k + dz) for p in poly]


def bolts(K, pts, r, y, mat="steel", plain=False):
    """Domed bolts on both faces of a blade: pts (x, z), y = half thickness there; plain = a third of the triangles."""
    for x, z in pts:
        for s in (-1, 1):
            with K.at(aim((x, s * (y - .015), z), (x, s * (y + 1), z))):
                if plain:
                    K.revolve([(r * 1.35, -.02), (r * 1.25, r * .4), (r * .9, r * .5, "black"), (r * .55, r * 1.1)], mat, 7)
                    continue
                K.revolve([(r * 1.5, -.02), (r * 1.5, r * .3), (r * 1.15, r * .42)], "black", 10)
                K.revolve([(r, .0), (r, r * .5), (r * .72, r * .95), (r * .3, r * 1.15)], mat, 10)


def horn(K, base, tip, r, mat="steel", bend=(0, 0, 0), collar=None, n=8, steps=8):
    K.spike(base, tip, r, mat, bend, n, steps)
    if collar:
        d = (Vector(tip) - Vector(base) + 2 * Vector(bend)).normalized()
        K.ring(Vector(base) + d * r * .5, r * 1.02, r * .28, collar, axis=d, n=12, ns=6)


# ---- fields on sloping walls -----------------------------------------------------------------------------------------
def wall(a, b, out):
    """Frame in the middle of a wall strip from the lower point a to the upper point b: x to the right as seen from
    outside, y up the slope, z out of the wall."""
    a, b = Vector(a), Vector(b)
    y = (b - a).normalized()
    z = Vector(out); z = (z - y * z.dot(y)).normalized()
    x = y.cross(z)
    return Matrix.Translation((a + b) / 2) @ Matrix((x, y, z)).transposed().to_4x4()


def window(K, poly, w=.07, h=.12, frame="iron", glass=("violet", "core"), core=.62, depth=.035):
    """Glowing pane sunk in a raised frame, in the local xy plane."""
    P = [Vector(p) for p in poly]
    K.sweep([(p[0], p[1], 0) for p in P], [(-w * .15, -.03), (w * 1.25, -.03), (w * 1.05, h * .55), (w * .55, h), (0, h * .9), (-w * .25, h * .3)], frame, closed=True)
    K.prism(shrink(poly, 1.02), -.03, depth, glass[0], .005)
    if len(glass) > 1:
        cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
        ys = max(abs(p[1] - cy) for p in P)
        K.prism([(cx + (p[0] - cx) * core, cy + (p[1] - cy) * (1 - (1 - core) * .3)) for p in P], 0, depth + .02, glass[1], .012)


def frame(K, poly, w, h, mat):
    """Raised bevelled border along a closed counter-clockwise outline in the local xy plane."""
    K.sweep([(p[0], p[1], 0) for p in poly], [(-w / 2, -.03), (w / 2, -.03), (w / 2, h * .6), (w * .25, h), (-w * .25, h), (-w / 2, h * .6)], mat, closed=True)


def louvres(K, w, h, n, mat="rust", back="black", d=.07):
    """Vent in the local xy plane: slats in a dark hole, no frame."""
    K.box((0, 0, 0), (w, h, .03), back, .005)
    for i in range(n):
        with K.at(T(0, (i + .5) * h / n - h / 2, d * .35), rx(35)):
            K.box((0, 0, 0), (w * .98, h / n * .95, .025), mat, .006)


# ---- plates on a curved skin -----------------------------------------------------------------------------------------
def patch(K, S, q, h, mat, nu=4, nv=4, rim=.04, sink=.04, flip=1, lift=0.0):
    """Raised plate on the surface S(u, v) -> point. q = (u0, u1, v0, v1) or four (u, v) corners in turn."""
    if not hasattr(q[0], "__len__"):
        q = ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3]))
    q = [Vector(p) for p in q]
    uv = lambda a, b: q[0].lerp(q[1], a).lerp(q[3].lerp(q[2], a), b)

    def P(a, b, d):
        u, v = uv(a, b)
        e = 1e-3
        p = Vector(S(u, v))
        n = (Vector(S(u + e, v)) - Vector(S(u - e, v))).cross(Vector(S(u, v + e)) - Vector(S(u, v - e)))
        n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
        return p + n * d * flip
    lu = max((P(1, .5, 0) - P(0, .5, 0)).length, 1e-3)
    lv = max((P(.5, 1, 0) - P(.5, 0, 0)).length, 1e-3)
    fu, fv = min(rim / lu, .4), min(rim / lv, .4)
    per = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    V = [P(i / nu, j / nv, lift - sink) for i, j in per] + [P(i / nu, j / nv, lift + h * .55) for i, j in per]
    g0, m = len(V), len(per)
    ins = lambda i, N, f: f + (1 - 2 * f) * i / N
    V += [P(ins(i, nu, fu), ins(j, nv, fv), lift + h) for j in range(nv + 1) for i in range(nu + 1)]
    G = lambda i, j: g0 + j * (nu + 1) + i
    F = [tuple(range(m))[::-1]]
    for k in range(m):
        l = (k + 1) % m
        F += [(k, l, m + l, m + k), (m + k, m + l, G(*per[l]), G(*per[k]))]
    F += [(G(i, j), G(i + 1, j), G(i + 1, j + 1), G(i, j + 1)) for j in range(nv) for i in range(nu)]
    K.emit(V, F, mat)


def _skin(S, u, v, flip):
    e = 1e-3
    n = (Vector(S(u + e, v)) - Vector(S(u - e, v))).cross(Vector(S(u, v + e)) - Vector(S(u, v - e)))
    return Vector(S(u, v)), (n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))) * flip


def _dense(poly, step):
    """Outline with extra points, so it follows a curved skin: every side cut into `step` pieces."""
    P = [Vector(p) for p in poly]
    return [P[i].lerp(P[(i + 1) % len(P)], k / step) for i in range(len(P)) for k in range(step)]


def rim_on(K, S, poly, w, h, mat, flip=1, step=2):
    """Raised border, w wide and h high, along a closed (u, v) outline on the skin S."""
    Q = _dense(poly, step)
    P = [_skin(S, q[0], q[1], flip) for q in Q]
    n, c = len(P), sum((p for p, _ in P), Vector()) / len(P)
    out = []
    for i, (p, N) in enumerate(P):
        t = (P[(i + 1) % n][0] - P[i - 1][0]).normalized()
        o = t.cross(N).normalized()
        out.append(o if o.dot(p - c) > 0 else -o)
    L = [[p + o * w * a + N * b for (p, N), o in zip(P, out)] for a, b in ((.5, -.04), (.5, h * .6), (.25, h), (-.25, h), (-.5, h * .6), (-.5, -.04))]
    K.loft(L + [L[0]], mat, caps=(False, False))


def pane(K, S, poly, h, mat, flip=1, step=2, rim=.9):
    """Flat raised field with a (u, v) outline (seen whole from its middle) on the skin S."""
    Q = _dense(poly, step)
    c = sum(Q, Vector((0, 0))) / len(Q)
    f = lambda k, d: [p + N * d for p, N in (_skin(S, *(c + (q - c) * k), flip) for q in Q)]
    K.loft([f(1, -.04), f(1, h * .55), f(rim, h), f(rim * .5, h)], mat)


# ---- limbs -----------------------------------------------------------------------------------------------------------
def lamellae(K, path, depth, width, n, mat="iron", trim=None, gap=.12, lip=.12):
    """Overlapping armour rings down a curve in the xz plane. depth (in the plane) and width: one number per point."""
    P = [(a[0], a[1], 0) for a in path]
    D, W = [(x, 0) for x in depth], [(x, 0) for x in width]
    for i in range(n):
        L = []
        for s, k in ((i / n - gap / n, 1 - lip), ((i + .55) / n, 1), ((i + .93) / n, 1 + lip * .45), ((i + 1) / n, 1 + lip * .1)):
            s = min(max(s, 0), 1)
            c, d = spline(P, s), (spline(P, min(s + .02, 1)) - spline(P, max(s - .02, 0))).normalized()
            m = Vector((d.y, -d.x, 0))
            a, b = spline(D, s)[0] / 2 * k, spline(W, s)[0] / 2 * k
            L.append([((c + m * x * a).x, y * b, (c + m * x * a).y) for x, y in ((-1, -.55), (-.7, -1), (.55, -1), (1, -.35), (1, .35), (.55, 1), (-.7, 1), (-1, .55))])
        K.loft(L, [mat, trim or mat, mat])


def buttress(K, path, depth, width, n, mat="iron", lip="steel"):
    """Armoured leg down a curve in the xz plane: a wedge with a sharp outer ridge, cut into n plates that overlap."""
    P = [(a[0], a[1], 0) for a in path]
    D, W = [(x, 0) for x in depth], [(x, 0) for x in width]

    def loop(s, k):
        s = min(max(s, 0), 1)
        c, d = spline(P, s), (spline(P, min(s + .02, 1)) - spline(P, max(s - .02, 0))).normalized()
        m = Vector((-d.y, d.x, 0))
        a, b = spline(D, s)[0] / 2 * k, spline(W, s)[0] / 2 * k
        return [((c + m * x * a).x, y * b, (c + m * x * a).y) for x, y in ((1.12, 0), (.62, .62), (-.1, 1), (-.9, 1), (-.9, -1), (-.1, -1), (.62, -.62))]
    for i in range(n):
        q = lambda f: (i + f) / n
        K.loft([loop(q(-.08), .90), loop(q(.45), .97), loop(q(.90), 1.03), loop(q(.92), 1.10), loop(q(1.02), 1.10), loop(q(1.05), 1.0)],
               [mat, mat, mat, lip, mat])


def claw_foot(K, pts_top, pts_low, t, bolts_at=(), mat="blade"):
    blade(K, pts_top, pts_low, t, mat, "edge", n=12, eo=.22, ei=.12, taper=.8)
    bolts(K, bolts_at, .05, t * .45)


def helm(K, s=1.0, mat="pale", dark="black", tris=4200, voxel=.035):
    """Dark Eldar skull mask: smooth cranium, slanted eye slits, long toothed pointed face. Looks along -y, the face top
    at the origin, about 1.3 high at s=1 (z -1 .. +.35), .8 wide."""
    with K.at(scale(s)):
        K.organic([
            ("ball", (0, .22, .05), (.40, .42, .34)), ("ball", (0, .02, .02), (.36, .24, .26)),
            ("limb", [(-.33, -.06, -.02), (0, -.2, .07), (.33, -.06, -.02)], [.07, .085, .07]),
            ("ball", (-.24, -.04, -.27), (.13, .16, .12)), ("ball", (.24, -.04, -.27), (.13, .16, .12)),
            ("limb", [(0, -.1, -.1), (0, -.17, -.45), (0, -.2, -.9)], [.2, .19, .03]),
            ("limb", [(-.2, -.05, -.3), (-.13, -.14, -.62), (0, -.2, -.98)], [.1, .075, .02]),
            ("limb", [(.2, -.05, -.3), (.13, -.14, -.62), (0, -.2, -.98)], [.1, .075, .02]),
            ("cut", (-.17, -.24, -.09), (.12, .1, .055)), ("cut", (.17, -.24, -.09), (.12, .1, .055)),
        ], mat, voxel=voxel, tris=tris, smooth=3)


# ==== second wave: bolder shapes for the game view ======================================================================
def fader(*bands, low=.42):
    """extra= for mat(): bands = (kind "r" or "z", dark at, bright at): dark steel at the root of a blade, bright at its
    tip, over the distance from the z axis or the height; the brightest band wins."""
    def fade(n, l, col):
        c, s = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
        l.new(c.outputs["Object"], s.inputs[0])
        f, ln = n.new("ShaderNodeCombineXYZ"), n.new("ShaderNodeVectorMath")
        l.new(s.outputs[0], f.inputs[0]); l.new(s.outputs[1], f.inputs[1])
        ln.operation = "LENGTH"; l.new(f.outputs[0], ln.inputs[0])
        got = None
        for kind, a, b in bands:
            r = n.new("ShaderNodeMapRange")
            l.new(ln.outputs["Value"] if kind == "r" else s.outputs[2], r.inputs[0])
            for i, v in enumerate((a, b, low, 1.04)):
                r.inputs[i + 1].default_value = v
            if got is None:
                got = r.outputs[0]
            else:
                m = n.new("ShaderNodeMath"); m.operation = "MAXIMUM"
                l.new(got, m.inputs[0]); l.new(r.outputs[0], m.inputs[1]); got = m.outputs[0]
        m = n.new("ShaderNodeMix"); m.data_type, m.blend_type = "RGBA", "MULTIPLY"
        m.inputs[0].default_value = 1
        l.new(col, m.inputs[6]); l.new(got, m.inputs[7])
        return m.outputs[2]
    return fade


def bold(K, plum=(74, 66, 108), glow=.85, fade=None):
    """Call after materials(): brighter cutting edges and worn rims, darker recesses, stronger glows."""
    K.mat("blade", (150, 147, 160), low=(104, 101, 113), high=(226, 226, 234), rough=.36, metal=.2, bump=.25, scale=1.1, wear=0, grain=(1.6, 1.6, .3), extra=fade)
    K.mat("edge", (206, 206, 215), low=(180, 180, 190), high=(236, 236, 242), rough=.28, metal=.15, bump=.1, scale=1, wear=0, dirt=.35)
    K.mat("steel", (146, 143, 153), low=(104, 101, 111), high=(218, 218, 227), rough=.38, metal=.2, bump=.25, scale=1.1, wear=1)
    K.mat("iron", (78, 74, 86), low=(50, 47, 56), high=(184, 181, 194), rough=.46, metal=.2, scale=1.1, wear=1)
    K.mat("black", (42, 39, 48), low=(28, 26, 33), high=(124, 120, 134), rough=.5, metal=.1, scale=1.1)
    K.mat("night", (50, 44, 68), low=(36, 32, 49), high=(130, 122, 156), rough=.42, metal=.1, scale=1)
    K.mat("plum", plum, low=tuple(c * .66 for c in plum), high=(164, 158, 188), rough=.36, metal=.1, scale=.9, dirt=.8, wear=1)
    K.mat("pale", (170, 178, 175), low=(126, 133, 131), high=(222, 229, 227), rough=.48, scale=1, dirt=.85, wear=1)
    K.mat("rust", (132, 60, 52), low=(88, 40, 37), high=(190, 118, 104), rough=.6, scale=1.8)
    K.mat("lav", (128, 121, 148), low=(98, 92, 114), high=(208, 204, 224), rough=.42, metal=.1, scale=1)
    K.mat("violet", (166, 42, 216), low=(140, 32, 192), high=(206, 100, 240), rough=.3, bump=.05, glow=glow, dirt=0, wear=0)
    K.mat("core", (238, 146, 250), low=(222, 118, 240), high=(250, 190, 255), rough=.3, bump=.05, glow=glow, dirt=0, wear=0)


def rib_on(K, S, path, w, h, mat="iron", ridge="edge", flip=1, steps=8, taper=(1, 1), sink=.07):
    """Raised rib along a (u, v) path on the skin S: a broad dark back and on it a bright knife edge of its own."""
    A, B, n = [], [], steps
    f = (lambda t: spline(path, t)) if len(path) > 2 else (lambda t: Vector(path[0]).lerp(Vector(path[1]), t))
    Q = [_skin(S, *f(i / n)[:2], flip) for i in range(n + 1)]
    for i, (p, N) in enumerate(Q):
        t = (Q[min(i + 1, n)][0] - Q[max(i - 1, 0)][0]).normalized()
        o = t.cross(N).normalized()
        k = taper[0] + (taper[1] - taper[0]) * i / n
        A.append([p + o * w * k * a + N * b for a, b in ((-.5, -sink), (-.5, h * k * .3), (-.2, h * k), (.2, h * k), (.5, h * k * .3), (.5, -sink))])
        B.append([p + o * w * k * a + N * h * k * b for a, b in ((-.17, .7), (0, 1.55), (.17, .7))])
    K.loft(A, mat)
    if ridge:
        K.loft(B, ridge)


def decal(K, S, poly, h, mat, flip=1, sink=.03):
    """Flat sign of any outline (concave too) in (u, v) on the skin S, h high."""
    P = [_skin(S, q[0], q[1], flip) for q in poly]
    n = len(P)
    K.emit([p + N * h for p, N in P] + [p - N * sink for p, N in P],
           [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat)


# house sign: horned mask of crescents, 1 wide and 1.25 high, centred
SIGN = [[(-.06, .62), (-.40, .50), (-.60, .16), (-.54, -.22), (-.38, -.46), (-.36, -.08), (-.24, .16), (-.08, .30), (-.20, .42)],
        [(.08, .54), (.36, .66), (.58, .34), (.60, -.02), (.42, -.44), (.36, -.04), (.24, .18), (.08, .26), (.22, .40)],
        [(-.24, .12), (.02, .24), (.26, .08), (.12, -.02), (.20, -.24), (.02, -.66), (-.07, -.26), (-.22, -.38), (-.14, -.06)],
        [(-.44, .20), (-.02, .42), (.44, .28), (.02, .18)]]


def sign_on(K, S, c, su, sv, h=.04, mat="pale", flip=1):
    for i, q in enumerate(SIGN):
        decal(K, S, [(c[0] + x * su, c[1] + y * sv) for x, y in q], h - .013 * i, mat, flip)


def sign(K, s, h=.04, mat="pale"):
    """House sign s wide in the local xy plane."""
    for i, q in enumerate(SIGN):
        K.prism([(x * s, y * s) for x, y in q], -.03 - .004 * i, h - .011 * i, mat, 0)


def thorn(K, h, w, t, body="blade", edge="edge", n=7, lean=1.0):
    """Sickle thorn at the origin, pointing up, its tip leaning to -x."""
    k = lean * w
    blade(K, [(.5 * w, -.12 * h), (.46 * w, .3 * h), (.12 * k, .7 * h), (-.55 * k, h)], [(-.5 * w, -.12 * h), (-.16 * w, .3 * h), (-.24 * k, .7 * h), (-.56 * k, .99 * h)],
          t, body, edge, n=n, eo=.34, taper=.6)


def trident(K, wide=1.0):
    """The kabal's three-pronged spear head in the xz plane: foot at z 0, tip at z 3.71, .9 to each side."""
    with K.at(scale(wide, 1.15, 1), T(0, 0, -4.46)):
        c = [(0, 8.17), (.13, 7.40), (.29, 6.50), (.40, 5.84), (.26, 5.52), (.19, 5.10), (.26, 4.50)]
        blade(K, c, [(-y, z) for y, z in c], .32, n=20, eo=.24, taper=.6, sym=True)
        slab(K, [(0, 7.3), (.07, 6.5), (.10, 6.0), (0, 5.76), (-.10, 6.0), (-.07, 6.5)], .36, "iron", 0)
        for s in (1, -1):
            with K.at(scale(s, 1, 1)):
                blade(K, [(.56, 7.10), (.78, 6.40), (.90, 5.70), (.94, 5.02), (.60, 4.90)], [(.55, 7.08), (.54, 6.40), (.55, 5.80), (.57, 5.34), (.48, 5.02)], .24, n=12, eo=.36, taper=.6)
                blade(K, [(.92, 5.44), (.72, 5.10), (.40, 4.86), (.10, 4.66)], [(.90, 5.42), (.56, 5.40), (.34, 5.26), (.08, 5.20)], .25, "steel", "edge", n=6, taper=.3)
                blade(K, [(.10, 5.92), (.34, 5.30), (.44, 4.80), (.40, 4.42)], [(.09, 5.90), (.10, 5.30), (.08, 4.80), (.06, 4.42)], .20, n=8, eo=.34, taper=.6)
        bolts(K, [(.68, 5.18), (-.68, 5.18), (.12, 5.64), (-.12, 5.64)], .06, .15, plain=True)


from dke_stage import Kit, gate_rods                               # last: the kit with construction, work and gates
