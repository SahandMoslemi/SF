"""Motion: base class. Subclasses only write pose(p, u) where u runs from 0 to 1."""
import math
import bpy
from ..rig import Pose

TAU = 2 * math.pi


def wave(u, n=1, shift=0.0):
    return math.sin(TAU * (u * n + shift))


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def keys(u, *points):
    """Smooth value through (time, value) pairs."""
    if u <= points[0][0]:
        return points[0][1]
    for (a, x), (b, y) in zip(points, points[1:]):
        if u <= b:
            return x + (y - x) * ease((u - a) / (b - a))
    return points[-1][1]


class Motion:
    name, seconds, loop = "motion", 1.0, True
    FPS = 24
    blinks = ()
    body = "hips"            # bone whose height drives the springs
    stride = 0.0             # metres travelled in one loop

    def frames(self, character):
        return max(8, round(self.seconds * self.FPS / character.pace))

    def pose(self, p, u, ch):
        raise NotImplementedError

    def late(self, p, u, ch):
        """Runs after the skeleton is solved (to put props in hands)."""

    def speed(self, character):
        return self.stride * self.scale_of(character) * self.FPS / self.frames(character)

    @staticmethod
    def scale_of(character):
        return 1.0

    def blink(self, p, u, ch, n):
        for e in ch.eyes:
            if e not in p.s:
                p.close_eye(e, max([1 - ease(abs(u - t) * n / 3) for t in self.blinks] or [0]))

    def bake(self, ch):
        n = self.frames(ch)
        rig, ob = ch.rig, ch.armature
        ob.animation_data_create()
        action = bpy.data.actions.new(f"{ch.name}_{self.name}")
        action.use_fake_user = True
        ob.animation_data.action = action
        span = n if self.loop else n - 1
        poses = []
        for i in range(n):
            p = Pose()
            for prop in ch.props:
                p.scale(prop, .0001)
            self.pose(p, i / span, ch)
            self.blink(p, i / span, ch, n)
            poses.append(p)
        drive = [p.m.get(self.body, (0, 0, 0))[2] + p.m.get("root", (0, 0, 0))[2] for p in poses]
        for s in ch.springs:
            s.add_to(poses, drive, self.loop, self.FPS)
        previous = {}
        for i, p in enumerate(poses + ([poses[0]] if self.loop else [])):
            p.apply(rig, i + 1, previous)
            if type(self).late is not Motion.late:
                bpy.context.view_layer.update()
                self.late(p, (i % n) / span, ch)
                p.apply(rig, i + 1, previous)
        action["loop"], action["frames"], action["speed"] = self.loop, n, self.speed(ch)
        return action, n

    @staticmethod
    def show(p, prop, size=1.0):
        p.s[prop] = [max(.0001, size)] * 3


class Gait:
    """Foot planting: while a foot is down it moves back at exactly walking speed."""

    def __init__(self, stride, lift, down=.5):
        self.stride, self.lift, self.down = stride, lift, down

    def foot(self, u):
        """Returns (y, z, pitch). Forward is -Y."""
        u %= 1
        half = self.stride * self.down / 2
        if u < self.down:
            return -half + 2 * half * u / self.down, 0.0, 0.0
        t = (u - self.down) / (1 - self.down)
        return half - 2 * half * ease(t), self.lift * math.sin(math.pi * t) ** 1.0, 22 * math.sin(TAU * t)
