"""Ground: islands, trees, rocks, path, fence."""
import math
import random
from mathutils import Vector, noise
from .base import Prop


class Island(Prop):
    """Flat top at height 0, grass that hangs over the edge, and a rocky underside."""
    name, size, depth, seed, seg, step = "island", (6.2, 5.2), 4.2, 3, 120, .22
    ao = 0

    @classmethod
    def edge(cls, b):
        """Distance from the centre to the rim in direction b (radians)."""
        n = noise.noise(Vector((math.cos(b) * 1.3, math.sin(b) * 1.3, cls.seed)))
        rx, ry = cls.size
        return (1 + .10 * n) / math.hypot(math.cos(b) / rx, math.sin(b) / ry)

    def surface(self, s, rows, mat, outline):
        vs = [p for row in rows for p in row]
        n = self.seg
        fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
              for i in range(len(rows) - 1) for j in range(n)]
        s._add(vs, fs, mat, {"root": 1.0}, outline)

    def ring(self, radius, height):
        out = []
        for j in range(self.seg):
            b = 2 * math.pi * j / self.seg
            r = radius(b)
            out.append(Vector((r * math.cos(b), r * math.sin(b), height(b))))
        return out

    def shape(self, s):
        k, e = min(self.size) / 5.2, self.edge
        lip = lambda b: -.42 * k - .34 * k * abs(noise.noise(Vector((b * 2.6, 0, self.seed)))) - .10 * k * math.sin(b * 17)
        inner = max(4, round(min(self.size) / self.step))
        rows = [self.ring(lambda b, t=t: .002 + (e(b) - .30 * k) * t / inner, lambda b: 0) for t in range(inner + 1)]
        for a in (25, 50, 75, 90):                           # rounded grass rim
            a = math.radians(a)
            rows.append(self.ring(lambda b: e(b) - .30 * k * (1 - math.sin(a)), lambda b: -.26 * k * (1 - math.cos(a))))
        rows.append(self.ring(lambda b: e(b) - .02 * k, lip))
        rows.append(self.ring(lambda b: e(b) - .16 * k, lambda b: lip(b) + .02))
        self.surface(s, rows, "grass", True)
        self.cliffs(s, k)

    def cliffs(self, s, k):
        """Three rings of chunky rocks, each lower and closer to the middle."""
        rnd = random.Random(self.seed)
        for scale, top, tall, count in ((.90, -.20, .95, 17), (.66, -.75, 1.25, 12), (.36, -1.5, 1.35, 7), (.06, -2.2, 1.5, 2)):
            if k < .5:
                count = max(2, round(count * .62))
            for i in range(count):
                b = 2 * math.pi * (i + rnd.uniform(-.22, .22)) / count
                h = tall * k * rnd.uniform(.72, 1.15)
                far = self.edge(b) * scale - .10 * k
                wide = max(.55 * k, math.pi * self.edge(b) * scale / count) * rnd.uniform(1.15, 1.4)
                deep = (.95 if scale > .3 else .8) * k
                s.blob((far * math.cos(b) - deep * .55 * math.cos(b), far * math.sin(b) - deep * .55 * math.sin(b), min(top * k - h * .8, -h - .17 * k)),
                       (deep, wide, h), "rock", "root", rot=(rnd.uniform(-5, 5), rnd.uniform(-5, 5), math.degrees(b)),
                       seg=18, rings=11, box=.62, taper=-.24)
        for i in range(round(10 * k + 3)):                   # moss on the cliffs
            b = rnd.uniform(0, 2 * math.pi)
            r = self.edge(b) - .10 * k
            self.ball(s, (r * math.cos(b), r * math.sin(b), -rnd.uniform(.5, .95) * k), (.34 * k, .34 * k, .22 * k), "tree", seg=12, rings=7)


class SmallIsland(Island):
    name, size, depth, seed, seg, step = "island_small", (1.7, 1.4), 1.7, 8, 56, .3

    def shape(self, s):
        super().shape(s)
        Tree.grow(s, (-.35, .25, 0), .62)
        self.ball(s, (.65, -.1, .10), (.32, .28, .24), "rock", seg=14, rings=8)


class Tree(Prop):
    name = "tree"

    @staticmethod
    def grow(s, at, k):
        o = Vector(at)
        s.tube([o, o + Vector((.05, 0, .55)) * k, o + Vector((0, .02, 1.1)) * k], [.20 * k, .13 * k, .11 * k], "brown", "root", seg=12, steps=3)
        for x, y, z, r in ((0, 0, 1.75, .72), (-.52, -.10, 1.40, .50), (.55, -.05, 1.45, .52), (.10, -.42, 1.35, .46), (-.15, .40, 1.5, .5), (.22, .05, 2.2, .46)):
            s.blob(o + Vector((x, y, z)) * k, (r * k, r * k, r * .88 * k), "tree", "root", seg=18, rings=11)

    def shape(self, s):
        self.grow(s, (0, 0, 0), 1.0)


class Bush(Prop):
    name = "bush"

    def shape(self, s):
        for x, y, z, r in ((0, 0, .24, .34), (-.30, .02, .17, .24), (.30, -.02, .18, .25), (.04, -.22, .15, .2)):
            self.ball(s, (x, y, z), (r, r, r * .9), "tree")


class Rocks(Prop):
    name = "rocks"

    def shape(self, s):
        s.blob((0, 0, .36), (.72, .55, .55), "rock", "root", rot=(4, 8, 12), seg=20, rings=12, box=.7)
        s.blob((-.62, -.18, .20), (.38, .34, .30), "rock", "root", rot=(0, -9, 40), seg=16, rings=10, box=.7)
        s.blob((.55, -.36, .13), (.26, .22, .20), "rock", "root", rot=(8, 0, 10), seg=14, rings=8, box=.7)
        self.ball(s, (.10, .02, .80), (.44, .34, .13), "grass")


class Stones(Prop):
    """One path slab. The game repeats it with different turns."""
    name, floor = "path_stone", False

    def shape(self, s):
        s.blob((0, 0, 0), (.44, .36, .045), "path", "root", seg=24, rings=8, box=.45)


class Tuft(Prop):
    name, floor, detail = "grass_tuft", False, .45

    def shape(self, s):
        for i, (x, h) in enumerate(((-.10, .16), (-.04, .24), (.03, .28), (.10, .19))):
            self.leaf(s, (x * .4, 0, 0), (x * 1.6, -.03 + .03 * (i % 2), h), .035, "grass", bend=.12)


class Flowers(Prop):
    name, floor, detail = "flowers", False, .6

    def shape(self, s):
        for x, y, h, mat in ((-.16, 0, .22, "white"), (.12, -.08, .28, "pink"), (.04, .15, .20, "white")):
            s.tube([(x, y, 0), (x + .01, y, h * .5), (x, y, h)], .012, "leaf", "root", seg=6, steps=2)
            for i in range(5):
                a = 2 * math.pi * i / 5
                self.ball(s, (x + .055 * math.cos(a), y - .02, h + .055 * math.sin(a)), (.040, .022, .040), mat, seg=10, rings=6)
            self.ball(s, (x, y - .045, h), .028, "gold", seg=10, rings=6)
            self.leaf(s, (x, y, .02), (x + .10, y - .05, .08), .03)


class Fence(Prop):
    """One metre long, along X."""
    name = "fence"

    def shape(self, s):
        for x in (-.5, .5):
            s.tube([(x, 0, -.05), (x, 0, .30), (x + .01, 0, .56)], [.075, .07, .066], "brown", "root", seg=12, steps=2)
        for z, t in ((.20, .02), (.41, -.02)):
            s.tube([(-.5, -.04, z + t), (0, -.045, z), (.5, -.04, z - t)], .042, "tan", "root", seg=10, steps=3)
