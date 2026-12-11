# Shared Blender (bpy) helpers for mantis-village facility models.
# Everything is authored in THREE.JS coordinates (x right/forward, y up, z toward camera) and converted to
# Blender space only when a mesh is emitted, so numbers can be copied 1:1 from index.html (buildFac / slot()).
# Usage pattern (see fac_gen.py):
#   n = Node('wall_stem', pivot=(0,0,0)); lathe(n, 'Cream', [(0,0),(.9,0),(.8,2),(0,2)]); ...; finish(out_dir, 'fac_cafe')
import bpy, bmesh, math, os, json, subprocess, sys
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

C3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))  # three -> blender (rotation, det +1)
C4 = C3.to_4x4()
CI = C3.inverted()
def bv(v): return C3 @ Vector(v)
def tv(v): return CI @ Vector(v)          # blender -> three
V = lambda x, y, z=0.0: Vector((x, y, z))
I4 = Matrix.Identity(4)

# ---------------------------------------------------------------- palette (hex = exactly what toon(0x..) uses in game)
PAL = {
    'Cream': 0xf6ead2, 'CreamLight': 0xfff6e8, 'Wood': 0xc08a56, 'WoodDark': 0x8a5a36, 'WoodLight': 0xe2b47e,
    'CapRed': 0xe8473c, 'Dot': 0xfffaf0, 'Gill': 0xf3d9b8, 'Stone': 0xcdc8bf, 'StoneDark': 0x9e978e,
    'Leaf': 0x6cc04a, 'LeafDark': 0x3f9a52, 'Glow': 0xffe28a, 'Inside': 0x5a3a24, 'Metal': 0xc9ced6,
    'Awning1': 0xff6f9f, 'Awning2': 0xffffff, 'Water': 0x8fe0e8, 'Foam': 0xe9fbff, 'Pink': 0xff9ad5,
    'PinkLight': 0xffc6e4, 'Mint': 0xa8e6cf, 'Yellow': 0xffd23f, 'Sky': 0x6fd3ff, 'Coral': 0xff8a6f,
    'Board': 0x2f5a3a, 'Chalk': 0xffffff, 'Cone': 0xe0a050, 'ConeDark': 0xb87a34, 'Scoop1': 0xffb3d1,
    'Scoop2': 0xa8e6cf, 'Scoop3': 0xfff1c4, 'Cherry': 0xe8333c, 'BookR': 0xff6f6f, 'BookB': 0x4fa3ff,
    'BookY': 0xffc93c, 'BookG': 0x7ad16b, 'BookP': 0xb37dff, 'Scale': 0x94613c, 'ScaleTip': 0xd6a271,
    'Roof': 0xff9ad5, 'RoofDark': 0xe57bb8, 'Wall': 0xfff1e0, 'Blue': 0x4fa3ff, 'Red': 0xff6f6f,
    'Towel': 0xffffff, 'Lilac': 0xc9a6ff, 'Petal': 0xffffff, 'Moss': 0x8fcf6a,
    'Glass': 0xdff4ff, 'Screen': 0xb9c6cf, 'Daylight': 0xd4f0ff, 'Paper': 0xfff3dc, 'Curtain': 0xffc2d4,
    'Rug1': 0xa8e6cf, 'Rug2': 0xfff1c4, 'Rug3': 0xffb3d1, 'Walnut': 0xc8945c, 'WalnutDark': 0x9a6a40,
    'WalnutIn': 0xf2dcb0, 'Pot': 0xff9a7a,
}
MATS = {}
def mat(n):
    if n not in MATS:
        m = bpy.data.materials.new(n); h = PAL[n]
        b = m.node_tree.nodes.get('Principled BSDF')
        lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4   # game: legacyMode=false + getHex(SRGB)
        b.inputs['Base Color'].default_value = (lin((h >> 16 & 255) / 255), lin((h >> 8 & 255) / 255), lin((h & 255) / 255), 1)
        b.inputs['Roughness'].default_value = 1.0
        MATS[n] = m
    return MATS[n]

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    MATS.clear(); NODES.clear()

def activate(o):
    for x in bpy.data.objects:
        if x is not o: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)

# ---------------------------------------------------------------- transforms (three space)
def T(c=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), order='XYZ'):
    return Matrix.Translation(Vector(c)) @ Euler(rot, order).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1))

def frame(c, ax, ay, az):
    """matrix whose local x/y/z map to the given (three-space) vectors; keeps right-handedness"""
    a, b, d = Vector(ax), Vector(ay), Vector(az)
    if a.cross(b).dot(d) < 0: d = -d
    return Matrix(((a.x, b.x, d.x, c[0]), (a.y, b.y, d.y, c[1]), (a.z, b.z, d.z, c[2]), (0, 0, 0, 1)))

def basis(dirv, up=(0, 1, 0)):
    d = Vector(dirv).normalized(); up = Vector(up)
    u = up - d * up.dot(d)
    if u.length < 1e-4: u = V(1, 0, 0) - d * d.x
    u.normalize(); w = d.cross(u)
    return d, u, w

# ---------------------------------------------------------------- nodes
NODES = []
class Node:
    """A top-level glTF node. pivot = node origin in three space (hinge for doors, ground centre for most)."""
    def __init__(s, name, pivot=(0, 0, 0)):
        s.name = name; s.pivot = Vector(pivot); s.parts = []; NODES.append(s)
    def done(s):
        objs = [o for o in s.parts if o]
        if not objs: return None
        for o in objs:
            if o.modifiers:
                activate(o)
                for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
        activate(objs[0])
        for o in objs[1:]: o.select_set(True)
        if len(objs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        o.name = s.name; o.data.name = s.name
        o.data.transform(Matrix.Translation(-bv(s.pivot))); o.location = bv(s.pivot)
        s.obj = o
        return o

def orient(bm):
    """make every closed island face outward (positive signed volume). Deterministic, unlike recalc_face_normals,
    which flips small meshes that sit far from the origin."""
    seen = set()
    for f0 in bm.faces:
        if f0 in seen: continue
        stack = [f0]; isl = []; seen.add(f0)
        while stack:
            f = stack.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); stack.append(g)
        if not all(len(e.link_faces) == 2 for f in isl for e in f.edges): continue
        c = sum((v.co for f in isl for v in f.verts), Vector()) / sum(len(f.verts) for f in isl)
        vol = 0.0
        for f in isl:
            vs = [v.co - c for v in f.verts]
            for k in range(1, len(vs) - 1): vol += vs[0].dot(vs[k].cross(vs[k + 1]))
        if vol < 0: bmesh.ops.reverse_faces(bm, faces=isl)

def emit(node, bm, material, M=I4, bevel=0.0, seg=2, smooth=True, recalc=True, angle=35, mats=None, name='p'):
    """bm authored in three space -> object in node. mats: list of material names for material_index."""
    bm.transform(C4 @ M)
    if recalc: orient(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for mn in (mats or [material]): me.materials.append(mat(mn))
    for p in me.polygons: p.use_smooth = smooth
    if bevel > 0:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = seg
        b.limit_method = 'ANGLE'; b.angle_limit = math.radians(angle); b.harden_normals = True
        b.miter_outer = 'MITER_ARC'
    node.parts.append(o)
    return o

# ---------------------------------------------------------------- primitives (all positions in three space)
def box(node, material, c, size, rot=(0, 0, 0), bev=.03, seg=1, M=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    m = (M or I4) @ T(c, rot, size)
    bev = min(bev, min(size) * .45)
    return emit(node, bm, material, m, bevel=bev, seg=seg)

def cyl(node, material, a, b, r, r2=None, seg=12, bev=.02, bseg=1):
    """cylinder (or truncated cone) from point a to point b"""
    a, b = Vector(a), Vector(b); d, u, w = basis(b - a, (1, 0, 0) if abs((b - a).normalized().y) > .9 else (0, 1, 0))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length)
    m = frame((a + b) / 2, u, w, d)  # local z -> axis
    return emit(node, bm, material, m, bevel=min(bev, r * .4), seg=bseg, angle=40)

def ell(node, material, c, r, rot=(0, 0, 0), seg=16, rings=None, M=None):
    """ellipsoid, r = (rx, ry, rz)"""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings or max(4, seg // 2), radius=1.0)
    # uvsphere poles are on blender z; we build in three space so rotate poles to three y
    m = (M or I4) @ T(c, rot, r) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
    return emit(node, bm, material, m)

def torus(node, material, c, R, r, rot=(0, 0, 0), seg=16, sides=6, arc=2 * math.pi, M=None):
    """torus lying in the three xz plane (axis = y) before rot"""
    bm = bmesh.new(); closed = arc >= 2 * math.pi - 1e-6
    n = seg if closed else seg + 1; rings = []
    for i in range(n):
        a = arc * i / seg; ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(((R + r * math.cos(b)) * ca, r * math.sin(b), (R + r * math.cos(b)) * sa))
                      for b in [2 * math.pi * k / sides for k in range(sides)]])
    for i in range(seg if closed else seg):
        A, B = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            bm.faces.new((A[k], A[(k + 1) % sides], B[(k + 1) % sides], B[k]))
    if not closed:
        bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    return emit(node, bm, material, (M or I4) @ T(c, rot))

def lathe(node, material, prof, seg=24, c=(0, 0, 0), rot=(0, 0, 0), sharp=(), bands=None, rfun=None, phase=0.0,
          mats=None, M=None, smooth=True, cap=True, fmat=None):
    """Revolve profile [(r,y),...] around three-y. Traverse bottom->outward->top->inward (CCW in r/y) so normals face out.
    r==0 at an end makes a pole. bands[i] = material index for faces between profile i and i+1 (mats = names).
    rfun(i, a, r, y) -> (r, y) lets you scallop/wobble rings. sharp = profile indices whose ring edges are hard.
    fmat(i, a, default) -> material index per face (a = face mid angle)."""
    bm = bmesh.new(); rings = []
    for i, (r, y) in enumerate(prof):
        if r <= 1e-6: rings.append(bm.verts.new((0, y, 0))); continue
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg + phase
            rr, yy = rfun(i, a, r, y) if rfun else (r, y)
            ring.append(bm.verts.new((rr * math.cos(a), yy, rr * math.sin(a))))
        rings.append(ring)
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]; mi = bands[i] if bands else 0
        if isinstance(A, list) and isinstance(B, list):
            for j in range(seg):
                f = bm.faces.new((A[j], B[j], B[(j + 1) % seg], A[(j + 1) % seg]))
                f.material_index = fmat(i, 2 * math.pi * (j + .5) / seg + phase, mi) if fmat else mi
        elif isinstance(B, list):   # A is pole (bottom)
            for j in range(seg):
                f = bm.faces.new((A, B[j], B[(j + 1) % seg])); f.material_index = mi
        else:                        # B is pole (top)
            for j in range(seg):
                f = bm.faces.new((A[j], B, A[(j + 1) % seg])); f.material_index = mi
    if cap:
        if isinstance(rings[0], list):
            f = bm.faces.new(list(reversed(rings[0]))); f.material_index = bands[0] if bands else 0
        if isinstance(rings[-1], list):
            f = bm.faces.new(rings[-1]); f.material_index = bands[-1] if bands else 0
    bm.edges.ensure_lookup_table()
    for i in sharp:
        R = rings[i]
        if isinstance(R, list):
            S = set(R)
            for e in bm.edges:
                if e.verts[0] in S and e.verts[1] in S: e.smooth = False
    return emit(node, bm, material, (M or I4) @ T(c, rot), mats=mats, recalc=True, smooth=smooth)

def prism(node, material, pts, depth, c=(0, 0, 0), rot=(0, 0, 0), bev=.015, seg=1, M=None):
    """Extrude a 2D outline (list of (u,v), CCW) along local z by depth (centred). u->x, v->y."""
    bm = bmesh.new()
    vs = [bm.verts.new((u, v, -depth / 2)) for u, v in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ext['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.z += depth
    return emit(node, bm, material, (M or I4) @ T(c, rot), bevel=bev, seg=seg, angle=30)

def tube(node, material, pts, r0, r1=None, sides=8, res=6, M=None):
    r1 = r0 if r1 is None else r1
    P = [Vector(p) for p in pts]
    def cr(i, t):
        p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[min(i + 1, len(P) - 1)]; p3 = P[min(i + 2, len(P) - 1)]
        return .5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    S = [cr(i, k / res) for i in range(len(P) - 1) for k in range(res)] + [P[-1]]
    bm = bmesh.new(); rings = []; prev = None
    for j, p in enumerate(S):
        t = (S[min(j + 1, len(S) - 1)] - S[max(j - 1, 0)]).normalized()
        if prev is None: prev = (V(0, 1, 0) if abs(t.y) < .9 else V(1, 0, 0)).cross(t).normalized()
        n = (prev - t * prev.dot(t)).normalized(); prev = n; b = t.cross(n)
        r = r0 + (r1 - r0) * j / (len(S) - 1)
        rings.append([bm.verts.new(p + (n * math.cos(a) + b * math.sin(a)) * r) for a in [2 * math.pi * q / sides for q in range(sides)]])
    for j in range(len(rings) - 1):
        for q in range(sides):
            bm.faces.new((rings[j][q], rings[j][(q + 1) % sides], rings[j + 1][(q + 1) % sides], rings[j + 1][q]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    return emit(node, bm, material, M or I4)

def sweep_rect(node, material, pts, w, d, M=None, bev=.012, seg=1, closed=False):
    """Sweep a w (in-plane) x d (along local z) rectangle along a polyline lying in the local xy plane."""
    P = [Vector((p[0], p[1], 0)) for p in pts]; n = len(P)
    bm = bmesh.new(); rings = []
    for i in range(n):
        if closed: t = (P[(i + 1) % n] - P[(i - 1) % n]).normalized()
        else: t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        nn = Vector((-t.y, t.x, 0))
        rings.append([bm.verts.new(P[i] + nn * (sx * w / 2) + Vector((0, 0, sz * d / 2))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for i in range(n if closed else n - 1):
        A, B = rings[i], rings[(i + 1) % n]
        for k in range(4): bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    if not closed: bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    return emit(node, bm, material, M or I4, bevel=bev, seg=seg, angle=30)

def arch_path(w, h, n=10, y0=0.0):
    """centre-line of an arch opening (from bottom right, over the top, to bottom left)"""
    r = w / 2; c = h - r
    return [(r, y0)] + [(r * math.cos(math.pi * k / n), y0 + c + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-r, y0)]

def prof_y(prof, r):
    """y of a lathe profile (outer, descending-r part) at radius r — for sitting things on domes"""
    best = None
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if (r0 - r) * (r1 - r) <= 0 and r0 != r1:
            y = y0 + (y1 - y0) * (r - r0) / (r1 - r0)
            best = y if best is None else max(best, y)
    return best

def arch_pts(w, h, n=10):
    """door/window outline: rectangle w x (h-w/2) topped by a half circle; bottom centre at (0,0), CCW"""
    r = w / 2; pts = [(-r, 0), (r, 0)]
    for k in range(n + 1):
        a = math.pi * k / n; pts.append((r * math.cos(a), h - r + r * math.sin(a)))
    pts = pts[:2] + pts[2:]
    return pts

def circle_pts(r, n=16, cx=0, cy=0):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]

def star_pts(ro, ri, n=5):
    return [((ro if k % 2 == 0 else ri) * math.cos(math.pi / 2 + math.pi * k / n),
             (ro if k % 2 == 0 else ri) * math.sin(math.pi / 2 + math.pi * k / n)) for k in range(2 * n)]

# ---------------------------------------------------------------- checks + export
def mesh_world_tris(o):
    me = o.data; me.calc_loop_triangles(); mw = o.matrix_world
    return [[tv(mw @ me.vertices[i].co) for i in t.vertices] for t in me.loop_triangles]

def tri_count():
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')

def check(door=None, ref_h=1.35, ground=0.0):
    """door = dict(hinge=(x,y,z), width, normal=(nx,0,nz) pointing out of the building, height)
    Returns report dict: inverted components, floating components, door clearance."""
    rep = {'nodes': {}, 'inverted': [], 'floating': [], 'door': None}
    comps = []  # (node, bbox min, bbox max)
    for nd in NODES:
        o = getattr(nd, 'obj', None)
        if not o: continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        rep['nodes'][nd.name] = sum(len(f.verts) - 2 for f in bm.faces)
        seen = set()
        for f0 in bm.faces:
            if f0.index in seen: continue
            stack = [f0]; isl = []; seen.add(f0.index)
            while stack:
                f = stack.pop(); isl.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g.index not in seen: seen.add(g.index); stack.append(g)
            closed = all(len(e.link_faces) == 2 for f in isl for e in f.edges)
            vol = 0.0
            for f in isl:
                vs = [v.co for v in f.verts]
                for k in range(1, len(vs) - 1): vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6
            pts = [tv(v.co) for f in isl for v in f.verts]
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            if closed and vol < -1e-7: rep['inverted'].append((nd.name, round(vol, 5), [round(x, 2) for x in mn]))
            comps.append((nd.name, mn, mx))
        bm.free()
    # floating: union-find by bbox contact (tol 2cm); grounded if min y <= 3cm
    par = list(range(len(comps)))
    def fnd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    tol = .02
    for i in range(len(comps)):
        for j in range(i + 1, len(comps)):
            a, b = comps[i], comps[j]
            if all(a[1][k] - tol <= b[2][k] and b[1][k] - tol <= a[2][k] for k in range(3)): par[fnd(i)] = fnd(j)
    grounded = {fnd(i) for i, c in enumerate(comps) if c[1].y <= ground + .03}
    for i, c in enumerate(comps):
        if fnd(i) not in grounded: rep['floating'].append((c[0], [round(x, 2) for x in c[1]], [round(x, 2) for x in c[2]]))
    if door:
        tris = []
        for nd in NODES:
            o = getattr(nd, 'obj', None)
            if o and nd.name != 'door': tris += mesh_world_tris(o)
        verts = [p for t in tris for p in t]; polys = [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(tris))]
        bvh = BVHTree.FromPolygons(verts, polys)
        h = Vector(door['hinge']); n = Vector(door['normal']).normalized(); sd = V(0, 1, 0).cross(n).normalized() * -1
        # sd = direction along the door from hinge to latch; caller passes 'side' sign
        sd = Vector(door.get('along', sd)).normalized()
        w = door['width']; low = 99.0; blocked = []
        for fu in (.15, .3, .5, .7, .85):
            for dn in (0.0, .15, .35, .6):   # door plane .. in front of it
                p = h + sd * (w * fu) + n * dn + V(0, .03, 0)
                hit = bvh.ray_cast(p, V(0, 1, 0), 10)
                if hit[0] is not None: low = min(low, hit[0].y)
            for y in (.1, .5, .9, 1.3, ref_h + .1):   # horizontal ray from 1m in front toward the door plane
                p = h + sd * (w * fu) + n * 1.0 + V(0, y, 0)
                hit = bvh.ray_cast(p, -n, .98)
                if hit[0] is not None: blocked.append([round(x, 2) for x in hit[0]])
        rep['door'] = {'clear_height': round(low, 3), 'need': ref_h + .15, 'ok': low >= ref_h + .15 and not blocked,
                       'blocked_rays': blocked[:5]}
    return rep

def finish(out_dir, name, door=None, models_dir=None, ground=0.0, extra=None):
    for nd in NODES: nd.done()
    bpy.context.view_layer.update()   # refresh matrix_world after moving origins to pivots (checks need it)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.data.validate()
    rep = check(door, ground=ground)
    if extra: rep.update(extra())
    rep['tris'] = tri_count()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + '.gltf')
    for o in bpy.data.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLTF_SEPARATE', export_apply=True, export_yup=True,
                              export_materials='EXPORT', export_texcoords=False)
    if models_dir:
        here = os.path.dirname(os.path.abspath(__file__))
        subprocess.run(['python3', os.path.join(here, '..', 'tools', 'embed.py'), out_dir, models_dir, name], check=True)
        rep['kb'] = round(os.path.getsize(os.path.join(models_dir, name + '.json')) / 1024, 1)
    print('REPORT', name, json.dumps(rep))
    return rep
