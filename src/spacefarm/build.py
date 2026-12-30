"""Builds characters in Blender.

blender -b --factory-startup -P src/spacefarm/build.py -- boy girl --frames DIR [--still] [--motions walk,run]
"""
import argparse
import json
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC))
import bpy                                                  # noqa: E402
from spacefarm.characters import CHARACTERS                 # noqa: E402
from spacefarm.studio import Studio                         # noqa: E402


class Builder:
    def __init__(self, args):
        self.args = args
        self.media = SRC.parent / "media"

    def run(self, name):
        a = self.args
        studio = Studio(a.size)
        ch = CHARACTERS[name]()
        out, info = Path(a.frames) / name, []
        studio.frame(ch, a.turn)
        wanted = a.motions.split(",") if a.motions else None
        actions = []
        for m in ch.motions():
            if wanted and m.name not in wanted:
                continue
            action, n = m.bake(ch)
            actions.append((action, n))
            info.append({"name": m.name, "frames": n, "fps": m.FPS, "loop": m.loop, "speed_m_per_s": round(m.speed(ch), 3)})
            if a.still:
                for i in range(a.still):
                    studio.still(out / f"{m.name}_{i}.png", 1 + round(i * n / a.still))
            elif not a.no_render:
                studio.clip(out / m.name, n)
        out.mkdir(parents=True, exist_ok=True)
        (out / "info.json").write_text(json.dumps({"character": name, "motions": info}, indent=1))
        if a.export:
            self.export(ch, actions)
        print("BUILT", name, len(ch.mesh.data.vertices), "verts", flush=True)

    def export(self, ch, actions):
        folder = self.media / ch.name
        folder.mkdir(parents=True, exist_ok=True)
        ob = ch.armature
        bpy.context.scene.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / f"{ch.name}.blend"), compress=True)
        outline = ch.mesh.modifiers["Outline"]              # the outline is for renders only
        ch.mesh.modifiers.remove(outline)
        ch.mesh.data.materials.pop(index=len(ch.mesh.data.materials) - 1)
        for o in bpy.context.scene.objects:
            o.select_set(o in (ob, ch.mesh))
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(filepath=str(folder / f"{ch.name}.glb"), export_format="GLB", use_selection=True,
                                  export_animation_mode="ACTIONS", export_force_sampling=True)
        bpy.ops.export_scene.fbx(filepath=str(folder / f"{ch.name}.fbx"), use_selection=True, object_types={"ARMATURE", "MESH"},
                                 add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
                                 bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0.0, use_mesh_modifiers=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("characters", nargs="*", default=list(CHARACTERS))
    ap.add_argument("--frames", required=True)
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--turn", type=float, default=-32)
    ap.add_argument("--still", type=int, default=0)
    ap.add_argument("--motions", default="")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--export", action="store_true")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    for c in args.characters:
        Builder(args).run(c)
