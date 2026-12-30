"""Sheep: a cloud of wool with a star antenna and moon horns. Lamb is its baby."""
import math
import random
from mathutils import Vector
from .base import Character, Spring
from ..motions import sheep as moves


class Sheep(Character):
    name = "sheep"
    view = (0, .52, 1.75)
    springs = (Spring("ear.L", "bob", gain=220, axis="y"), Spring("ear.R", "bob", gain=-220, axis="y"),
               Spring("antenna", "bob", gain=260, stiffness=260, damping=7), Spring("tail", "bob", gain=-200),
               Spring("bell", "bob", gain=-220, stiffness=200, damping=6))
    BODY, HEAD = ((0, .08, .50), (.33, .40, .29)), ((0, -.42, .63), (.215, .19, .20))
    legs, puffs, puff_size, seed = ((.17, -.14), (.17, .30)), 54, .115, 4

    def bones(self, rig):
        b, (bc, br), (hc, hr) = rig.bone, self.BODY, self.HEAD
        b("root", (0, 0, 0)); b("body", (0, bc[1], bc[2] - br[2] * .7), "root")
        b("head", (0, hc[1] + hr[1] * .8, hc[2] - .08), "body", own_scale=True)
        for n, k in (("L", 1), ("R", -1)):
            b(f"eye.{n}", (.095 * k * hr[0] / .215, hc[1] - hr[1] * .9, hc[2] + .01), "head")
            b(f"ear.{n}", (hr[0] * .85 * k, hc[1] + .04, hc[2] + hr[2] * .35), "head")
            for (x, y), f in zip(self.legs, "FB"):
                b(f"leg{f}.{n}", (x * k, y, bc[2] - br[2] * .4), "root")
        b("antenna", (0, hc[1], hc[2] + hr[2]), "head")
        b("tail", (0, bc[1] + br[1], bc[2] + .05), "body"); b("bell", (0, hc[1] + .02, hc[2] - hr[2] * .95), "head")

    def body(self, s):
        (bc, br), (hc, hr) = self.BODY, self.HEAD
        s.blob(bc, br, "wool", "body")
        rnd = random.Random(self.seed)
        for i in range(self.puffs):                         # evenly spread wool puffs
            z = 1 - 2 * (i + .5) / self.puffs
            a, q = i * 2.39996, math.sqrt(1 - z * z)
            d = Vector((q * math.cos(a), q * math.sin(a), z))
            if z < -.75:
                continue
            p = Vector(bc) + Vector((d.x * br[0], d.y * br[1], d.z * br[2]))
            s.blob(p, self.puff_size * rnd.uniform(.88, 1.15), "wool2" if rnd.random() < .16 else "wool", "body", seg=18, rings=11)
        for n, k in (("L", 1), ("R", -1)):
            for (x, y), f in zip(self.legs, "FB"):
                top = bc[2] - br[2] * .4
                s.tube([(x * k, y, top), (x * k, y, .07)], [.062, .058], "face", f"leg{f}.{n}")
                s.blob((x * k, y - .008, .042), (.072, .08, .045), "violet", f"leg{f}.{n}", box=.8)
        self.head(s, hc, hr)
        s.blob((0, bc[1] + br[1] + .08, bc[2] + .07), self.puff_size * .8, "wool2", "tail")

    def head(self, s, hc, hr):
        k0 = hr[0] / .215
        s.blob(hc, hr, "face", "head", seg=36, rings=22)
        s.decal((hc, hr), 0, -.085 * k0, (.088 * k0, .058 * k0), "skin", "head", thick=.02, outline=False)
        s.decal((hc, hr), 0, -.058 * k0, (.024 * k0, .015 * k0), "pink", "head", lift=.019, thick=.009, outline=False)
        for t in (-1, 1):                                   # little w mouth
            pts = [s.on_surface(hc, hr, k0 * (.02 * t + .02 * u), k0 * (-.105 + .014 * u * u), .021)[0] for u in (-1, -.5, 0, .5, 1)]
            s.tube(pts, .0055, "ink", "head", seg=8, outline=False)
        for n, k in (("L", 1), ("R", -1)):
            self.eye(s, (hc, hr), .098 * k * k0, .012 * k0, (.034 * k0, .05 * k0), f"eye.{n}")
            s.decal((hc, hr), .15 * k * k0, -.045 * k0, (.032 * k0, .02 * k0), "blush", "head", thick=.006, outline=False)
            ex, ey, ez = hr[0] * .85 * k, hc[1] + .04, hc[2] + hr[2] * .35
            s.tube([(ex, ey, ez), (ex + .09 * k, ey, ez + .005), (ex + .17 * k, ey, ez - .07)], [.034, .052, .022], "face", f"ear.{n}", flat=.45)
            s.tube([(ex + .04 * k, ey - .018, ez), (ex + .10 * k, ey - .02, ez - .005), (ex + .145 * k, ey - .018, ez - .045)], [.012, .026, .012], "pink", f"ear.{n}", flat=.4, outline=False)
            self.horn(s, hc, hr, k)
        for x, y, z, r in ((0, .01, 1.02, .10), (-.10, .03, .92, .085), (.10, .03, .92, .085), (0, -.07, .96, .075), (0, .11, .90, .10)):
            s.blob((x * k0, hc[1] + y * k0, hc[2] + hr[2] * z), r * k0, "wool", "head", seg=18, rings=11)
        top = hc[2] + hr[2]
        s.tube([(0, hc[1], top + .05), (0, hc[1] - .01, top + .19)], .011, "violet", "antenna", seg=10)
        s.star((0, hc[1] - .01, top + .235), .06, "glow", "antenna")
        s.ring((0, hc[1] + .07, hc[2] - hr[2] * .78), .125 * k0, .024, "teal", "head", rot=(-28, 0, 0))
        s.star((0, hc[1] - .065 * k0, hc[2] - hr[2] * 1.08), .046, "gold", "bell")

    def horn(self, s, hc, hr, k):
        # ram's curl beside the ear, like a small moon
        x, y, z = hr[0] * .93 * k, hc[1] + .075, hc[2] + hr[2] * .62
        turns = [(math.radians(a), .085 * (1 - i * .085)) for i, a in enumerate(range(100, 480, 45))]
        s.tube([(x + .009 * i * k, y + q * math.cos(a), z + q * math.sin(a)) for i, (a, q) in enumerate(turns)],
               [.04, .039, .037, .034, .031, .027, .022, .016, .010][:len(turns)], "gold", "head", seg=14)

    def motions(self):
        return [m() for m in moves.ALL]


class Lamb(Sheep):
    name = "lamb"
    view = (0, .37, 1.22)
    pace = 1.25
    BODY, HEAD = ((0, .06, .27), (.17, .20, .15)), ((0, -.19, .42), (.18, .16, .168))
    legs, puffs, puff_size, seed = ((.09, -.05), (.09, .17)), 34, .078, 9

    def horn(self, s, hc, hr, k):
        pass
