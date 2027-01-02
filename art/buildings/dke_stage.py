"""What the Dark Eldar buildings do: blades that unfold, a wheel of hooked blades round a cold violet light while they work, gates of spikes that drop into the floor.
common_dark_eldar.py hands this Kit to every recipe."""
from stagekit import *


def gate_rods(K, w, h, y=0.0, z=0.0, n=9, lean=0.0, mat="rust", top=None, seconds=.55):
    """Portcullis of knives in the current frame: w wide, standing on z; they drop from the middle outwards. top(x) = height at x (default a pointed arch)."""
    top = top or (lambda x: h * (1 - min(abs(x) / (w * .56), .97)) ** .8)
    for i in range(n):
        x = (i - (n - 1) / 2) * w / n
        q, t = max(top(x), .12), abs(i - (n - 1) / 2) / ((n - 1) / 2)
        with K.on(K.door(f"rod{i}", (x, y, z), move=(0, -lean * .2, -(q + .25)), at=(.45 * t, .55 + .45 * t), seconds=seconds)):
            r = w / n * .46
            K.tube([(x, y, z - .05), (x, y + lean * .5, z + q * .5), (x, y + lean, z + q - .02)], [r, r * .9, r * .72], mat, 5, 2)
            K.spike((x, y + lean, z + q - .06), (x, y + lean, z + q + .22 * h / 2), r * .72, "edge", n=5, steps=2)


class Kit(StageKit):
    LIT = frozenset(("violet", "core", "orb", "glow", "heart", "soul"))
    STYLE = "blades"

    def prepare(self):
        import common_dark_eldar as D
        self.D = D
        for n, c, g in (("violet", (150, 44, 192), .6), ("core", (222, 122, 240), .6), ("blade", (150, 147, 160), 0), ("edge", (206, 206, 215), 0)):
            if n not in self.mat_index:                            # the claws have colours of their own
                self.mat(n, c, rough=.35, metal=0 if g else .25, bump=.1, glow=g, dirt=0 if g else .5, wear=0)
        getattr(self, self.model[4:], self.other)()

    # ---- parts -----------------------------------------------------------------------------------------------------------------------
    def wheel(self, name, c, r, s, n, clip, home, axis=(0, 0, 1), seconds=8, light=True):
        """Hooked blades that come out of `home`, unfold and turn round a violet light."""
        D = self.D
        up = aim(c, Vector(c) + Vector(axis), (0, 0, 1) if abs(axis[2]) < .9 else (0, 1, 0))
        with self.at(up):
            with self.stowed(name, home):
                if light:
                    self.ring((0, 0, 0), r * .96, s * .10, "violet", n=24, ns=5)
            back = up.inverted() @ Vector(home)
            with self.on(self.spin(name, name + "_ring", (0, 0, 0), (0, 0, 1), 1, seconds)):
                for i in range(n):
                    with self.at(rz(360 * i / n), T(r, 0, 0), rx(90) if False else Matrix(), rx(-90)):
                        D.blade(self, [(-.28 * s, -.62 * s), (.42 * s, -.42 * s), (.62 * s, .18 * s), (.30 * s, .95 * s)], [(-.30 * s, -.58 * s), (.02 * s, -.22 * s), (.16 * s, .16 * s), (.27 * s, .93 * s)], .16 * s, "blade", "edge", n=7, eo=.3, taper=.6)
                        self.ball((.28 * s, 0, 0), .15 * s, "core", 7, 5)
            z = dict(size=0, at=back)
            self.show(clip, name, (0, z), (.35, dict(size=.5, at=back * .5, turn=-120)), (.8, {}), (11.4, {}), (12, z))

    def lamps(self, pts, s, nrm=(0, -.6, 1)):
        self.progress(pts, nrm, lambda K: K.revolve([(1.35 * s, -.5 * s), (1.35 * s, .15 * s, "iron"), (1.05 * s, .28 * s, "steel"), (.98 * s, .2 * s, "core"), (.6 * s, .75 * s, "core"), (.06 * s, 1.15 * s, "core")], "iron", 8))

    def causeway(self, P, w, label="causeway", at=(.06, .16), x=0.0, rail=True):
        """The way out: P = [(y, z)] from the gate outwards, where the game lets them walk."""
        with self.group(label, at=at, way="rise"):
            L = [[(x - w / 2 * k, y, zz) for k, zz in ((1.12, -.05), (1.0, z))] + [(x + w / 2 * k, y, zz) for k, zz in ((1.0, z), (1.12, -.05))] for y, z in P]
            self.loft(L, "iron")
            n = len(P)
            for i in range(int(6 * (len(P) - 1))):
                t = (i + .5) / (6 * (len(P) - 1))
                p = spline([(y, z) for y, z in P], t)
                self.box((x, p[0], p[1] + .005), (w * .84, abs(P[-1][0] - P[0][0]) / (6 * (len(P) - 1)) * .72, .05), "black" if i % 2 else "night", 0)
            if rail:
                for s in (-1, 1):
                    self.tube([(x + s * w * .52, y, z + .03) for y, z in P], [.07] * (n - 1) + [.015], "steel", 5, 4 * n)
                    for i in range(1, n * 2 - 1):
                        p = spline([(y, z) for y, z in P], i / (n * 2 - 1))
                        self.spike((x + s * w * .53, p[0], p[1]), (x + s * w * .66, p[0] - .22, p[1] + .42), .07, "edge", n=5, steps=3)
        self.lo.y = min(self.lo.y, P[-1][0])

    # ---- building by building --------------------------------------------------------------------------------------------------------
    def hall_of_blood(self):
        # feet 1.5 high behind, .8 at the gate, on the ground 9.7 out; the hood stands higher than before (bld_hall_of_blood.py)
        self.tunnel((-1.05, 1.05), (-4.0, 3.0), (.72, 2.62), keep=("hood",))
        self.hall((-1.05, 1.05), (-3.7, 2.95), (.72, 2.62), "night", "iron", "violet")
        self.causeway([(-3.9, .72), (-5.2, .66), (-7.6, .42), (-9.6, .0)], 2.0)
        self.wheel("wheel", (0, 0, 4.05), 1.95, 1.0, 6, "make", (0, 0, 3.4))
        self.wheel("seek", (0, 0, 4.4), 1.25, .6, 3, "study", (0, 0, 3.4), seconds=16)
        self.lamps([(s * x, -3.05, 2.52 - .05 * x) for s, x in ((-1, 2.1), (-1, 1.65), (1, 1.65), (1, 2.1))], .13)

    def hq(self):
        # the game's own floor is 1.65 up at the wall and comes down 9 out
        self.tunnel((-.95, .95), (-3.2, -.9), (1.55, 3.35), keep=("hood",))
        self.hall((-.95, .95), (-2.9, -1.0), (1.55, 3.35), "night", "iron", "violet", n=2)
        self.causeway([(-2.9, 1.52), (-4.6, 1.42), (-6.2, 1.08), (-7.6, .62), (-8.9, .0)], 2.0)
        self.wheel("wheel", (0, 0, 8.5), 2.9, 1.5, 8, "make", (0, 0, 7.9))
        self.wheel("seek", (0, 0, 6.3), 2.9, .9, 4, "study", (0, 0, 7.9), seconds=16)
        self.lamps([(s * 1.02, y, 1.62) for s, y in ((-1, -4.7), (-1, -4.3), (1, -4.3), (1, -4.7))], .12)

    def arena(self):
        # the Ork beast hall lets them out to one side, at 33 degrees: gate and stair stand beside the tower, and the whole arena is turned until they lie on that route
        old = [v.co[:] for v in self.bm.verts]
        x0, x1 = 1.32, 2.86
        xm = (x0 + x1) / 2
        self.tunnel((x0, x1), (-4.3, -1.25), (.84, 2.95))
        self.hall((x0, x1), (-3.35, -1.25), (.84, 2.95), "night", "iron", "violet", n=2)
        with self.group("gate", at=(.52, .64)):
            for s in (-1, 1):
                with self.at(T(xm + s * (x1 - x0) * .56, -3.42, .80), rz(90 if s > 0 else 90), scale(1, 1, 1)):
                    self.D.blade(self, [(-.34, -.1), (-.46, .9), (-.30, 1.9), (.30, 2.95)], [(.34, -.1), (.12, .9), (.10, 1.8), (.28, 2.9)], .26, "blade", "edge", n=10, eo=.3, taper=.5)
            self.sweep([(x0 - .1, -3.34, 2.92), (xm, -3.42, 3.18), (x1 + .1, -3.34, 2.92)], [(-.12, -.1), (.12, -.1), (.12, .1), (-.12, .1)], "steel")
            with self.at(T(xm, -3.44, 3.14), rz(90)):
                self.D.thorn(self, .85, .42, .2, lean=.5)
        with self.at(T(xm, 0, 0)):
            gate_rods(self, x1 - x0, 2.05, -3.36, .86, 7, top=lambda x: 1.98)
        self.causeway([(-3.3, .84), (-5.4, .78), (-9.2, .60), (-11.0, .36), (-12.4, .0)], x1 - x0, x=xm)
        self.wheel("wheel", (0, 0, 4.9), 2.5, 1.2, 6, "make", (0, 0, .8))
        self.wheel("seek", (0, 0, 4.3), 1.3, .7, 3, "study", (0, 0, .8), seconds=16)
        self.lamps([(x0 - .02 + .39 * i, -3.46, 3.0 + .12 * (1 - abs(i - 2) / 2)) for i in range(5)], .085, (0, -1, .5))
        self.place(self.along((3.26, -.31), (9.5, -10), 1.094, xm), old + [(x0, -12.42, 0), (x1, -12.42, 0)])

    def skimmer_shop(self):
        # turned about: what it makes drives out through the jaws; feet 1.07 up, on the ground 10 out
        for z0, z1, w in ((1.05, 2.55, 1.56), (2.55, 3.5, 1.10)):
            self.tunnel((-w, w), (-2.2, 5.05), (z0, z1), keep=("jaw",))
        self.hall((-1.56, 1.56), (-2.1, 4.6), (1.05, 2.55), "night", "iron", "violet", roof=False, n=4)
        for s in (-1, 1):
            self.box((s * 1.33, 1.25, 2.58), (.5, 6.7, .06), "night", 0)
            self.box((s * 1.13, 1.25, 3.02), (.06, 6.7, .95), "night", 0)
        self.box((0, 1.25, 3.53), (2.3, 6.7, .06), "night", 0)
        self.box((0, -2.13, 3.0), (2.3, .06, 1.0), "violet", 0)
        self.wheel("wheel", (0, -.4, 5.9), 2.2, 1.3, 6, "make", (0, -.4, 3.9))
        self.wheel("seek", (0, -.4, 5.4), 1.4, .8, 3, "study", (0, -.4, 3.9), seconds=16)
        self.lamps([(s * 1.95, y, .72) for s in (-1, 1) for y in (5.2, 5.9, 6.6)][:5], .14, (0, .3, 1))
        self.place(rz(180))

    def laboratory(self):
        self.wheel("wheel", (0, 0, self.lo.z + self.size.z * .72), 2.6, 1.1, 6, "make", (0, 0, 3))
        self.wheel("seek", (0, 0, self.lo.z + self.size.z * .78), 1.5, .8, 3, "study", (0, 0, 3), seconds=16)

    def other(self):
        c, r, L = (self.lo + self.hi) / 2, max(self.size.x, self.size.y) / 2, self.size.length
        self.wheel("seek", (c.x, c.y, self.lo.z + self.size.z * .80), r * .62, .075 * L, 4, "study", (c.x, c.y, self.lo.z + self.size.z * .3), seconds=16)
