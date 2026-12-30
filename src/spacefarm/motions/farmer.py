"""Moves for the boy and the girl."""
from mathutils import Vector
from .base import Gait, Motion, ease, keys, wave


def arm(p, side, swing=0, lift=0, bend=0, turn=0):
    """swing: forward, lift: out to the side, bend: elbow, all in degrees."""
    k = 1 if side == "R" else -1
    p.rot(f"arm.{side}", x=-swing, y=lift * k, z=turn * k)
    p.rot(f"fore.{side}", x=-bend)


class Idle(Motion):
    name, seconds, blinks = "idle", 2.5, (.62,)

    def pose(self, p, u, ch):
        b = wave(u)
        p.move("hips", z=-.012 + .010 * b)
        p.squash("spine", -.025 * b)
        p.rot("head", x=1.5 * wave(u, shift=-.12), y=2.0 * wave(u, shift=.25))
        for s in "LR":
            arm(p, s, swing=4, lift=3 + 4 * wave(u, shift=-.1), bend=10)


class Walk(Motion):
    name, seconds, blinks = "walk", 1.0, (.8,)
    gait, lean, swing, bob, drop = Gait(.46, .09), 5, 32, .020, .035
    elbow = 25

    @property
    def stride(self):
        return self.gait.stride

    def pose(self, p, u, ch):
        for s, off in (("L", 0), ("R", .5)):
            y, z, pitch = self.gait.foot(u + off)
            p.move(f"foot.{s}", y=y, z=z)
            p.rot(f"foot.{s}", x=pitch)
            arm(p, s, swing=self.swing * wave(u + off, shift=-.25), lift=4, bend=self.elbow)
        p.move("hips", z=-self.drop - self.bob * wave(u, 2, .20), x=.018 * wave(u, shift=.02))
        p.squash("spine", .035 * wave(u, 2, .16))
        p.rot("hips", x=self.lean * .4, z=6 * wave(u, shift=.25))
        p.rot("spine", x=self.lean * .6, z=-10 * wave(u, shift=.25))
        p.rot("head", x=-self.lean * .6 + 1.5 * wave(u, 2), y=3 * wave(u, shift=.05), z=4 * wave(u, shift=.25))


class Run(Walk):
    name, seconds, blinks = "run", .62, ()
    gait, lean, swing, bob, drop, elbow = Gait(.80, .15, .36), 15, 55, .045, .045, 75


class Wave(Motion):
    name, seconds, blinks = "wave", 2.0, (.15, .85)

    def pose(self, p, u, ch):
        up = keys(u, (0, 0), (.18, 1), (.82, 1), (1, 0))
        flick = up * wave(u, 4)
        arm(p, "R", lift=78 * up, bend=0, swing=26 * up)
        p.rot("fore.R", y=up * (8 + 30 * flick))
        arm(p, "L", swing=4, lift=4 + 4 * up, bend=12)
        p.move("hips", z=-.012 + .012 * wave(u, 2))
        p.rot("spine", y=4 * up)
        p.rot("head", y=7 * up + 1.5 * flick, x=-2 * up)


class Water(Motion):
    name, seconds, blinks = "water", 2.5, (.5,)

    def pose(self, p, u, ch):
        tip = keys(u, (0, 0), (.20, 1), (.80, 1), (1, 0))   # slow in, hold, slow out
        self.show(p, "can")
        arm(p, "R", swing=76 + 10 * tip, lift=-10, bend=20, turn=8)
        p.rot("can", x=90 + 42 * tip + 3 * tip * wave(u, 4))   # level, then pour
        arm(p, "L", swing=22, lift=-2, bend=42)
        p.move("hips", z=-.02 - .015 * tip)
        p.rot("spine", x=4 + 8 * tip)
        p.rot("head", x=3 + 6 * tip, y=4 * tip, z=-6)

    def late(self, p, u, ch):
        ob = ch.armature
        tipbone = ob.pose.bones["can"]
        rest = Vector((-.385, -.36, .30))
        spout = tipbone.matrix @ tipbone.bone.matrix_local.inverted() @ rest
        for i in range(1, 5):
            t = (u * 6 + i / 4) % 1                         # each drop falls in a repeating arc
            on = .24 < u < .84
            fall = Vector((.02 * (i - 2.5), -.10 * t, -.55 * t * t))
            pos = spout + fall
            p.m[f"drop{i}"] = list(pos - ch.rig.heads[f"drop{i}"])
            self.show(p, f"drop{i}", 1.0 if on and pos.z > .03 else .0001)


class Harvest(Motion):
    name, seconds, loop, blinks = "harvest", 2.2, False, (.72,)

    def pose(self, p, u, ch):
        crouch = keys(u, (0, 0), (.22, 1), (.38, 1.08), (.52, -.12), (.62, 0), (1, 0))
        reach = keys(u, (0, 0), (.22, 1), (.38, 1), (.55, 0))
        hold = keys(u, (.38, 0), (.55, 1), (.88, 1), (1, .0))
        p.move("hips", z=-.10 * max(crouch, 0) + .03 * max(-crouch, 0), y=.05 * reach)
        p.squash("spine", .06 * crouch)
        p.rot("spine", x=30 * reach - 5 * hold)
        p.rot("head", x=8 * reach - 8 * hold, y=5 * hold * wave(u, 3))
        for s in "LR":
            arm(p, s, swing=50 * reach + 74 * hold, lift=-18 * reach - 8 * hold, bend=12 * reach + 8 * hold, turn=16 * reach + 24 * hold)

    def late(self, p, u, ch):
        bones = ch.armature.pose.bones
        hands = (bones["fore.L"].tail + bones["fore.R"].tail) / 2
        grow = keys(u, (.30, .0), (.42, 1.15), (.50, 1), (.90, 1), (1, 0))
        self.show(p, "berry", grow)
        p.m["berry"] = list(hands + Vector((0, -.09, .03)) - ch.rig.heads["berry"])


class Cheer(Motion):
    name, seconds, blinks = "cheer", 1.0, ()
    HEIGHT = .20

    def pose(self, p, u, ch):
        down = keys(u, (0, .5), (.14, 1), (.26, 0), (.74, 0), (.86, 1), (1, .5))
        air = max(0, min(1, (u - .26) / .48))
        jump = 4 * air * (1 - air) * self.HEIGHT              # speed ramp: fast up, floaty top
        p.move("root", z=jump)
        p.move("hips", z=-.075 * down)
        p.squash("spine", .10 * down - .07 * (jump / self.HEIGHT))
        for s in "LR":
            k = 1 if s == "L" else -1
            tuck = jump / self.HEIGHT
            p.move(f"foot.{s}", z=.05 * tuck, y=.04 * tuck, x=.03 * k * tuck)
            p.rot(f"foot.{s}", x=18 * tuck)
            arm(p, s, lift=30 + 52 * tuck, swing=8 + 14 * tuck, bend=0)
            p.rot(f"fore.{s}", y=(-1 if s == "L" else 1) * 12 * tuck)
            p.close_eye(f"eye.{s}", ease(tuck * 1.5))
        p.rot("head", x=6 * down - 10 * tuck)


ALL = [Idle, Walk, Run, Wave, Water, Harvest, Cheer]
