"""Prop: base class for things without a skeleton. Subclasses define shape(s). The front faces -Y, metres."""
from ..sculptor import Sculptor


class Prop:
    name = ""
    ao = .45                 # how far the corner shading reaches, 0 turns it off
    floor = True             # shade the parts that touch the ground
    outline = True
    detail = 1.0

    def __init__(self):
        Sculptor.DETAIL = self.detail
        self.sculptor = Sculptor()
        self.shape(self.sculptor)
        self.mesh = self.sculptor.build(self.name, None)

    def shape(self, s):
        raise NotImplementedError

    @classmethod
    def all_kinds(cls):
        for c in cls.__subclasses__():
            if c.name:
                yield c
            yield from c.all_kinds()

    # ---- shared pieces -------------------------------------------------
    @staticmethod
    def box(s, c, r, mat, rot=(0, 0, 0), round_=.32, **kw):
        """Box with soft edges. r is half the size."""
        s.blob(c, r, mat, "root", rot=rot, seg=kw.pop("seg", 20), rings=kw.pop("rings", 12), box=round_, **kw)

    @staticmethod
    def ball(s, c, r, mat, seg=16, rings=10, **kw):
        s.blob(c, r, mat, "root", seg=seg, rings=rings, **kw)

    @staticmethod
    def leaf(s, base, tip, width, mat="leaf", bend=.3):
        """Rounded leaf from base to tip."""
        from mathutils import Vector
        a, b = Vector(base), Vector(tip)
        mid = (a + b) / 2 + Vector((0, 0, (b - a).length * bend))
        s.tube([a, mid, b], [width * .35, width, width * .25], mat, "root", seg=10, steps=4, flat=.35)
