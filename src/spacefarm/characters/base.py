"""Character: base class. Subclasses define bones() and body()."""
from ..rig import Rig
from ..sculptor import Sculptor
from ..motions.spring import Spring


class Character:
    name = "character"
    view = (0, .8, 2.0)      # camera: look-at x, look-at height, picture width in metres
    props = ()               # bones hidden unless a motion shows them
    eyes = ("eye.L", "eye.R")
    springs = ()             # loose parts that follow through
    pace = 1.0               # small characters move faster

    def __init__(self):
        self.rig = Rig(self.name)
        self.sculptor = Sculptor()
        self.bones(self.rig)
        for name, head, _, parent, _ in list(self.rig.specs):
            if name in self.eyes:                           # every eye gets a closed-eye twin
                self.rig.bone(name.replace("eye", "lid"), head, parent)
        self.body(self.sculptor)
        self.armature = self.rig.build()
        self.mesh = self.sculptor.build(self.name, self.armature, outline=.0045 * self.view[2])

    def bones(self, rig):
        raise NotImplementedError

    def body(self, s):
        raise NotImplementedError

    def motions(self):
        raise NotImplementedError

    # shared face pieces
    def eye(self, s, surface, x, z, size, bone, mat="ink", parent_lift=.004):
        s.decal(surface, x, z, size, mat, bone, lift=parent_lift, thick=.016, outline=False)
        w = size[0] * 1.15
        arc = [s.on_surface(*surface, x + w * t, z + w * (.35 - .75 * t * t), parent_lift + .006)[0] for t in (-1, -.5, 0, .5, 1)]
        s.tube(arc, size[0] * .17, "ink", bone.replace("eye", "lid"), seg=8, outline=False)
        s.decal(surface, x - size[0] * .3, z + size[1] * .42, (size[0] * .34, size[1] * .27), "shine", bone,
                lift=parent_lift + .013, thick=.006, outline=False)
        s.decal(surface, x + size[0] * .32, z - size[1] * .45, (size[0] * .18, size[1] * .13), "shine", bone,
                lift=parent_lift + .012, thick=.005, outline=False)

    def smile(self, s, surface, z, width, bone, mat="ink", r=.007, depth=.35):
        pts = [s.on_surface(*surface, width * t, z + width * depth * t * t, .003)[0] for t in (-1, -.5, 0, .5, 1)]
        s.tube(pts, r, mat, bone, seg=8, outline=False)
