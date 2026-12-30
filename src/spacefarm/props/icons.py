"""Pictures for the buttons, rendered in Blender. They are not used as 3D models in the game."""
import math
from mathutils import Vector
from .base import Prop
from .crops import StarBerry


class Icon(Prop):
    """Roughly 1 metre, centred on the origin."""


class IconWater(Icon):
    name = "icon_water"

    def shape(self, s):
        s.blob((-.04, 0, -.10), (.36, .34, .40), "blue", "root", seg=36, rings=24, box=.6, taper=.08)
        s.ring((-.04, 0, .29), .25, .045, "teal", "root")
        s.tube([(.25, 0, -.12), (.46, 0, .06), (.60, 0, .30)], [.10, .075, .06], "blue", "root", seg=14, steps=4)
        s.blob((.63, 0, .35), (.14, .14, .06), "teal", "root", rot=(0, 35, 0), seg=18, rings=8)
        s.tube([(-.26, 0, .20), (-.58, 0, .22), (-.60, 0, -.10), (-.30, 0, -.20)], .05, "teal", "root", seg=12, steps=5)
        s.star((-.04, -.36, -.08), .13, "gold", "root", outline=False)


class IconPlant(Icon):
    name = "icon_plant"

    def shape(self, s):
        self.ball(s, (0, 0, -.30), (.46, .34, .17), "soil", seg=24, rings=12)
        s.tube([(0, 0, -.2), (.02, 0, .02), (0, 0, .22)], .05, "leaf", "root", seg=12, steps=3)
        for k in (-1, 1):
            s.blob((.24 * k, -.02, .30), (.26, .07, .14), "leaf", "root", rot=(0, -24 * k, 0), seg=20, rings=12)


class IconHarvest(Icon):
    name = "icon_harvest"

    def shape(self, s):
        StarBerry.berry(s, Vector((0, 0, -.12)), 2.45, 0)


class IconHeart(Icon):
    name = "icon_heart"

    def shape(self, s):
        for k in (-1, 1):
            s.blob((.155 * k, 0, 0), (.25, .15, .40), "coral", "root", rot=(0, 38 * k, 0), seg=24, rings=16)
        self.ball(s, (-.24, -.14, .16), (.07, .03, .09), "shine", outline=False)
