"""Far away things: planet, moon and clouds."""
import math
from .base import Prop


class Planet(Prop):
    """Radius 1. The game scales it up."""
    name, ao, floor, outline = "planet", 0, False, False

    def shape(self, s):
        s.blob((0, 0, 0), 1.0, "planet", "root", seg=64, rings=36, outline=False)


class PlanetRing(Prop):
    name, ao, floor, outline = "planet_ring", 0, False, False

    def shape(self, s):
        n = 72
        for a, b in ((1.32, 1.52), (1.58, 1.66)):
            rows = [[(r * math.cos(t), r * math.sin(t), z) for t in (2 * math.pi * i / n for i in range(n))]
                    for r, z in ((a, 0), ((a + b) / 2, .012), (b, 0), ((a + b) / 2, -.012), (a, 0))]
            fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)]
            s._add([v for row in rows for v in row], fs, "ringband", {"root": 1.0}, False)


class Moon(Prop):
    name, ao, floor, outline = "moon", 0, False, False

    def shape(self, s):
        s.blob((0, 0, 0), 1.0, "moon", "root", seg=32, rings=18, outline=False)


class Cloud(Prop):
    name, ao, floor, outline = "cloud", 0, False, False

    def shape(self, s):
        for x, y, z, r in ((0, 0, 0, .62), (-.70, .05, -.12, .44), (.72, 0, -.10, .48), (-1.2, 0, -.2, .28), (1.25, .05, -.2, .30), (.25, -.2, .22, .42)):
            s.blob((x, y, z), (r, r * .8, r * .72), "cloud", "root", seg=20, rings=12, outline=False)
