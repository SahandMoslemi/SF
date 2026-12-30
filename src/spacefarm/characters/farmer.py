"""Farmer: the shared astronaut body, built in layers. Boy and Girl add the rest."""
import math
from mathutils import Vector
from .base import Character, Spring
from ..motions import farmer as moves


class Farmer(Character):
    view = (0, .80, 2.05)
    props = ("can", "berry", "drop1", "drop2", "drop3", "drop4")
    springs = (Spring("pack", "bob", gain=-160), Spring("antenna", "bob", gain=300, stiffness=260, damping=7))
    skin, hair, accent, accent2 = "skin", "hair_boy", "mint", "teal"
    HELMET = ((0, 0, 1.08), (.47, .45, .45))
    HEAD = ((0, -.02, 1.05), (.385, .36, .36))

    def bones(self, rig):
        b = rig.bone
        b("root", (0, 0, 0)); b("hips", (0, 0, .40), "root")
        b("spine", (0, 0, .46), "hips"); b("head", (0, 0, .70), "spine", own_scale=True)
        b("eye.L", (.15, -.35, 1.02), "head"); b("eye.R", (-.15, -.35, 1.02), "head")
        b("pack", (0, .15, .55), "spine", own_scale=True); b("antenna", (.44, 0, 1.22), "head")
        for s, n in ((1, "L"), (-1, "R")):
            b(f"arm.{n}", (.17 * s, 0, .63), "spine", (.29 * s, -.005, .50), own_scale=True)
            b(f"fore.{n}", (.29 * s, -.005, .50), f"arm.{n}", (.37 * s, -.03, .37))
            b(f"foot.{n}", (.11 * s, 0, .10), "root")
            b(f"thigh.{n}", (.11 * s, 0, .40), "hips", (.11 * s, -.05, .25), own_scale=True)
            b(f"shin.{n}", (.11 * s, -.05, .25), f"thigh.{n}", (.11 * s, 0, .10))
            rig.leg_ik(f"shin.{n}", f"foot.{n}")
        b("can", (-.385, -.04, .33), "fore.R"); b("berry", (0, -.30, .5), "root")
        for i in range(1, 5):
            b(f"drop{i}", (0, 0, .3), "root")

    def body(self, s):
        self.layer_body(s); self.layer_suit(s); self.layer_gear(s)
        self.layer_helmet(s); self.tools(s); self.extras(s)

    # 1. body
    def layer_body(self, s):
        s.blob(*self.HEAD, self.skin, "head", seg=40, rings=24)
        for n, k in (("L", 1), ("R", -1)):
            self.eye(s, self.HEAD, .15 * k, -.045, (.044, .068), f"eye.{n}")
            s.decal(self.HEAD, .235 * k, -.135, (.05, .032), "blush", "head", thick=.006, outline=False)
            s.tube([s.on_surface(*self.HEAD, k * x, z, .004)[0] for x, z in ((.115, .068), (.155, .08), (.195, .066))],
                   .009, self.hair, "head", seg=8, outline=False)
        self.smile(s, self.HEAD, -.15, .042, "head")

    # 2. suit
    def layer_suit(self, s):
        s.blob((0, 0, .56), (.215, .175, .23), "cream", "spine", taper=.12)
        s.blob((0, 0, .41), (.19, .16, .11), "cream", "hips")
        for n, k in (("L", 1), ("R", -1)):
            s.tube([(.10 * k, 0, .41), (.11 * k, -.03, .25), (.11 * k, 0, .11)], [.095, .09, .085], "cream",
                   [f"thigh.{n}", f"shin.{n}"])
            s.tube([(.15 * k, 0, .64), (.29 * k, -.005, .50), (.365 * k, -.028, .38)], [.085, .078, .07], "cream",
                   [f"arm.{n}", f"fore.{n}"])

    # 3. gear
    def layer_gear(self, s):
        s.ring((0, 0, .455), .19, .028, "brown", "hips", squash=(1.03, .87))
        s.blob((0, -.178, .455), (.036, .016, .03), "gold", "hips", box=.5)
        s.blob((0, -.168, .585), (.085, .022, .05), "white", "spine", box=.5, rot=(8, 0, 0))
        s.star((-.035, -.192, .588), .026, "gold", "spine", outline=False)
        s.blob((.035, -.190, .598), (.02, .008, .012), self.accent, "spine", outline=False)
        s.blob((.035, -.187, .570), (.02, .008, .008), "coral", "spine", outline=False)
        for n, k in (("L", 1), ("R", -1)):
            s.ring((.11 * k, 0, .145), .083, .025, "tan", f"foot.{n}")
            s.blob((.11 * k, -.035, .068), (.092, .135, .072), "brown", f"foot.{n}", box=.85)
            s.blob((.11 * k, -.035, .022), (.098, .142, .024), "brown_dark", f"foot.{n}", box=.7)
            s.ring((.355 * k, -.026, .395), .066, .02, self.accent, f"fore.{n}", rot=(0, 32 * -k, 0))
            s.blob((.385 * k, -.035, .335), (.07, .068, .072), "tan", f"fore.{n}")
            s.blob((.35 * k, -.09, .345), (.026, .032, .03), "tan", f"fore.{n}", outline=False)
            s.tube([(.12 * k, .13, .66), (.145 * k, -.08, .70), (.15 * k, -.155, .58), (.13 * k, -.13, .47)], .02,
                   "brown", "spine", flat=.6)
        s.blob((0, .26, .55), (.175, .115, .185), "brown", "pack", box=.6)
        s.blob((0, .27, .665), (.185, .125, .075), "brown_dark", "pack", box=.65)
        s.blob((0, .375, .50), (.11, .035, .075), "tan", "pack", box=.6)
        s.blob((0, .40, .635), (.022, .014, .03), "gold", "pack", box=.6)
        s.tube([(.21, .26, .46), (.21, .26, .62)], .042, self.accent, "pack")

    # 4. helmet
    def layer_helmet(self, s):
        c, r = self.HELMET
        ox, oz, zc = .355, .30, -.045

        def opening(x, y, z):
            return y < 0 and (x / ox) ** 2 + ((z - c[2] - zc) / oz) ** 2 < 1
        s.blob(c, r, "white", "head", seg=112, rings=72, cut=opening)
        s.blob(c, tuple(v - .028 for v in r), "peach", "head", seg=80, rings=52, cut=opening, outline=False)
        rim = [s.on_surface(c, r, ox * math.cos(a), zc + oz * math.sin(a), -.008)[0]
               for a in (2 * math.pi * i / 28 for i in range(28))]
        s.tube(rim, .034, "cream", "head", seg=12, steps=3, closed=True)
        for k in (1, -1):
            s.blob((.462 * k, 0, 1.06), (.045, .115, .115), self.accent, "head")
            s.blob((.500 * k, 0, 1.06), (.02, .065, .065), "white", "head")
        s.tube([(.47, 0, 1.15), (.50, 0, 1.36)], .012, "tan", "antenna", seg=10)
        s.blob((.505, 0, 1.40), .038, "gold", "antenna")
        for x, y, z, a in ((-.20, -.22, .33, .10), (.10, .30, .28, .12), (.30, -.10, .30, .07), (-.30, .27, .05, .09)):
            n = Vector((x / r[0], y / r[1], z / r[2])).normalized()
            p = Vector(c) + Vector((n.x * r[0], n.y * r[1], n.z * r[2]))
            s.blob(p, (a, .008, a * .8), "peach", "head", rot=Vector((0, -1, 0)).rotation_difference(n), outline=False)

    def tools(self, s):
        x, y, z = -.385, -.04, .33           # right hand holds the handle
        s.blob((x, y - .05, z - .16), (.10, .115, .095), "blue", "can", box=.6)
        s.ring((x, y - .05, z - .075), .078, .014, "white", "can")
        s.tube([(x, y + .05, z - .09), (x, y + .04, z), (x, y - .06, z + .012), (x, y - .13, z - .08)], .017, "white", "can")
        s.tube([(x, y - .14, z - .19), (x, y - .23, z - .13), (x, y - .29, z - .05)], [.03, .024, .02], "blue", "can")
        s.blob((x, y - .305, z - .035), (.045, .022, .045), "white", "can", rot=(-40, 0, 0))
        for i in range(1, 5):
            s.blob((0, 0, .3), (.02, .02, .032), "water", f"drop{i}", taper=.5, outline=False)
        s.blob((0, -.30, .5), (.105, .1, .1), "coral", "berry")
        for a in range(5):
            t = 2 * math.pi * a / 5
            s.blob((.045 * math.sin(t), -.30 + .045 * math.cos(t), .60), (.022, .05, .014), "leaf", "berry",
                   rot=(18 * math.cos(t), 0, -math.degrees(t)))
        s.star((0, -.30, .67), .05, "glow", "berry")

    def extras(self, s):
        pass

    def locks(self, s, items, y=-.36):
        """Chunky hair pieces: x, z, width, height, tilt."""
        for x, z, w, h, tilt in items:
            p, q = s.on_surface(*self.HEAD, x, z, .008)
            s.blob(p, (w, .035, h), self.hair, "head", rot=q @ s.rotation((0, tilt, 0)).to_quaternion(), taper=-.25)

    def hair_cap(self, s, line=.16):
        c, r = self.HEAD
        s.blob(c, tuple(v + .022 for v in r), self.hair, "head", seg=48, rings=30,
               cut=lambda x, y, z: y < -.04 and z < c[2] + line)

    def motions(self):
        return [m() for m in moves.ALL]


class Boy(Farmer):
    name = "boy"

    def extras(self, s):
        self.hair_cap(s)
        self.locks(s, [(-.24, .175, .075, .085, 28), (-.12, .195, .08, .105, 14), (.02, .19, .085, .115, -8),
                       (.15, .195, .075, .10, -22), (.26, .165, .065, .085, -34), (-.325, .06, .038, .10, 8), (.325, .06, .038, .10, -8)])


class Girl(Farmer):
    name = "girl"
    skin, hair, accent, accent2 = "skin", "hair_girl", "pink", "lavender"
    springs = Farmer.springs + (Spring("hair.L", "bob", gain=-190, axis="x"), Spring("hair.R", "bob", gain=-190, axis="x"))

    def bones(self, rig):
        super().bones(rig)
        for n, k in (("L", 1), ("R", -1)):
            rig.bone(f"hair.{n}", (.25 * k, -.10, .76), "head", own_scale=True)

    def extras(self, s):
        self.hair_cap(s, .17)
        self.locks(s, [(-.20, .20, .10, .10, 38), (-.07, .225, .09, .09, 22), (.09, .215, .10, .095, -28),
                       (.22, .185, .09, .10, -42), (-.325, .02, .045, .17, 6), (.325, .02, .045, .17, -6)])
        for n, k in (("L", 1), ("R", -1)):           # braids over the shoulders
            for i, (x, z, r) in enumerate(((.255, .72, .06), (.275, .64, .064), (.28, .555, .058), (.275, .48, .048))):
                s.blob((x * k, -.155 - .012 * i, z), (r, r * .85, r * .85), self.hair, f"hair.{n}")
            s.ring((.275 * k, -.195, .435), .03, .017, "lavender", f"hair.{n}")
            s.blob((.275 * k, -.20, .39), (.04, .036, .05), self.hair, f"hair.{n}", taper=-.3)
            for dx, dz in ((.045, .012), (.05, -.018)):   # lashes
                p = s.on_surface(*self.HEAD, .15 * k + dx * k, -.015 + dz, .008)[0]
                s.tube([p, p + Vector((.022 * k, 0, .014))], .006, "ink", f"eye.{n}", seg=8, outline=False)
        c, r = self.HELMET                                  # star flower on the helmet
        p, q = s.on_surface(c, r, -.27, .29, .012)
        for a in range(5):
            d = q @ Vector((.05 * math.sin(a * 1.2566), 0, .05 * math.cos(a * 1.2566)))
            s.blob(p + d, (.036, .018, .036), "lavender", "head", rot=q)
        s.blob(p + q @ Vector((0, -.014, 0)), (.026, .02, .026), "gold", "head", rot=q)
