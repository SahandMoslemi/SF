"""Turns rendered frames into sprite sheets, GIFs, portraits and the showcase video.

requirements/.venv/Scripts/python.exe src/spacefarm/assemble.py FRAMES_DIR [--showcase]
"""
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]


class Clip:
    def __init__(self, folder, info):
        self.info = info
        self.images = [Image.open(f).convert("RGBA") for f in sorted(folder.glob("f_*.png"))]
        if len(self.images) != info["frames"]:
            raise RuntimeError(f"{folder}: {len(self.images)} frames, expected {info['frames']}")

    def sheet(self, path, cell=256):
        n = len(self.images)
        cols = math.ceil(math.sqrt(n))
        out = Image.new("RGBA", (cols * cell, math.ceil(n / cols) * cell))
        for i, im in enumerate(self.images):
            out.paste(im.resize((cell, cell), Image.LANCZOS), (i % cols * cell, i // cols * cell))
        out.save(path, optimize=True)
        return {"columns": cols, "rows": math.ceil(n / cols), "cell": cell}

    def webp(self, path, size=384):
        """Animated picture with a transparent background."""
        ims = [i.resize((size, size), Image.LANCZOS) for i in self.images]
        ims[0].save(path, save_all=True, append_images=ims[1:], duration=round(1000 / self.info["fps"]), loop=0, quality=88)


class CharacterMedia:
    def __init__(self, frames, name):
        self.src, self.name = Path(frames) / name, name
        self.info = json.loads((self.src / "info.json").read_text())
        self.out = ROOT / "media" / name
        self.clips = {m["name"]: Clip(self.src / m["name"], m) for m in self.info["motions"]}

    def write(self):
        for d in ("sprites", "animated"):
            (self.out / d).mkdir(parents=True, exist_ok=True)
        for m in self.info["motions"]:
            c = self.clips[m["name"]]
            m["sheet"] = f"sprites/{self.name}_{m['name']}.png"
            m.update(c.sheet(self.out / m["sheet"]))
            c.webp(self.out / "animated" / f"{self.name}_{m['name']}.webp")
        self.clips["idle"].images[0].save(self.out / f"{self.name}_portrait.png")
        (self.out / "motions.json").write_text(json.dumps(self.info, indent=1))
        print("wrote", self.name, len(self.clips), "motions", flush=True)


class Showcase:
    """A short video: everyone on a small floating island."""
    W, H, FPS = 1280, 720, 24
    CAST = (("sheep", 190, 470, 330, ("idle", "eat", "jump")), ("boy", 430, 520, 420, ("walk", "water", "cheer")),
            ("girl", 720, 520, 420, ("wave", "harvest", "cheer")), ("space_chicken", 985, 490, 370, ("walk", "peck", "flutter")),
            ("lamb", 290, 610, 225, ("walk", "jump", "idle")), ("chick", 875, 620, 170, ("peck", "walk", "flutter")),
            ("chick", 1035, 635, 170, ("flutter", "peck", "walk")), ("chick", 1135, 585, 170, ("walk", "idle", "peck")))

    def __init__(self, cast):
        self.cast = cast

    def background(self):
        im = Image.new("RGB", (self.W, self.H))
        d = ImageDraw.Draw(im)
        for y in range(self.H):
            t = y / self.H
            d.line((0, y, self.W, y), fill=tuple(round(a + (b - a) * t) for a, b in zip((112, 104, 178), (236, 205, 232))))
        for i in range(70):
            x, y = (i * i * 97 + i * 373) % self.W, (i * i * 41 + i * 151) % 330
            r = 1 + i % 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 244, 255))
        d.ellipse((800, -90, 1110, 220), fill=(150, 205, 222)); d.ellipse((835, -70, 1110, 205), fill=(172, 220, 230))
        d.polygon([(70, 560), (1210, 560), (1000, 712), (640, 760), (250, 706)], fill=(150, 132, 158))
        d.ellipse((30, 400, 1250, 690), fill=(128, 172, 104)); d.ellipse((30, 385, 1250, 672), fill=(168, 205, 126))
        for x, y in ((150, 610), (560, 640), (1180, 510), (640, 420), (90, 520)):
            for k in (-6, 0, 6):
                d.line((x, y, x + k, y - 12), fill=(120, 165, 98), width=3)
        return im.filter(ImageFilter.GaussianBlur(.8))

    def write(self, path, seconds=12):
        bg = self.background()
        exe = shutil.which("ffmpeg") or str(next(Path.home().glob("AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe")))
        p = subprocess.Popen([exe, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.W}x{self.H}", "-r", str(self.FPS),
                              "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
        cache, part = {}, seconds * self.FPS // 3
        for f in range(part * 3):
            im = bg.copy()
            for k, (name, x, y, size, moves) in enumerate(self.cast):
                clip = CASTING[name].clips[moves[f // part]]
                i = (f % part + k * 5) % len(clip.images)
                key = (name, moves[f // part], i, size)
                if key not in cache:
                    cache[key] = clip.images[i].resize((size, size), Image.LANCZOS)
                sh = Image.new("RGBA", (size, size // 5))
                ImageDraw.Draw(sh).ellipse((size * .22, 4, size * .76, size // 5 - 4), fill=(74, 92, 70, 90))
                sh = sh.filter(ImageFilter.GaussianBlur(4))
                im.paste(sh, (x - size // 2, y - round(size * .17)), sh)
                im.paste(cache[key], (x - size // 2, y - round(size * .87)), cache[key])
            p.stdin.write(im.tobytes())
        p.stdin.close()
        if p.wait():
            raise RuntimeError("ffmpeg failed")
        print("wrote", path)


if __name__ == "__main__":
    frames = Path(sys.argv[1])
    names = [a for a in sys.argv[2:] if not a.startswith("--")] or [d.name for d in sorted(frames.iterdir()) if (d / "info.json").exists()]
    CASTING = {n: CharacterMedia(frames, n) for n in names}
    if "--showcase" in sys.argv:
        Showcase(sorted(Showcase.CAST, key=lambda c: c[2])).write(ROOT / "media" / "showcase.mp4")
    else:
        for c in CASTING.values():
            c.write()
