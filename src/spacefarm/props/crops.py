"""Soil and three crops, each with three growth stages. A plot is 1.25 m wide."""
import math
from mathutils import Vector
from .base import Prop


class Soil(Prop):
    name, floor = "soil", False

    def shape(self, s):
        self.box(s, (0, 0, .0), (.62, .56, .085), "soil", round_=.28, seg=28, rings=10)
        for y in (-.32, 0, .32):
            s.tube([(-.48, y, .075), (0, y, .09), (.48, y, .075)], .075, "soil_dark", "root", seg=10, steps=4, flat=1.0, outline=False)
        for x, y in ((-.58, -.42), (.56, -.46), (.60, .30), (-.55, .44), (.05, -.56)):
            self.ball(s, (x, y, .03), (.10, .08, .065), "soil", seg=12, rings=7)


class Crop(Prop):
    """The same three plants, bigger and richer at every stage."""
    SPOTS = ((-.30, .17), (.30, .19), (.0, -.19))
    stage, floor, ao, detail = 0, False, .25, .55

    def shape(self, s):
        for i, (x, y) in enumerate(self.SPOTS):
            self.plant(s, Vector((x, y, .10)), 40 * i, i)

    def leaves(self, s, o, turn, count, length, height, width, mat="leaf"):
        for i in range(count):
            a = math.radians(turn + 360 * i / count)
            self.leaf(s, o, o + Vector((length * math.cos(a), length * math.sin(a), height)), width, mat, bend=.35)

    def plant(self, s, o, turn, i):
        if self.stage == 0:
            s.tube([o, o + Vector((.01, 0, .05)), o + Vector((0, 0, .11))], .016, "leaf", "root", seg=8, steps=2)
            self.leaves(s, o + Vector((0, 0, .10)), turn, 2, .11, .07, .042)
        elif self.stage == 1:
            s.tube([o, o + Vector((.015, 0, .12)), o + Vector((0, 0, .26))], .020, "leaf", "root", seg=8, steps=2)
            self.leaves(s, o + Vector((0, 0, .02)), turn, 4, .20, .10, .060)
            self.ball(s, o + Vector((0, 0, .30)), (.055, .055, .070), "leaf", seg=12, rings=8)
        else:
            self.leaves(s, o + Vector((0, 0, .02)), turn, 5, .23, .10, .066)
            self.ripe(s, o, turn)

    def ripe(self, s, o, turn):
        raise NotImplementedError


class StarBerry(Crop):
    def ripe(self, s, o, turn):
        s.tube([o, o + Vector((.01, 0, .12)), o + Vector((0, 0, .22))], .024, "leaf", "root", seg=8, steps=2)
        self.berry(s, o + Vector((0, 0, .33)), 1.0, turn)

    @classmethod
    def berry(cls, s, c, k, turn):
        """The fruit alone, k times its normal size. The button icon uses it too."""
        cls.ball(s, c, (.150 * k, .150 * k, .140 * k), "berry_pink", seg=20, rings=12)
        cls.ball(s, c + Vector((-.055, -.125, .055)) * k, (.034 * k, .02 * k, .026 * k), "shine", seg=8, rings=6, outline=False)
        for i in range(4):
            a = math.radians(turn + 90 * i)
            cls.leaf(s, c + Vector((0, 0, .135)) * k, c + Vector((.12 * math.cos(a), .12 * math.sin(a), .125)) * k, .032 * k, bend=.2)
        s.star(c + Vector((0, -.01, .235)) * k, .085 * k, "glow", "root")


class CrystalBerry(Crop):
    def ripe(self, s, o, turn):
        for x, h, r in ((0, .40, .115), (-.13, .25, .085), (.13, .27, .09)):
            s.tube([o, o + Vector((x * .5, 0, h * .6)), o + Vector((x, 0, h))], .017, "teal", "root", seg=8, steps=2)
            self.ball(s, o + Vector((x, 0, h + r * .8)), r, "berry_blue", seg=18, rings=11)
            self.ball(s, o + Vector((x - r * .35, -r * .8, h + r * 1.15)), (r * .24, r * .12, r * .2), "shine", seg=8, rings=6, outline=False)


class MoonFlower(Crop):
    def ripe(self, s, o, turn):
        s.tube([o, o + Vector((.03, 0, .22)), o + Vector((0, 0, .40))], .022, "leaf", "root", seg=8, steps=3)
        c = o + Vector((0, 0, .44))
        for i in range(6):
            a = 2 * math.pi * i / 6
            s.blob(c + Vector((.115 * math.cos(a), .115 * math.sin(a), .015)), (.095, .062, .034), "lavender", "root",
                   rot=(0, -20, math.degrees(a)), seg=14, rings=8)
        self.ball(s, c + Vector((0, 0, .045)), (.070, .070, .055), "glow", seg=14, rings=8)


for _base, _label in ((StarBerry, "star"), (CrystalBerry, "crystal"), (MoonFlower, "moon")):
    for _n in range(3):
        _cls = type(f"{_base.__name__}{_n + 1}", (_base,), {"name": f"crop_{_label}_{_n + 1}", "stage": _n})
        globals()[_cls.__name__] = _cls
