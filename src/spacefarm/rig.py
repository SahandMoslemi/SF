"""Rig: a skeleton. Pose: one frame of it, written in simple world axes."""
import math
import bpy
from mathutils import Euler, Quaternion, Vector


class Rig:
    def __init__(self, name):
        self.name, self.specs, self.ik, self.object = name, [], [], None

    def bone(self, name, head, parent=None, tail=None, own_scale=False):
        head = Vector(head)
        self.specs.append((name, head, Vector(tail) if tail else head + Vector((0, 0, .1)), parent, own_scale))
        return self

    def leg_ik(self, shin, target):
        self.ik.append((shin, target))

    def build(self):
        arm = bpy.data.armatures.new(self.name + "_rig")
        ob = self.object = bpy.data.objects.new(self.name + "_rig", arm)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        for name, head, tail, parent, own in self.specs:
            b = arm.edit_bones.new(name)
            b.head, b.tail = head, tail
            if parent:
                b.parent = arm.edit_bones[parent]
            if own:
                b.inherit_scale = "NONE"
        bpy.ops.object.mode_set(mode="OBJECT")
        for shin, target in self.ik:
            c = ob.pose.bones[shin].constraints.new("IK")
            c.target, c.subtarget, c.chain_count = ob, target, 2
        for b in ob.pose.bones:
            b.rotation_mode = "QUATERNION"
        self.rest = {b.name: b.matrix_local.to_3x3() for b in arm.bones}
        self.heads = {b.name: b.head_local.copy() for b in arm.bones}
        return ob


class Pose:
    """rot: degrees around world X (+ leans forward), Y (+ tips to its left), Z. move: metres."""

    def __init__(self):
        self.r, self.m, self.s = {}, {}, {}

    def rot(self, bone, x=0, y=0, z=0):
        a = self.r.setdefault(bone, [0, 0, 0])
        a[0] += x; a[1] += y; a[2] += z

    def move(self, bone, x=0, y=0, z=0):
        a = self.m.setdefault(bone, [0, 0, 0])
        a[0] += x; a[1] += y; a[2] += z

    def scale(self, bone, x=1, y=None, z=None):
        a = self.s.setdefault(bone, [1, 1, 1])
        a[0] *= x; a[1] *= x if y is None else y; a[2] *= x if z is None else z

    def close_eye(self, eye, amount):
        """0 open, 1 closed. The eye shrinks, then the eyelid arc takes over."""
        shut = amount > .7
        self.s[eye] = [.0001] * 3 if shut else [1 + .06 * amount, 1, 1 - amount]
        self.s[eye.replace("eye", "lid")] = [1.0 if shut else .0001] * 3

    def squash(self, bone, amount):
        """+ squashes down, - stretches up, volume kept."""
        self.scale(bone, 1 + amount * .5, 1 + amount * .5, 1 - amount)

    def apply(self, rig, frame, previous):
        for b in rig.object.pose.bones:
            R = rig.rest[b.name]
            q = Euler([math.radians(a) for a in self.r.get(b.name, (0, 0, 0))]).to_matrix()
            q = (R.inverted() @ q @ R).to_quaternion()
            if b.name in previous and previous[b.name].dot(q) < 0:
                q = -q
            previous[b.name] = q
            b.rotation_quaternion = q
            b.location = R.inverted() @ Vector(self.m.get(b.name, (0, 0, 0)))
            sx, sy, sz = self.s.get(b.name, (1, 1, 1))
            if sx == sy == sz:
                b.scale = [max(.0001, sx)] * 3
            else:                                           # only used on bones that point straight up
                b.scale = [max(.0001, abs(v)) for v in R.inverted() @ Vector((sx, sy, sz))]
            for path in ("rotation_quaternion", "location", "scale"):
                b.keyframe_insert(path, frame=frame)
