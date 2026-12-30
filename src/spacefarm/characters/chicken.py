"""SpaceChicken: a ringed alien bird, on purpose not a real chicken. Chick is its baby."""
import math
from mathutils import Vector
from .base import Character, Spring
from ..motions import chicken as moves


class SpaceChicken(Character):
    name = "space_chicken"
    view = (0, .74, 2.0)
    springs = (Spring("crest", "bob", gain=260, stiffness=240, damping=7), Spring("tail", "bob", gain=-200),
               Spring("ring", "bob", gain=120, stiffness=120, damping=5, axis="y"))
    HEAD = ((0, -.11, .86), (.225, .205, .205))
    leg_x, ring_turn = .11, True

    def bones(self, rig):
        b = rig.bone
        b("root", (0, 0, 0)); b("body", (0, 0, .26), "root")
        b("head", (0, -.05, .70), "body", own_scale=True); b("jaw", (0, -.28, .815), "head")
        b("crest", (0, -.08, 1.04), "head"); b("tail", (0, .27, .55), "body")
        b("ring", (0, 0, .50), "body", own_scale=True); b("moon", (0, 0, .50), "ring")
        for n, k in (("L", 1), ("R", -1)):
            b(f"eye.{n}", (.11 * k, -.29, .89), "head")
            b(f"wing.{n}", (.25 * k, 0, .60), "body", own_scale=True)
            b(f"leg.{n}", (self.leg_x * k, 0, .30), "root")

    def body(self, s):
        s.blob((0, .02, .48), (.29, .31, .28), "mint", "body", seg=40, rings=24)
        s.tube([(0, .02, .52), (0, -.04, .70), (0, -.10, .84)], [.25, .20, .19], "mint", ["body", "head"], seg=36)
        s.blob((0, -.135, .43), (.185, .195, .19), "shell", "body", seg=36, rings=24, outline=False)
        for x, y, z, r in ((.20, .17, .60, .035), (.12, .25, .64, .024), (-.21, .15, .58, .03), (-.10, .27, .56, .036), (0, .22, .69, .026)):
            n = Vector((x / .29, (y - .02) / .31, (z - .48) / .28)).normalized()
            s.blob(Vector((0, .02, .48)) + Vector((n.x * .29, n.y * .31, n.z * .28)), (r, .007, r), "teal", "body",
                   rot=Vector((0, -1, 0)).rotation_difference(n), outline=False)
        self.face(s)
        for i, (x, h, m) in enumerate(((-.085, .15, "lavender"), (0, .22, "pink"), (.085, .15, "lavender"))):
            s.tube([(x * .55, -.08, 1.03), (x, -.08, 1.05 + h * .55), (x * 1.75, -.10, 1.04 + h)], [.017, .012, .010], "violet", "crest", seg=10)
            s.blob((x * 1.8, -.10, 1.06 + h), .036 if i != 1 else .046, "glow" if i == 1 else m, "crest")
        for k in (-1, 0, 1):                                # comet tail
            s.tube([(0, .26, .54), (.09 * k, .40, .62 + .05 * (k == 0)), (.17 * k, .47, .78 + .09 * (k == 0))],
                   [.05, .062, .018], "pink" if k == 0 else "lavender", "tail", flat=.5)
        for n, k in (("L", 1), ("R", -1)):
            s.tube([(.24 * k, .0, .61), (.335 * k, .02, .52), (.35 * k, .06, .38)], [.045, .085, .025], "teal", f"wing.{n}", flat=.4)
            s.tube([(.345 * k, .035, .47), (.36 * k, .06, .37)], [.045, .018], "lavender", f"wing.{n}", flat=.5, outline=False)
            x = self.leg_x * k
            s.tube([(x, .0, .30), (x, 0, .05)], .024, "coral", f"leg.{n}", seg=12)
            for t in (-32, 0, 32):
                a = math.radians(t)
                s.tube([(x, 0, .03), (x + .085 * math.sin(a), -.085 * math.cos(a), .028)], [.024, .03], "coral", f"leg.{n}", seg=12)
        s.ring((0, 0, .47), .45, .034, "gold", "ring", rot=(-10, 12, 0), flat=.35)
        s.blob(Vector((0, 0, .47)) + s.rotation((-10, 12, 0)) @ Vector((.45, 0, 0)), .052, "lavender", "moon")

    def face(self, s):
        h = self.HEAD
        s.blob(*h, "mint", "head", seg=36, rings=22)
        for n, k in (("L", 1), ("R", -1)):
            s.decal(h, .112 * k, .025, (.07, .08), "white", f"eye.{n}", thick=.012, outline=False)
            self.eye(s, h, .108 * k, .02, (.05, .063), f"eye.{n}", mat="violet", parent_lift=.012)
            s.decal(h, .108 * k, .02, (.028, .038), "ink", f"eye.{n}", lift=.022, thick=.01, outline=False)
            s.decal(h, .165 * k, -.065, (.032, .02), "blush", "head", thick=.007, outline=False)
        s.star(s.on_surface(*h, 0, .13, .012)[0], .038, "gold", "head", rot=(-38, 0, 0), outline=False)
        s.blob((0, -.325, .835), (.044, .055, .025), "coral", "head", rot=(12, 0, 0))
        s.blob((0, -.312, .808), (.033, .04, .015), "coral", "jaw", rot=(12, 0, 0))

    def motions(self):
        return [m() for m in moves.ALL]


class Chick(SpaceChicken):
    name = "chick"
    view = (0, .30, .92)
    pace = 1.45
    springs = (Spring("crest", "bob", gain=420, stiffness=320, damping=8), Spring("tail", "bob", gain=-300))
    BODY, leg_x, ring_turn = ((0, 0, .22), (.165, .155, .165)), .06, False

    def bones(self, rig):
        b = rig.bone
        b("root", (0, 0, 0)); b("body", (0, 0, .07), "root")
        b("head", (0, 0, .20), "body"); b("jaw", (0, -.15, .20), "head")
        b("crest", (0, 0, .38), "head"); b("tail", (0, .14, .20), "body")
        for n, k in (("L", 1), ("R", -1)):
            b(f"eye.{n}", (.065 * k, -.145, .245), "head"); b(f"wing.{n}", (.15 * k, 0, .23), "body")
            b(f"leg.{n}", (.06 * k, 0, .09), "root")

    def body(self, s):
        c, r = self.BODY
        # one round egg: belly follows the body bone, face follows the head bone
        s.blob(c, r, "chick", "body", seg=36, rings=24, cut=lambda x, y, z: z > .215)
        s.blob(c, r, "chick", "head", seg=36, rings=24, cut=lambda x, y, z: z < .205)
        s.blob((0, -.062, .165), (.10, .112, .09), "white", "body", outline=False)

        def crack(a):                                       # eggshell hat, zigzag edge, lower at the back
            tooth = abs(2 * ((a / (2 * math.pi) * 9) % 1) - 1)
            return .36 + .24 * tooth - .30 * max(0, math.sin(a))
        s.dome((0, .004, .228), (.184, .174, .182), "shell", "head", crack)
        for x, y, q in ((.07, -.08, .02), (-.09, -.03, .025), (.02, .10, .022), (-.03, -.10, .014)):
            n = Vector((x, y, .13)).normalized()
            s.blob(Vector((0, .004, .228)) + Vector((n.x * .182, n.y * .172, n.z * .182)), (q, .005, q), "lavender", "head",
                   rot=Vector((0, -1, 0)).rotation_difference(n), outline=False)
        s.tube([(0, 0, .39), (.008, 0, .455)], .007, "violet", "crest", seg=8)
        s.star((.008, 0, .485), .034, "glow", "crest")
        for n, k in (("L", 1), ("R", -1)):
            self.eye(s, (c, r), .066 * k, .025, (.024, .033), f"eye.{n}")
            s.decal((c, r), .108 * k, -.015, (.02, .012), "blush", "body", thick=.005, outline=False)
            s.tube([(.145 * k, 0, .235), (.195 * k, .012, .20), (.205 * k, .02, .15)], [.022, .036, .012], "gold", f"wing.{n}", flat=.45)
            s.tube([(.06 * k, 0, .09), (.06 * k, 0, .02)], .012, "coral", f"leg.{n}", seg=10)
            for t in (-32, 0, 32):
                a = math.radians(t)
                s.tube([(.06 * k, 0, .014), (.06 * k + .038 * math.sin(a), -.038 * math.cos(a), .013)], [.011, .014], "coral", f"leg.{n}", seg=10)
        s.tube([(0, .14, .20), (0, .19, .25)], [.03, .012], "lavender", "tail", seg=12)
        s.blob((0, -.168, .207), (.022, .028, .013), "coral", "head", rot=(10, 0, 0))
        s.blob((0, -.162, .194), (.016, .02, .008), "coral", "jaw", rot=(10, 0, 0))
