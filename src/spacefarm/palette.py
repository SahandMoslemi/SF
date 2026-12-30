"""Palette: every colour used by the characters, as Blender materials."""
import bpy


class Palette:
    # name: (hex colour, roughness, glow)
    COLORS = {
        "cream": ("F6EAD7", .75, 0), "white": ("FFF9F0", .55, 0), "peach": ("F0BFA0", .7, 0),
        "skin": ("FBD9BE", .7, .18), "skin2": ("F3C6A2", .7, 0), "blush": ("F59E92", .8, 0),
        "brown": ("A96F49", .7, 0), "brown_dark": ("7E5038", .7, 0), "tan": ("D3A172", .65, 0),
        "hair_boy": ("6E432F", .6, 0), "hair_girl": ("C8703F", .6, 0),
        "ink": ("3A2830", .35, 0), "shine": ("FFFFFF", .3, 1.0),
        "mint": ("8FD9C8", .6, 0), "teal": ("5DB8B8", .6, 0), "blue": ("7DBBE0", .5, 0),
        "lavender": ("B9A2E6", .65, 0), "violet": ("8C74CC", .6, 0), "pink": ("F5A3BC", .65, 0),
        "coral": ("F28A72", .6, 0), "gold": ("FFCB57", .4, .25), "glow": ("FFF0A0", .4, 1.2),
        "water": ("9BE3F5", .2, .4), "leaf": ("8CC46B", .7, 0),
        "wool": ("FFF6EA", .9, 0), "wool2": ("E9DDF7", .9, 0), "face": ("EBC4AC", .75, .08),
        "chick": ("FFE59A", .8, 0), "shell": ("F7EFFF", .55, 0),
        "outline": ("7A5147", 1, 0),
        # the island
        "grass": ("A8CC78", .9, 0), "grass_dark": ("86B565", .9, 0), "rock": ("A99CC6", .9, 0), "rock_dark": ("7F77AE", .9, 0),
        "soil": ("8A5D4B", .95, 0), "soil_dark": ("6E483D", .95, 0), "path": ("DCCFB4", .9, 0), "path_dark": ("C4B79F", .9, 0),
        "tree": ("8FBF72", .9, 0), "tree_dark": ("6FA568", .9, 0), "hull": ("F1E4D2", .7, 0), "hull_dark": ("D9C6BC", .7, 0),
        "metal": ("9A8FA8", .5, 0), "metal_dark": ("746A8A", .5, 0), "window": ("FFD98A", .4, .9), "screen": ("7DE8EE", .3, .8),
        "planet": ("A9D3EC", .9, .25), "planet_dark": ("7FB4DD", .9, .25), "ringband": ("D9C3EE", .8, .3), "moon": ("F6C4A4", .8, .3),
        "cloud": ("F4E6F8", 1, .35), "berry_pink": ("F58CA0", .4, .12), "berry_blue": ("86DDE8", .3, .35), "berry_gold": ("FFC36B", .4, .2),
    }

    @staticmethod
    def linear(hexa):
        out = []
        for i in (0, 2, 4):
            c = int(hexa[i:i + 2], 16) / 255
            out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
        return (*out, 1)

    @classmethod
    def material(cls, name):
        if name in bpy.data.materials:
            return bpy.data.materials[name]
        hexa, rough, glow = cls.COLORS[name]
        col = cls.linear(hexa)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.diffuse_color = col
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = rough
        b.inputs["Specular IOR Level"].default_value = .25
        if name == "outline":
            b.inputs["Base Color"].default_value = (0, 0, 0, 1)
            b.inputs["Specular IOR Level"].default_value = 0
            glow = 1
            m.use_backface_culling = True
            m.use_backface_culling_shadow = True
        if glow:
            b.inputs["Emission Color"].default_value = col
            b.inputs["Emission Strength"].default_value = glow
        return m
