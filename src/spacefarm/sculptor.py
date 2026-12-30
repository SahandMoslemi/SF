"""Sculptor: builds one skinned mesh out of simple rounded parts."""
import math
import bpy
import bmesh
from mathutils import Euler, Matrix, Quaternion, Vector
from .palette import Palette


def spow(v, e):
    return math.copysign(abs(v) ** e, v)


class Sculptor:
    DETAIL = 1.0             # below 1 makes lighter meshes for the game

    @classmethod
    def lod(cls, n, least):
        return n if cls.DETAIL == 1 else max(min(n, least), round(n * cls.DETAIL))

    def __init__(self):
        self.verts, self.faces, self.face_mats = [], [], []
        self.weights, self.outlined, self.mats = [], [], []

    # ---- helpers -------------------------------------------------------
    @staticmethod
    def rotation(rot):
        if isinstance(rot, Quaternion):
            return rot.to_matrix()
        return Euler([math.radians(a) for a in rot]).to_matrix()

    @staticmethod
    def on_surface(center, radii, x, z, lift=0.0):
        """Point on the front (-Y) of an ellipsoid, and the rotation facing out."""
        dx, dz = x / radii[0], z / radii[2]
        y = -radii[1] * math.sqrt(max(0.0, 1 - dx * dx - dz * dz))
        n = Vector((x / radii[0] ** 2, y / radii[1] ** 2, z / radii[2] ** 2)).normalized()
        return Vector(center) + Vector((x, y, z)) + n * lift, Vector((0, -1, 0)).rotation_difference(n)

    def _add(self, verts, faces, mat, weights, outline):
        if mat not in self.mats:
            self.mats.append(mat)
        base = len(self.verts)
        self.verts += [tuple(v) for v in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.face_mats += [self.mats.index(mat)] * len(faces)
        self.weights += [weights] * len(verts) if isinstance(weights, dict) else weights
        self.outlined += [outline] * len(verts)

    # ---- shapes --------------------------------------------------------
    def blob(self, c, r, mat, bone, rot=(0, 0, 0), seg=28, rings=16, box=1.0, taper=0.0, cut=None, outline=True):
        """Ellipsoid. box<1 is squarer, taper narrows the top, cut(x,y,z) removes faces."""
        seg, rings = self.lod(seg, 10), self.lod(rings, 6)
        M, c = self.rotation(rot), Vector(c)
        if isinstance(r, (int, float)):
            r = (r, r, r)
        vs = []
        for i in range(rings + 1):
            a = -math.pi / 2 + math.pi * i / rings
            for j in range(seg):
                b = 2 * math.pi * j / seg
                z = spow(math.sin(a), box)
                k = spow(math.cos(a), box) * (1 - taper * z)
                vs.append(c + M @ Vector((r[0] * k * spow(math.cos(b), box), r[1] * k * spow(math.sin(b), box), r[2] * z)))
        fs = []
        for i in range(rings):
            for j in range(seg):
                f = (i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j)
                if cut:
                    m = sum((vs[k] for k in f), Vector()) / 4
                    if cut(*m):
                        continue
                fs.append(f)
        self._add(vs, fs, mat, {bone: 1.0}, outline)

    def dome(self, c, r, mat, bone, edge, thick=.008, seg=96, rings=22):
        """Shell cap with a shaped lower edge. edge(angle) gives the edge height, -1 to 1."""
        seg, rings = self.lod(seg, 48), self.lod(rings, 8)
        c, vs = Vector(c), []
        for shrink, order in ((0, range(rings + 1)), (thick, range(rings, -1, -1))):
            for i in order:
                for j in range(seg):
                    b = 2 * math.pi * j / seg
                    low = math.asin(max(-1, min(1, edge(b))))
                    a = math.pi / 2 - .001 + (low - math.pi / 2) * i / rings
                    vs.append(c + Vector(((r[0] - shrink) * math.cos(a) * math.cos(b), (r[1] - shrink) * math.cos(a) * math.sin(b),
                                          (r[2] - shrink) * math.sin(a))))
        fs = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j)
              for i in range(2 * rings + 1) for j in range(seg)]
        self._add(vs, fs, mat, {bone: 1.0}, True)

    def decal(self, surface, x, z, r, mat, bone, lift=0.0, thick=.014, spin=0, **kw):
        """Thin blob lying on the front of an ellipsoid surface=(center, radii)."""
        p, q = self.on_surface(*surface, x, z, lift)
        q = q @ Euler((0, math.radians(spin), 0)).to_quaternion()
        self.blob(p, (r[0], thick, r[1]), mat, bone, rot=q, seg=20, rings=12, **kw)
        return p

    def tube(self, pts, radii, mat, bone, seg=18, steps=6, flat=1.0, closed=False, outline=True):
        """Rounded tube through pts. bone is a name, or a list of names along its length."""
        seg, steps = self.lod(seg, 6), self.lod(steps, 2)
        P = [Vector(p) for p in pts]
        n = len(P)
        if isinstance(radii, (int, float)):
            radii = [radii] * n
        get = (lambda i: P[i % n]) if closed else (lambda i: P[max(0, min(n - 1, i))])
        rad = (lambda i: radii[i % n]) if closed else (lambda i: radii[max(0, min(n - 1, i))])
        path, spans = [], n if closed else n - 1
        for i in range(spans):
            for s in range(steps):
                t = s / steps
                a, b, c, d = get(i - 1), get(i), get(i + 1), get(i + 2)
                p = .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                path.append((p, rad(i) + (rad(i + 1) - rad(i)) * t, (i + t) / spans))
        if not closed:
            path.append((P[-1], radii[-1], 1.0))
            t0, t1 = (path[0][0] - path[1][0]).normalized(), (path[-1][0] - path[-2][0]).normalized()
            caps = [math.radians(a) for a in (85, 60, 35, 15)]
            r0, r1 = radii[0], radii[-1]
            path = ([(P[0] + t0 * r0 * math.sin(a), r0 * math.cos(a), 0.0) for a in caps] + path
                    + [(P[-1] + t1 * r1 * math.sin(a), r1 * math.cos(a), 1.0) for a in reversed(caps)])
        m, vs, ws, normal = len(path), [], [], None
        for i, (p, r, u) in enumerate(path):
            a = path[(i - 1) % m][0] if closed or i else p
            b = path[(i + 1) % m][0] if closed or i < m - 1 else p
            t = (b - a).normalized()
            if normal is None:
                normal = t.cross(Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))).normalized()
            normal = (normal - t * normal.dot(t)).normalized()
            other = t.cross(normal)
            for j in range(seg):
                g = 2 * math.pi * j / seg
                vs.append(p + normal * math.cos(g) * r + other * math.sin(g) * r * flat)
                ws.append(self.blend(bone, u))
        fs = [(i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % m) * seg + (j + 1) % seg, ((i + 1) % m) * seg + j)
              for i in range(m if closed else m - 1) for j in range(seg)]
        if not closed:
            fs += [tuple(range(seg)), tuple((m - 1) * seg + j for j in range(seg))]
        self._add(vs, fs, mat, ws, outline)

    @staticmethod
    def blend(bone, u):
        if isinstance(bone, str):
            return {bone: 1.0}
        k = u * len(bone) - .5
        i = max(0, min(len(bone) - 1, math.floor(k)))
        j = min(len(bone) - 1, i + 1)
        t = max(0.0, min(1.0, k - i))
        t = t * t * (3 - 2 * t)
        return {bone[i]: 1.0} if i == j or t == 0 else {bone[i]: 1 - t, bone[j]: t}

    def ring(self, c, R, r, mat, bone, rot=(0, 0, 0), squash=(1, 1), flat=1.0, outline=True):
        M, c = self.rotation(rot), Vector(c)
        pts = [c + M @ Vector((R * squash[0] * math.cos(a), R * squash[1] * math.sin(a), 0))
               for a in (2 * math.pi * i / 16 for i in range(16))]
        self.tube(pts, r, mat, bone, seg=12, steps=4, closed=True, flat=flat, outline=outline)

    def star(self, c, r, mat, bone, rot=(0, 0, 0), depth=.35, points=5, inner=.55, outline=True):
        """Puffy star facing -Y."""
        M, c, k = self.rotation(rot), Vector(c), points * 2
        vs = [c + M @ Vector((0, -depth * r, 0)), c + M @ Vector((0, depth * r, 0))]
        for i in range(k):
            a, q = math.pi / 2 + math.pi * i / points, r if i % 2 == 0 else r * inner
            vs.append(c + M @ Vector((q * math.cos(a), 0, q * math.sin(a))))
        fs = [(s, 2 + i, 2 + (i + 1) % k) for s in (0, 1) for i in range(k)]
        self._add(vs, fs, mat, {bone: 1.0}, outline)

    # ---- output --------------------------------------------------------
    def build(self, name, armature, outline=.009):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        for m in self.mats + ["outline"]:
            me.materials.append(Palette.material(m))
        me.polygons.foreach_set("material_index", self.face_mats)
        me.polygons.foreach_set("use_smooth", [True] * len(self.faces))
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        groups = {}
        for i, w in enumerate(self.weights):
            for b, v in w.items():
                groups.setdefault((b, round(v, 4)), []).append(i)
        for (b, v), idx in groups.items():
            (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add(idx, v, "REPLACE")
        ob.vertex_groups.new(name="_outline").add([i for i, o in enumerate(self.outlined) if o], 1, "REPLACE")
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        if armature:                                        # props have no skeleton
            ob.parent = armature
            ob.modifiers.new("Armature", "ARMATURE").object = armature
        s = ob.modifiers.new("Outline", "SOLIDIFY")
        s.thickness, s.offset, s.use_flip_normals, s.use_rim = outline, 1, True, False
        s.material_offset = len(self.mats)
        s.vertex_group = "_outline"
        return ob
