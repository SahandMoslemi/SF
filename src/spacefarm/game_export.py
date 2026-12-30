"""Light game versions of characters and props, for Unity.

blender -b --factory-startup -P src/spacefarm/game_export.py -- props|characters|icons [names] --out FOLDER [--preview FILE]
Every model has one material. Colour is stored in the corners, with soft shading in its alpha.
UV x = 1 draws the outline, UV y = glow.
"""
import argparse
import math
import random
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC))
import bpy                                                  # noqa: E402
from mathutils import Vector, noise                         # noqa: E402
from mathutils.bvhtree import BVHTree                       # noqa: E402
from spacefarm.palette import Palette                       # noqa: E402
from spacefarm.sculptor import Sculptor                     # noqa: E402


class GameMesh:
    """Bakes palette colours, corner shading, outline and glow into the mesh."""
    MIX = {"grass": ("grass_dark", .55), "rock": ("rock_dark", .9), "soil": ("soil_dark", 1.4), "tree": ("tree_dark", 1.5),
           "path": ("path_dark", 2.5), "planet": ("planet_dark", 1.6)}
    RAYS = 20

    def __init__(self, ob, reach=.3, floor=False, outline=True, ignore=()):
        self.ob, self.me = ob, ob.data
        self.reach, self.floor, self.outline = reach, floor, outline
        self.names = [m.name for m in self.me.materials]
        self.ignore = {ob.vertex_groups[n].index for n in ignore if n in ob.vertex_groups}

    def occlusion(self):
        me = self.me
        if not self.reach:
            return [1.0] * len(me.vertices)
        hidden = {v.index for v in me.vertices if any(g.group in self.ignore for g in v.groups)}
        polys = [tuple(p.vertices) for p in me.polygons if not hidden.intersection(p.vertices)]
        tree = BVHTree.FromPolygons([v.co for v in me.vertices], polys)
        rnd = random.Random(1)
        rays = []
        while len(rays) < self.RAYS:
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
            if d.length > .01:
                rays.append(d.normalized())
        out = []
        for v in me.vertices:
            hit = total = 0.0
            for d in rays:
                w = d.dot(v.normal)
                if w < 0:
                    d, w = -d, -w
                total += w
                start = v.co + v.normal * .008
                dist = tree.ray_cast(start, d, self.reach)[3]
                if self.floor and d.z < -.01:
                    g = start.z / -d.z
                    if 0 <= g < self.reach and (dist is None or g < dist):
                        dist = g
                if dist is not None:
                    hit += w * (1 - dist / self.reach)
            out.append(1 - .85 * hit / total if total else 1.0)
        return out

    def bake(self):
        me = self.me
        ao = self.occlusion()
        og = self.ob.vertex_groups["_outline"].index
        outlined = [self.outline and any(g.group == og for g in v.groups) for v in me.vertices]
        srgb = lambda n: [int(Palette.COLORS[n][0][i:i + 2], 16) / 255 for i in (0, 2, 4)]
        base = {n: srgb(n) for n in self.names if n in Palette.COLORS}
        color = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        uv = me.uv_layers.new(name="UVMap")
        me.color_attributes.active_color = color
        for p in me.polygons:
            name = self.names[p.material_index]
            glow = Palette.COLORS[name][2]
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index
                c = base[name]
                if name in self.MIX:
                    other, scale = self.MIX[name]
                    co = me.vertices[vi].co
                    t = noise.noise(co * scale) * .9 + noise.noise(co * scale * 2.7) * .45
                    t = max(0, min(1, .5 + t))
                    o = srgb(other)
                    c = [a + (b - a) * t for a, b in zip(c, o)]
                color.data[li].color_srgb = (*c, ao[vi])
                uv.data[li].uv = (1.0 if outlined[vi] else 0.0, min(1.0, glow))
        while len(me.materials) > 1:
            me.materials.pop(index=len(me.materials) - 1)
        me.materials[0] = self.material()
        me.polygons.foreach_set("material_index", [0] * len(me.polygons))
        for m in [m for m in self.ob.modifiers if m.type == "SOLIDIFY"]:
            self.ob.modifiers.remove(m)
        return self

    @staticmethod
    def material():
        """Only for previews in Blender. Unity uses its own toon shader."""
        if "Toon" in bpy.data.materials:
            return bpy.data.materials["Toon"]
        m = bpy.data.materials.new("Toon")
        m.use_nodes = True
        t = m.node_tree
        b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        a = t.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        mul = t.nodes.new("ShaderNodeVectorMath")
        mul.operation = "SCALE"
        t.links.new(a.outputs["Color"], mul.inputs[0])
        t.links.new(a.outputs["Alpha"], mul.inputs["Scale"])
        t.links.new(mul.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = .8
        return m


class GameExporter:
    def __init__(self, out):
        self.out = Path(out).resolve()             # Blender puts short paths in the wrong place
        self.out.mkdir(parents=True, exist_ok=True)

    def save(self, name, objects, animated):
        for o in bpy.context.scene.objects:
            o.select_set(o in objects)
        bpy.context.view_layer.objects.active = objects[0]
        extra = dict(bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0.0,
                     add_leaf_bones=False) if animated else dict(bake_anim=False, bake_space_transform=True)
        bpy.ops.export_scene.fbx(filepath=str(self.out / f"{name}.fbx"), use_selection=True, object_types={"ARMATURE", "MESH"},
                                 use_mesh_modifiers=False, colors_type="SRGB", **extra)

    @staticmethod
    def count(ob):
        return sum(len(p.vertices) - 2 for p in ob.data.polygons)

    def character(self, name, detail):
        from spacefarm.characters import CHARACTERS
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 24
        Sculptor.DETAIL = detail
        ch = CHARACTERS[name]()
        for m in ch.motions():
            m.bake(ch)
        bpy.context.scene.frame_set(1)
        lids = [e.replace("eye", "lid") for e in ch.eyes]
        GameMesh(ch.mesh, .22, ignore=[*ch.props, *lids]).bake()
        self.save(name, [ch.armature, ch.mesh], True)
        print("GAME", name, self.count(ch.mesh), "triangles", flush=True)

    def props(self, names, preview):
        from spacefarm.props import PROPS
        from spacefarm.studio import Studio
        studio = Studio(1600)
        x = y = row = 0.0
        for n in names or list(PROPS):
            kind = PROPS[n]
            ob = kind().mesh
            GameMesh(ob, kind.ao, kind.floor, kind.outline).bake()
            self.save(n, [ob], False)
            w, h = ob.dimensions.x + .5, ob.dimensions.z + .7
            if x + w > 22:
                x, y, row = 0, y - row, 0
            low = min(v.co.z for v in ob.data.vertices)
            ob.location = (x + w / 2, 0, y - h - low)
            x, row = x + w, max(row, h)
            print("GAME", n, self.count(ob), "triangles", flush=True)
        if preview:
            height = -y + row
            size = max(23, height + 1)
            cam = studio.camera
            tilt = math.radians(14)
            cam.location = (11, -40 * math.cos(tilt), -height / 2 + 40 * math.sin(tilt))
            cam.rotation_euler = (math.pi / 2 - tilt, 0, 0)
            cam.data.ortho_scale = size
            cam.data.clip_end = 200
            studio.still(preview)

    def icons(self):
        from spacefarm.props import ICONS
        from spacefarm.studio import Studio
        for n, kind in ICONS.items():
            studio = Studio(256)
            cam = studio.camera
            cam.location, cam.rotation_euler, cam.data.ortho_scale = (0, -6, 1.0), (math.radians(80.5), 0, 0), 1.62
            kind().mesh.modifiers["Outline"].thickness = .028
            studio.still(self.out / f"{n}.png")
            print("GAME", n, flush=True)
        self.hero()

    def hero(self):
        """The boy for the app icon. Android only shows the middle two thirds, so there is room around him."""
        from spacefarm.characters import CHARACTERS
        from spacefarm.studio import Studio
        studio = Studio(1024)
        ch = CHARACTERS["boy"]()
        next(m for m in ch.motions() if m.name == "idle").bake(ch)
        ch.mesh.modifiers["Outline"].thickness = .012
        ch.view = (.05, 1.03, 2.05)
        studio.frame(ch, -20, 10)
        studio.still(self.out / "app_icon_front.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("props", "characters", "icons"))
    ap.add_argument("names", nargs="*")
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview")
    ap.add_argument("--detail", type=float, default=.6)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    ex = GameExporter(a.out)
    if a.what == "props":
        ex.props(a.names, a.preview)
    elif a.what == "icons":
        ex.icons()
    else:
        from spacefarm.characters import CHARACTERS
        for c in a.names or list(CHARACTERS):
            ex.character(c, a.detail)
