"""Flat button shapes and particle pictures. Usage: python ui_art.py OUTPUT_FOLDER"""
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter


class UiArt:
    BIG = 4                  # draw large, then shrink for smooth edges
    CREAM, BROWN = (255, 249, 240), (122, 81, 71)

    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)

    def canvas(self, w, h=None):
        im = Image.new("RGBA", (w * self.BIG, (h or w) * self.BIG), (255, 255, 255, 0))
        return im, ImageDraw.Draw(im)

    def save(self, im, name):
        im.resize((im.width // self.BIG, im.height // self.BIG), Image.LANCZOS).save(self.folder / f"{name}.png")

    def panel(self):
        im, d = self.canvas(96)
        b = self.BIG
        d.rounded_rectangle((2 * b, 2 * b, 94 * b, 94 * b), 34 * b, self.BROWN + (255,))
        d.rounded_rectangle((7 * b, 7 * b, 89 * b, 89 * b), 29 * b, self.CREAM + (255,))
        self.save(im, "panel")

    def circle(self, name, fill, edge=None, width=9):
        im, d = self.canvas(256)
        b = self.BIG
        d.ellipse((3 * b, 3 * b, 253 * b, 253 * b), (edge or fill)[:3] + ((edge or fill)[3],))
        if edge:
            d.ellipse(((3 + width) * b, (3 + width) * b, (253 - width) * b, (253 - width) * b), fill)
        self.save(im, name)

    def bubble(self, name, icon):
        """Speech bubble with an icon, shown above plots and animals."""
        im, d = self.canvas(192)
        b = self.BIG
        for grow, col in ((0, self.BROWN), (6, self.CREAM)):
            d.polygon([((74 + grow) * b, 140 * b), ((118 - grow) * b, 140 * b), (96 * b, (184 - grow * 1.7) * b)], col + (255,))
            d.ellipse(((18 + grow) * b, (6 + grow) * b, (174 - grow) * b, (162 - grow) * b), col + (255,))
        pic = Image.open(icon).convert("RGBA").resize((118 * b, 118 * b), Image.LANCZOS)
        im.alpha_composite(pic, (37 * b, 25 * b))
        self.save(im, name)

    def drop(self):
        im, d = self.canvas(64)
        b = self.BIG
        d.ellipse((14 * b, 24 * b, 50 * b, 60 * b), (255, 255, 255, 255))
        d.polygon([(32 * b, 3 * b), (16 * b, 34 * b), (48 * b, 34 * b)], (255, 255, 255, 255))
        self.save(im, "p_drop")

    def star(self):
        im, d = self.canvas(64)
        c, pts = 32 * self.BIG, []
        for i in range(10):
            r = (29 if i % 2 == 0 else 14) * self.BIG
            a = -math.pi / 2 + math.pi * i / 5
            pts.append((c + r * math.cos(a), c + r * math.sin(a)))
        d.polygon(pts, (255, 255, 255, 255))
        self.save(im.filter(ImageFilter.GaussianBlur(3)), "p_star")

    def heart(self):
        im, d = self.canvas(64)
        b, pts = self.BIG, []
        for i in range(120):
            t = 2 * math.pi * i / 120
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append(((32 + x * 1.75) * b, (30 - y * 1.75) * b))
        d.polygon(pts, (255, 255, 255, 255))
        self.save(im, "p_heart")

    def app_icon(self):
        """Makes the back layer, the full icon and a close-up for tiny sizes from app_icon_front.png."""
        n, k = 1024, 2
        N = n * k
        back = Image.new("RGB", (N, N))
        d = ImageDraw.Draw(back)
        for y in range(N):
            t = y / N
            d.line((0, y, N, y), tuple(round(a + (b - a) * t) for a, b in zip((92, 84, 168), (232, 190, 228))))
        glow = Image.new("L", (N, N), 0)
        ImageDraw.Draw(glow).ellipse((N * .16, N * .13, N * .84, N * .81), 120)
        back.paste((206, 190, 246), (0, 0), glow.filter(ImageFilter.GaussianBlur(N * .06)))
        planet = Image.new("RGBA", (N, N), (0, 0, 0, 0))       # planet with a ring, upper left
        p = ImageDraw.Draw(planet)
        cx, cy, r = N * .325, N * .315, N * .125
        ring = (cx - r * 1.75, cy - r * .50, cx + r * 1.75, cy + r * .50)
        p.arc(ring, 180, 360, (250, 214, 170, 255), round(N * .017))
        p.ellipse((cx - r, cy - r, cx + r, cy + r), (134, 196, 232, 255))
        p.chord((cx - r, cy - r, cx + r, cy + r), 20, 200, (112, 172, 220, 255))
        p.ellipse((cx - r * .55, cy - r * .7, cx - r * .1, cy - r * .35), (178, 222, 244, 255))
        p.arc(ring, 0, 180, (250, 214, 170, 255), round(N * .017))
        planet = planet.rotate(22, Image.BICUBIC, center=(cx, cy))
        back.paste(planet, (0, 0), planet)
        for x, y, q in ((.50, .19, .010), (.60, .235, .006), (.76, .36, .006), (.225, .47, .007), (.80, .56, .009), (.22, .62, .006), (.42, .165, .005), (.12, .12, .008), (.88, .15, .009), (.9, .8, .007)):
            pts = []
            for i in range(8):
                a, w = math.pi * i / 4, (q * 1.7 if i % 2 == 0 else q * .6) * N
                pts.append((x * N + w * math.cos(a), y * N + w * math.sin(a)))
            ImageDraw.Draw(back).polygon(pts, (255, 248, 226))
        back = back.resize((n, n), Image.LANCZOS)
        back.save(self.folder / "app_icon_back.png")
        full = back.convert("RGBA")
        full.alpha_composite(Image.open(self.folder / "app_icon_front.png").convert("RGBA"))
        self.cut(full, .165, .165, .67, .23).save(self.folder / "app_icon.png")
        self.cut(full, .254, .232, .494, .26).save(self.folder / "app_icon_small.png")

        self.one_colour()

    def one_colour(self):
        """White shape for phones that colour the icons to match the wallpaper."""
        n = 2048
        m = Image.new("L", (n, n), 0)
        d = ImageDraw.Draw(m)
        dot = lambda x, y, rx, ry, c: d.ellipse((x - rx, y - ry, x + rx, y + ry), c)
        d.rounded_rectangle((700, 1330, 1290, 2200), 230, 255) # body
        dot(990, 960, 520, 520, 0)                             # gap between body and helmet
        dot(505, 1000, 62, 125, 255)
        dot(1475, 1000, 62, 125, 255)
        dot(990, 960, 482, 482, 255)
        d.line((1290, 640, 1385, 520), 255, 36)                # antenna, joined to the helmet
        dot(1385, 520, 46, 46, 255)
        dot(1010, 1030, 345, 292, 0)                           # window
        for x in (870, 1150):
            dot(x, 1040, 44, 66, 255)
        d.arc((935, 1075, 1085, 1185), 25, 155, 255, 24)
        out = Image.new("RGBA", (n, n), (255, 255, 255, 0))
        out.putalpha(m)
        out.resize((1024, 1024), Image.LANCZOS).save(self.folder / "app_icon_mono.png")

    @staticmethod
    def cut(im, x, y, size, corner):
        """Square piece with rounded corners, 512 pixels."""
        n = im.width
        im = im.crop((round(x * n), round(y * n), round((x + size) * n), round((y + size) * n))).resize((512, 512), Image.LANCZOS)
        mask = Image.new("L", (2048, 2048), 0)
        ImageDraw.Draw(mask).rounded_rectangle((16, 16, 2031, 2031), 2048 * corner, 255)
        im.putalpha(mask.resize((512, 512), Image.LANCZOS))
        return im

    def all(self):
        self.panel()
        self.circle("button", self.CREAM + (255,), self.BROWN + (255,), 12)
        self.circle("stick_base", (255, 249, 240, 70), (255, 249, 240, 190), 8)
        self.circle("stick_knob", (255, 249, 240, 235), self.BROWN + (255,), 14)
        self.circle("dot", (255, 255, 255, 255))
        self.drop(), self.star(), self.heart()
        for n in ("water", "harvest", "heart", "plant"):
            self.bubble(f"bubble_{n}", self.folder / f"icon_{n}.png")
        self.app_icon()


if __name__ == "__main__":
    UiArt(sys.argv[1]).all()
