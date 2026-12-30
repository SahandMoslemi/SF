"""Makes every game sound from simple waves. No recordings are used.

requirements/.venv/Scripts/python src/spacefarm/sounds.py OUTPUT_FOLDER
Each sound is several small layers added together (see teach9 in RULES.md).
"""
import sys
import wave
from pathlib import Path
import numpy as np


class Synth:
    RATE = 44100

    def __init__(self, seed=1):
        self.rnd = np.random.default_rng(seed)

    def time(self, seconds):
        return np.arange(int(seconds * self.RATE)) / self.RATE

    def bell(self, freq, seconds, power=1.0, bright=.35):
        """Soft music-box note."""
        t = self.time(seconds)
        out = np.sin(2 * np.pi * freq * t) * np.exp(-t * 4.2 / seconds)
        out += bright * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 7 / seconds)
        out += bright * .35 * np.sin(2 * np.pi * freq * 4.1 * t) * np.exp(-t * 14 / seconds)
        return power * out * np.minimum(1, t / .004)

    def slide(self, a, b, seconds, power=1.0):
        """Tone that slides from a to b, for pops and drips."""
        t = self.time(seconds)
        f = b + (a - b) * np.exp(-t * 6 / seconds)
        return power * np.sin(2 * np.pi * np.cumsum(f) / self.RATE) * np.exp(-t * 5 / seconds) * np.minimum(1, t / .003)

    def noise(self, seconds, low, high, power=1.0):
        """Noise with only the frequencies from low to high."""
        n = int(seconds * self.RATE)
        s = np.fft.rfft(self.rnd.normal(size=n))
        f = np.fft.rfftfreq(n, 1 / self.RATE)
        s *= 1 / (1 + (low / np.maximum(f, 1)) ** 4) / (1 + (f / high) ** 4)
        out = np.fft.irfft(s, n)
        return power * out / np.abs(out).max()

    @staticmethod
    def mix(seconds, *layers, rate=44100, wrap=False):
        """layers: (start second, sound). wrap folds the tail to the start, for loops."""
        n = int(seconds * rate)
        out = np.zeros(n)
        for at, s in layers:
            i = int(at * rate)
            if wrap:
                np.add.at(out, (i + np.arange(len(s))) % n, s)
            else:
                part = s[:max(0, n - i)]
                out[i:i + len(part)] += part
        return out


class SoundBook(Synth):
    """One method for each sound."""

    def plant(self):
        t = self.time(.18)
        return self.mix(.7, (0, self.noise(.18, 200, 1400, .5) * np.exp(-t * 22)), (.05, self.slide(420, 150, .22, .9)), (.22, self.bell(784, .4, .25)))

    def water(self):
        t = self.time(1.6)
        pour = self.noise(1.6, 900, 5200, .30) * np.minimum(1, t / .12) * np.minimum(1, (1.6 - t) / .25)
        drops = [(.1 + i * .085 + self.rnd.uniform(0, .04), self.slide(self.rnd.uniform(900, 1500), self.rnd.uniform(1500, 2300), .09, .22)) for i in range(17)]
        return self.mix(2.1, (0, pour), *drops, (1.5, self.bell(1318, .5, .18)), (1.6, self.bell(1760, .5, .14)))

    def grow(self):
        return self.mix(.8, (0, self.slide(260, 620, .30, .5)), (.10, self.bell(1046, .5, .28)), (.19, self.bell(1318, .6, .22)))

    def harvest(self):
        t = self.time(.12)
        chime = [(.16 + i * .075, self.bell(f, .7, .34)) for i, f in enumerate((784, 988, 1175, 1568))]
        return self.mix(1.2, (0, self.noise(.12, 1200, 6000, .3) * np.exp(-t * 30)), (.05, self.slide(300, 900, .14, .8)), *chime)

    def love(self):
        return self.mix(.9, (0, self.bell(880, .5, .4)), (.12, self.bell(1174, .7, .4)), (.05, self.slide(500, 760, .2, .25)))

    def goal(self):
        notes = [(i * .11, self.bell(f, 1.0, .36)) for i, f in enumerate((523, 659, 784, 1046, 1318))]
        return self.mix(2.0, *notes, (.6, self.bell(1568, 1.2, .3)), (.6, self.bell(784, 1.3, .3)))

    def step(self):
        t = self.time(.09)
        return self.noise(.09, 180, 1100, .5) * np.exp(-t * 48)

    def tap(self):
        return self.mix(.12, (0, self.slide(700, 480, .1, .5)))

    def music(self):
        """32 seconds that loop: slow warm chords with a sleepy music box."""
        beat, layers = 1.0, []
        chords = ((261.6, 329.6, 392.0, 493.9), (220.0, 261.6, 329.6, 392.0), (174.6, 220.0, 261.6, 329.6), (196.0, 246.9, 293.7, 392.0))
        scale = (523.3, 587.3, 659.3, 784.0, 880.0, 1046.5)
        for bar in range(8):
            t = self.time(5.2)
            env = np.minimum(1, t / 1.4) * np.minimum(1, (5.2 - t) / 1.6)
            for f in chords[bar % 4]:
                pad = sum(np.sin(2 * np.pi * f * d * t + p) for d, p in ((1, 0), (1.003, 1), (.5, 2)))
                layers.append((bar * 4 * beat, .030 * pad * env))
        i = 2
        for n in range(64):
            if n % 8 in (0, 3, 4, 6) or self.rnd.random() < .16:
                i = int(np.clip(i + self.rnd.integers(-2, 3), 0, 5))
                layers.append((n * .5 * beat, self.bell(scale[i], 2.4, .085, .22)))
        return self.mix(32, *layers, wrap=True)

    def save(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        for name, level in dict(plant=.6, water=.5, grow=.5, harvest=.65, love=.55, goal=.65, step=.22, tap=.35, music=.4).items():
            s = getattr(self, name)()
            s = s / np.abs(s).max() * level
            if name != "music":
                s[-400:] *= np.linspace(1, 0, 400)
            with wave.open(str(folder / f"{name}.wav"), "wb") as w:
                w.setnchannels(1), w.setsampwidth(2), w.setframerate(self.RATE)
                w.writeframes((s * 32767).astype("<i2").tobytes())
            print(f"{name}: {len(s) / self.RATE:.2f}s peak {np.abs(s).max():.2f} start/end jump {abs(s[0] - s[-1]):.3f}")


if __name__ == "__main__":
    SoundBook().save(sys.argv[1])
