"""Moves for the sheep and the lamb."""
from .base import Gait, Motion, ease, keys, wave

LEGS = (("legF.L", 0), ("legB.R", .08), ("legF.R", .5), ("legB.L", .58))


class SheepMotion(Motion):
    body = "body"

    @staticmethod
    def scale_of(ch):
        return .55 if ch.name == "lamb" else 1.0


class Idle(SheepMotion):
    name, seconds, blinks = "idle", 2.6, (.55, .63)

    def pose(self, p, u, ch):
        b = wave(u)
        p.move("body", z=.006 * b)
        p.squash("body", -.028 * b)
        p.rot("head", x=2 * wave(u, shift=-.15), y=6 * wave(u, shift=.2))
        flick = keys(u, (.30, 0), (.34, 1), (.38, 0), (.42, 1), (.47, 0))
        p.rot("ear.L", y=-24 * flick)
        p.rot("tail", z=16 * wave(u, 4) * keys(u, (.65, 0), (.75, 1), (.88, 1), (.98, 0)))


class Walk(SheepMotion):
    name, seconds, blinks = "walk", 1.0, (.4,)
    gait = Gait(.36, .07, .56)

    @property
    def stride(self):
        return self.gait.stride

    def pose(self, p, u, ch):
        k = self.scale_of(ch)
        for leg, off in LEGS:
            y, z, _ = self.gait.foot(u + off)
            p.move(leg, y=y * k, z=z * k)
        p.move("body", z=k * .016 * wave(u, 2, .1))
        p.squash("body", -.025 * wave(u, 2, .1))
        p.rot("body", y=3.5 * wave(u), x=1.5 * wave(u, 2))
        p.rot("head", x=4 * wave(u, 2, -.12), y=-3 * wave(u))
        p.rot("tail", z=14 * wave(u, 2))


class Eat(SheepMotion):
    name, seconds, blinks = "eat", 2.6, (.5,)

    def pose(self, p, u, ch):
        k = self.scale_of(ch)
        down = keys(u, (0, 0), (.20, 1), (.74, 1), (.94, 0))
        munch = down * wave(u, 9)
        p.rot("body", x=9 * down)
        p.move("body", z=-.03 * k * down)
        p.move("head", z=-.135 * k * down * (.55 if k < 1 else 1), y=-.09 * k * down)
        p.rot("head", x=20 * down + 3 * munch, y=2 * wave(u, 4.5) * down)
        p.scale("head", 1 + .012 * munch, 1, 1 - .025 * munch)
        p.rot("tail", z=14 * wave(u, 6) * down)


class Jump(SheepMotion):
    name, seconds, blinks = "jump", 1.0, ()

    def pose(self, p, u, ch):
        k = self.scale_of(ch)
        down = keys(u, (0, .4), (.16, 1), (.28, 0), (.72, 0), (.84, 1), (1, .4))
        air = max(0, min(1, (u - .28) / .44))
        jump = 4 * air * (1 - air)
        p.move("root", z=.24 * k * jump)
        p.move("body", z=-.05 * k * down)
        p.squash("body", .14 * down - .10 * jump)
        p.rot("body", x=-9 * wave(air, .5, .25) * ease(jump * 3))
        for leg, _ in LEGS:
            p.rot(leg, x=(-24 if "F" in leg else 24) * jump)
        p.rot("head", x=8 * down - 8 * jump)
        for e in ch.eyes:
            p.close_eye(e, ease(jump * 1.5))


ALL = [Idle, Walk, Eat, Jump]
