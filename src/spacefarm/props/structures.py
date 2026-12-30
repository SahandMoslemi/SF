"""Things people built: the dome house, windmill, screen, crates and bridge."""
import math
from mathutils import Vector
from .base import Prop


class House(Prop):
    name, ao = "house", .6
    DOME = (Vector((0, 0, .35)), (2.0, 1.75, 1.55))

    def patch(self, s, x, z, r, mat, lift=.0, **kw):
        s.decal(self.DOME, x, z, r, mat, "root", lift=lift, thick=kw.pop("thick", .035), **kw)

    def shape(self, s):
        c, r = self.DOME
        s.blob(c, r, "hull", "root", seg=48, rings=26, box=.94)
        s.ring((0, 0, .16), 1.0, .13, "metal", "root", squash=(2.02, 1.78))          # base band
        # door: a short tunnel with a warm light inside
        x, y, z = .72, -1.62, .72
        arch = [(x + .56 * math.cos(a), z + .60 * math.sin(a)) for a in (math.pi * i / 10 for i in range(11))]
        arch = [(x + .56, .04), (x + .57, .40)] + arch[1:-1] + [(x - .57, .40), (x - .56, .04)]
        s.blob((x, y + .42, z - .14), (.62, .52, .80), "hull_dark", "root", seg=28, rings=16, box=.6)
        s.blob((x, y - .05, z - .16), (.50, .06, .72), "window", "root", seg=26, rings=14, box=.6, outline=False)
        s.tube([(a, y - .10, b) for a, b in arch], .115, "brown", "root", seg=12, steps=2)
        self.box(s, (x, y - .115, .56), (.32, .02, .46), "glow", round_=.7, outline=False)
        self.box(s, (x, y - .55, .035), (.55, .52, .045), "metal", rot=(4, 0, 0))    # ramp
        for i in range(3):
            self.box(s, (x, y - .32 - .22 * i, .085 - .016 * i), (.42, .035, .015), "metal_dark", outline=False, seg=12, rings=6)
        # window, star and panels
        p, q = s.on_surface(c, r, -.95, .28, .02)
        s.blob(p, (.27, .05, .27), "window", "root", rot=q, seg=20, rings=10, outline=False)
        n = (p - c).normalized()
        s.ring(p, .28, .065, "brown", "root", rot=Vector((0, 0, 1)).rotation_difference(q @ Vector((0, -1, 0))))
        p, q = s.on_surface(c, r, -.25, .92, .05)
        s.star(p, .27, "gold", "root", rot=q)
        for px, pz, w, h, mat in ((-1.25, .82, .24, .13, "tan"), (-.62, 1.22, .22, .10, "hull_dark"), (.98, 1.08, .20, .12, "tan"),
                                  (-1.52, .30, .13, .20, "hull_dark")):
            self.patch(s, px, pz, (w, h), mat, box=.6)
        # chimney and dish on the roof
        s.tube([(-.55, .35, 1.65), (-.56, .35, 1.95), (-.56, .35, 2.22)], [.20, .18, .18], "metal", "root", seg=16, steps=2)
        s.ring((-.56, .35, 2.24), .19, .06, "brown", "root")
        s.tube([(.45, .20, 1.72), (.47, .18, 2.05), (.52, .12, 2.30)], [.11, .08, .07], "metal", "root", seg=12, steps=3)
        self.dish(s, Vector((.60, .02, 2.45)))
        # pipe on the left side
        s.tube([(-1.75, -.35, .85), (-2.18, -.42, .80), (-2.25, -.42, .45), (-2.25, -.42, .0)], .12, "metal", "root", seg=12, steps=4)
        for z_ in (.62, .16):
            s.ring((-2.25, -.42, z_), .125, .045, "brown", "root")

    def dish(self, s, at):
        M = s.rotation((52, 0, 28))
        ring = lambda k, h: [at + M @ Vector((k * math.cos(a), k * math.sin(a), h)) for a in (2 * math.pi * i / 28 for i in range(28))]
        rows = [ring(.01, 0), ring(.25, .035), ring(.45, .115), ring(.62, .24), ring(.64, .20), ring(.46, .06), ring(.25, -.03), ring(.01, -.06)]
        fs = [(i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j) for i in range(7) for j in range(28)]
        s._add([v for row in rows for v in row], fs, "hull", {"root": 1.0}, True)
        s.tube([at, at + M @ Vector((0, 0, .25)), at + M @ Vector((0, 0, .46))], .03, "metal_dark", "root", seg=8, steps=2)
        self.ball(s, at + M @ Vector((0, 0, .50)), .08, "gold")


class Windmill(Prop):
    name = "windmill"
    HUB = (0, -.36, 2.05)

    def shape(self, s):
        s.blob((0, 0, .14), (.62, .62, .20), "rock", "root", seg=22, rings=10, box=.6)
        s.tube([(0, 0, .15), (0, 0, 1.0), (0, 0, 1.9)], [.40, .30, .23], "brown", "root", seg=18, steps=4)
        for z, r in ((.55, .375), (1.25, .29)):
            s.ring((0, 0, z), r, .05, "tan", "root")
        s.blob((0, .02, 2.05), (.32, .38, .28), "hull", "root", seg=22, rings=12)
        self.box(s, (0, -.37, .52), (.17, .05, .28), "brown_dark", round_=.6)
        self.ball(s, (0, -.30, 1.35), (.09, .05, .09), "window", outline=False)


class Blades(Prop):
    """Turns around its own centre, facing -Y."""
    name, floor = "windmill_blades", False

    def shape(self, s):
        self.ball(s, (0, -.05, 0), (.12, .13, .12), "gold")
        for i in range(4):
            a = math.radians(45 + 90 * i)
            d, side = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            s.tube([d * .08, d * .5, d * 1.05], .032, "brown", "root", seg=8, steps=2)
            s.blob(d * .68 + side * .13, (.36, .03, .17), "cream", "root", rot=(0, -math.degrees(a), 0), seg=18, rings=10, box=.45)


class Screen(Prop):
    name = "screen"

    def shape(self, s):
        self.box(s, (0, .02, .10), (.42, .26, .12), "metal_dark")
        s.tube([(0, .05, .15), (0, .05, .40), (0, .05, .62)], .10, "metal", "root", seg=12, steps=2)
        self.box(s, (0, 0, 1.05), (.66, .13, .52), "hull_dark", rot=(-8, 0, 0))
        self.box(s, (0, -.125, 1.065), (.53, .03, .40), "screen", rot=(-8, 0, 0), outline=False)
        for q in (((0, -.19, .86), (0, -.18, 1.0), (0, -.17, 1.14)),):
            s.tube(q, .025, "white", "root", seg=8, steps=2, outline=False)
        for k in (-1, 1):
            s.blob((.13 * k, -.165, 1.18), (.13, .012, .065), "white", "root", rot=(0, -28 * k, 0), seg=14, rings=8, outline=False)
        s.tube([(.45, .05, 1.5), (.47, .05, 1.66), (.50, .05, 1.80)], .022, "metal", "root", seg=8, steps=2)
        self.ball(s, (.50, .05, 1.84), .055, "coral")


class Crate(Prop):
    name = "crate"

    def shape(self, s):
        self.box(s, (0, 0, .28), (.30, .30, .28), "tan", round_=.2)
        for z in (.05, .51):
            for k in (-1, 1):
                self.box(s, (0, .285 * k, z), (.33, .045, .055), "brown", seg=12, rings=8)
                self.box(s, (.285 * k, 0, z), (.045, .33, .055), "brown", seg=12, rings=8)
        s.star((0, -.315, .28), .12, "gold", "root", outline=False)


class Bridge(Prop):
    """Leads away along +X, 3 metres."""
    name, ao, floor = "bridge", .3, False

    def shape(self, s):
        sag = lambda x: -.30 * math.sin(math.pi * x / 3)
        for i in range(11):
            x = .12 + i * .275
            self.box(s, (x, 0, sag(x)), (.118, .52, .045), "tan" if i % 3 else "brown", rot=(0, 9 * math.cos(math.pi * x / 3), 0), seg=12, rings=8)
        for y in (-.5, .5):
            for x in (0, 1.0, 2.0, 3.0):
                s.tube([(x, y, sag(x) - .1), (x, y, sag(x) + .25), (x, y, sag(x) + .52)], .055, "brown", "root", seg=10, steps=2)
            s.tube([(x, y, sag(x) + .46 - .06 * math.sin(math.pi * (x % 1))) for x in (0, .5, 1, 1.5, 2, 2.5, 3)], .026, "cream", "root", seg=8, steps=3)
