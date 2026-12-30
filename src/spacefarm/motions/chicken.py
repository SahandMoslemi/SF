"""Moves for the space chicken and its chicks."""
from .base import Gait, Motion, ease, keys, wave


class BirdMotion(Motion):
    body = "body"

    @staticmethod
    def scale_of(ch):
        return .42 if ch.name == "chick" else 1.0

    def orbit(self, p, u, ch, turns=1):
        """The little moon travels along the ring."""
        if ch.ring_turn:
            import math
            from ..sculptor import Sculptor
            M = Sculptor.rotation((-10, 12, 0))
            a = 2 * math.pi * u * turns
            from mathutils import Vector
            p.move("moon", *(M @ Vector((.45 * math.cos(a) - .45, .45 * math.sin(a), 0))))

    def wings(self, p, angle):
        p.rot("wing.L", y=-angle)
        p.rot("wing.R", y=angle)


class Idle(BirdMotion):
    name, seconds, blinks = "idle", 2.6, (.3, .8)

    def pose(self, p, u, ch):
        k = self.scale_of(ch)
        b = wave(u)
        p.move("body", z=.008 * k * b)
        p.squash("body", -.03 * b)
        look = keys(u, (.10, 0), (.16, 1), (.42, 1), (.48, -1), (.76, -1), (.82, 0))   # quick bird looks
        p.rot("head", z=16 * look, y=7 * look)
        self.wings(p, 4 + 5 * wave(u, shift=-.1))
        self.orbit(p, u, ch)


class Walk(BirdMotion):
    name, seconds, blinks = "walk", .9, ()
    gait = Gait(.34, .09, .54)

    @property
    def stride(self):
        return self.gait.stride

    def pose(self, p, u, ch):
        k = self.scale_of(ch)
        for leg, off in (("leg.L", 0), ("leg.R", .5)):
            y, z, pitch = self.gait.foot(u + off)
            p.move(leg, y=y * k, z=z * k)
        p.move("body", z=k * .018 * wave(u, 2, .1))
        p.rot("body", y=6 * wave(u, shift=.02), x=3)
        p.squash("body", -.03 * wave(u, 2, .1))
        thrust = keys((u * 2) % 1, (0, 0), (.35, 1), (1, 0))  # head pushes forward, then waits
        p.move("head", y=-.05 * k * thrust + .02 * k)
        p.rot("head", y=-6 * wave(u, shift=.02), x=-3)
        self.wings(p, 8 + 7 * wave(u, 2))
        self.orbit(p, u, ch)


class Peck(BirdMotion):
    name, seconds, blinks = "peck", 1.8, (.8,)

    def pose(self, p, u, ch):
        k = self.scale_of(ch)
        down = keys(u, (0, 0), (.14, -.15), (.24, 1), (.33, .55), (.42, 1), (.51, .55), (.60, 1), (.74, 0))
        p.rot("body", x=30 * down)
        p.move("body", z=-.02 * k * max(down, 0))
        p.move("head", y=-.05 * k * down, z=-.09 * k * down)
        p.rot("head", x=26 * down)
        p.rot("jaw", x=14 * max(0, wave(u, 5)) * (down > .3))
        p.rot("tail", x=-10 * down)
        self.wings(p, 6 + 12 * max(down, 0))
        self.orbit(p, u, ch)


class Flutter(BirdMotion):
    """Flaps and floats for a moment."""
    name, seconds, blinks = "flutter", 1.5, ()

    def pose(self, p, u, ch):
        k = self.scale_of(ch)
        crouch = keys(u, (0, 0), (.12, 1), (.22, 0), (.80, 0), (.88, 1), (1, 0))
        up = keys(u, (.18, 0), (.42, 1), (.62, 1), (.82, 0))
        p.move("root", z=.26 * k * up + .012 * k * wave(u, 6) * up)
        p.move("body", z=-.05 * k * crouch)
        p.squash("body", .12 * crouch - .06 * up)
        self.wings(p, 8 + up * (62 + 40 * wave(u, 8)))
        for s, d in (("L", 0), ("R", .5)):
            p.rot(f"leg.{s}", x=(20 + 10 * wave(u, 5, d)) * up)
        p.rot("head", x=-8 * up + 6 * crouch)
        p.rot("jaw", x=16 * up)
        self.orbit(p, u, ch, 2)


ALL = [Idle, Walk, Peck, Flutter]
