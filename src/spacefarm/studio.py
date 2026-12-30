"""Studio: camera, lights (warm key, lavender fill, rim) and rendering."""
import math
from pathlib import Path
import bpy
from mathutils import Vector


class Studio:
    def __init__(self, size=512, fps=24):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = self.scene = bpy.context.scene
        engines = sc.render.bl_rna.properties["engine"].enum_items.keys()
        sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
        sc.eevee.taa_render_samples = 24
        sc.render.resolution_x = sc.render.resolution_y = size
        sc.render.film_transparent = True
        sc.render.fps = fps
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA"
        sc.view_settings.view_transform = "Standard"
        w = bpy.data.worlds.new("sky")
        w.use_nodes = True
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value = (.80, .74, .98, 1)
        bg.inputs[1].default_value = .62
        sc.world = w
        self.sun("key", (1, .93, .82), 2.3, (48, 0, -38), 12)
        self.sun("rim", (.82, .80, 1), 2.6, (-55, 0, 25), 5)
        cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
        cam.data.type = "ORTHO"
        sc.collection.objects.link(cam)
        sc.camera = self.camera = cam

    def sun(self, name, color, power, rot, soft):
        d = bpy.data.lights.new(name, "SUN")
        d.color, d.energy, d.angle = color, power, math.radians(soft)
        o = bpy.data.objects.new(name, d)
        o.rotation_euler = [math.radians(a) for a in rot]
        self.scene.collection.objects.link(o)

    def frame(self, character, turn=-32, tilt=20):
        """turn: degrees around the character, tilt: how far the camera looks down."""
        x, z, width = character.view
        a, t = math.radians(turn), math.radians(tilt)
        d = Vector((math.sin(a) * math.cos(t), -math.cos(a) * math.cos(t), math.sin(t)))
        self.camera.location = Vector((x, 0, z)) + d * 6
        self.camera.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        self.camera.data.ortho_scale = width

    def still(self, path, frame=1):
        self.scene.frame_set(frame)
        self.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    def clip(self, folder, frames):
        Path(folder).mkdir(parents=True, exist_ok=True)
        self.scene.frame_start, self.scene.frame_end = 1, frames
        self.scene.render.filepath = str(Path(folder) / "f_")
        bpy.ops.render.render(animation=True)
