"""Checks the motions: feet do not slide, legs reach the feet, loops close.

blender -b --factory-startup -P src/spacefarm/check.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bpy                                                  # noqa: E402
from spacefarm.characters import CHARACTERS                 # noqa: E402
from spacefarm.studio import Studio                         # noqa: E402


class MotionCheck:
    def __init__(self, ch):
        self.ch, self.bones = ch, ch.armature.pose.bones

    def snapshot(self, frame):
        bpy.context.scene.frame_set(frame)
        return {b.name: b.matrix.copy() for b in self.bones}

    def run(self, m):
        action, n = m.bake(self.ch)
        shots = [self.snapshot(i + 1) for i in range(n + (1 if m.loop else 0))]
        bad = []
        if m.loop:
            seam = max((shots[0][b].translation - shots[-1][b].translation).length for b in shots[0])
            if seam > .002:
                bad.append(f"loop seam {seam:.4f}")
        gap = max([(self.bones[s].bone.length and (sh[s] @ __import__("mathutils").Vector((0, self.bones[s].bone.length, 0))
                    - sh[t].translation).length) for sh in shots for s, t in self.ch.rig.ik] or [0])
        if gap > .03:
            bad.append(f"leg does not reach foot by {gap:.3f}")
        if m.stride:
            want = m.speed(self.ch) / m.FPS
            for f in [b for b in shots[0] if b.startswith(("foot.", "leg"))]:
                low = min(sh[f].translation.z for sh in shots)
                for a, b in zip(shots, shots[1:]):
                    p, q = a[f].translation, b[f].translation
                    if p.z - low < 1e-4 and q.z - low < 1e-4 and abs((q.y - p.y) - want) > want * .03:
                        bad.append(f"{f} slides"); break
        print("PASS" if not bad else "FAIL", self.ch.name, m.name, n, "frames", f"leg gap {gap:.3f}", "; ".join(bad), flush=True)


for name in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else CHARACTERS):
    Studio(64)
    check = MotionCheck(CHARACTERS[name]())
    for motion in check.ch.motions():
        check.run(motion)
