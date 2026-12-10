# Blender (bpy) generator for mantis-village species models.
# All coordinates are three.js space (x forward, y up, z side). Each part is authored in its own local
# frame whose origin is the game's animation pivot. Parts: thorax, abd, wings, head, armL/armR, leg0L.. leg1R
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; ONLY = argv[1:] or None
os.makedirs(OUT, exist_ok=True)

C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))  # three -> blender
def bv(v): return C @ Vector(v)
V = lambda x, y, z=0.0: Vector((x, y, z))

FIX = {'Black': (.05, .05, .06), 'White': (1, 1, 1), 'Yellow': (1, .8, .2), 'Red': (.88, .2, .2), 'Purple': (.42, .2, .68),
       'Pink': (1, .55, .75), 'Cream': (.98, .94, .8), 'Orange': (1, .55, .15), 'Blue': (.3, .55, .95), 'Green': (.35, .7, .25),
       'Body': (.6, .8, .4), 'Dark': (.3, .45, .2), 'Light': (.85, .95, .7), 'Wing': (.75, .9, .6)}
MATS = {}
def mat(n):
    if n not in MATS:
        m = bpy.data.materials.new(n); c = FIX[n]; 
        b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*c, 1)
        MATS[n] = m
    return MATS[n]

def new_obj(name, bm, material):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(mat(material))
    for p in me.polygons: p.use_smooth = True
    return o

def activate(o):
    for x in bpy.data.objects:
        if x is not o: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)

def axes_matrix(c, ax, ay, az):
    a, b, d = bv(ax), bv(ay), bv(az)
    if a.cross(b).dot(d) < 0: d = -d   # keep right-handed so normals point outward
    m = Matrix(((a.x, b.x, d.x, 0), (a.y, b.y, d.y, 0), (a.z, b.z, d.z, 0), (0, 0, 0, 1)))
    return Matrix.Translation(bv(c)) @ m

def basis(dirv, up=None):
    up = V(0, 1, 0) if up is None else Vector(up)
    d = Vector(dirv).normalized()
    u = up - d * up.dot(d)
    if u.length < 1e-4: u = V(0, 0, 1) - d * d.z
    u.normalize(); w = d.cross(u)
    return d, u, w

class Soup:
    """Blobby organic volume: union of ellipsoids, voxel-remeshed and smoothed."""
    def __init__(s): s.bm = bmesh.new()
    def ell(s, c, ax, ay, az, seg=18):
        bmesh.ops.create_uvsphere(s.bm, u_segments=seg, v_segments=max(8, seg // 2), radius=1.0, matrix=axes_matrix(c, ax, ay, az))
    def sph(s, c, rx, ry=None, rz=None, seg=18):
        ry = rx if ry is None else ry; rz = rx if rz is None else rz
        s.ell(c, V(rx, 0, 0), V(0, ry, 0), V(0, 0, rz), seg)
    def limb(s, pts, radii, flat=1.0, step=.3):
        for i in range(len(pts) - 1):
            a, b = Vector(pts[i]), Vector(pts[i + 1]); ra, rb = radii[i], radii[i + 1]
            n = max(2, int((b - a).length / (min(ra, rb) * step)) + 1)
            for k in range(n + 1):
                t = k / n; r = ra + (rb - ra) * t
                s.sph(a.lerp(b, t), r, r, r * flat, seg=12)
    def blade(s, c, dirv, length, width, thick, up=None, seg=20):
        d, u, w = basis(dirv, up)
        s.ell(c, d * length, u * thick, w * width, seg)
    def build(s, name, material, voxel=.008, smooth=4, faces=2500, belly=None):
        o = new_obj(name, s.bm, material)
        r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.adaptivity = 0
        sm = o.modifiers.new('s', 'SMOOTH'); sm.factor = .5; sm.iterations = smooth
        activate(o)
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
        n = len(o.data.polygons)
        if n > faces:
            d = o.modifiers.new('d', 'DECIMATE'); d.ratio = faces / n
            bpy.ops.object.modifier_apply(modifier='d')
        for p in o.data.polygons: p.use_smooth = True
        if belly:  # two-tone: faces facing down get a second material
            o.data.materials.append(mat(belly)); idx = len(o.data.materials) - 1
            for p in o.data.polygons:
                if p.normal.z < -.35: p.material_index = idx
        return o

def ell_obj(name, material, c, ax, ay, az, seg=16):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=1.0, matrix=axes_matrix(c, ax, ay, az))
    return new_obj(name, bm, material)

def disc(name, material, c, normal, r, thick=.012, seg=16, stretch=1.0, up=None):
    n, u, w = basis(normal, up)
    return ell_obj(name, material, c, n * thick, u * r * stretch, w * r, seg)

def tube(name, material, pts, r0, r1, sides=8, res=6):
    P = [Vector(p) for p in pts]
    def cr(i, t):
        p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[min(i + 1, len(P) - 1)]; p3 = P[min(i + 2, len(P) - 1)]
        return .5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    S = []
    for i in range(len(P) - 1):
        for k in range(res): S.append(cr(i, k / res))
    S.append(P[-1])
    bm = bmesh.new(); rings = []; prev_n = None
    for j, p in enumerate(S):
        t = (S[min(j + 1, len(S) - 1)] - S[max(j - 1, 0)]).normalized()
        if prev_n is None:
            prev_n = (V(0, 1, 0) if abs(t.y) < .9 else V(1, 0, 0)).cross(t).normalized()
        n = (prev_n - t * prev_n.dot(t)).normalized(); prev_n = n; b = t.cross(n)
        r = r0 + (r1 - r0) * j / (len(S) - 1)
        rings.append([bm.verts.new(bv(p + (n * math.cos(a) + b * math.sin(a)) * r)) for a in [2 * math.pi * q / sides for q in range(sides)]])
    for j in range(len(rings) - 1):
        for q in range(sides):
            bm.faces.new((rings[j][q], rings[j][(q + 1) % sides], rings[j + 1][(q + 1) % sides], rings[j + 1][q]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm, material)

def cone(name, material, base, tip, r, seg=8):
    a, b = Vector(base), Vector(tip); d, u, w = basis(b - a)
    bm = bmesh.new()
    m = axes_matrix((a + b) / 2, w, u, d)  # cone axis (local z) -> d
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=0.0, depth=(b - a).length, matrix=m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm, material)

def join(objs, name, pivot):
    objs = [o for o in objs if o]
    activate(objs[0])
    for o in objs[1:]: o.select_set(True)
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    o.location = bv(pivot)  # mesh is authored in its local frame; location places it for previewing
    return o

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)

# aw: abdomen half width, ah: half height, al: length, wl: wing length factor, thick: body chunkiness
SPEC = {
 'dark':   dict(aw=.15, ah=.16, al=.9,  wl=.6,  thick=1.1),   # 좀사마귀: stout, brown, short wings
 'basic':  dict(aw=.14, ah=.15, al=1.05, wl=1.05, thick=.9),  # 왕사마귀: long, slender, green costal stripe
 'spot':   dict(aw=.15, ah=.16, al=.98, wl=.98, thick=1.0),   # 항라사마귀: eye-spot on foreleg coxa
 'wide':   dict(aw=.27, ah=.15, al=.92, wl=.95, thick=1.1),   # 넓적배사마귀: wide flat belly, yellow tubercles, white stigma
 'eye':    dict(aw=.15, ah=.15, al=.8,  wl=.85, thick=1.0),   # 꽃사마귀: small, cream, wing eye-spots
 'leaf':   dict(aw=.14, ah=.14, al=.88, wl=.95, thick=.9),    # 유령사마귀: dead leaf, leaf crest
 'orchid': dict(aw=.19, ah=.16, al=.82, wl=.8,  thick=1.05),  # 난초사마귀: petal legs, pink
 'devil':  dict(aw=.13, ah=.13, al=.95, wl=.95, thick=.85),   # 악마꽃사마귀: big, coloured foreleg shields, horn
}

def build(k):
    clear(); sp = SPEC[k]
    top = V(.38, 1.05, 0) if k == 'devil' else V(.34, .92, 0)
    armP = V(top.x - .06, top.y - .16, .08)

    # ================= THORAX (pivot = body origin) =================
    so = Soup(); th = sp['thick']
    base = V(0, .38, 0)
    so.sph(V(.0, .4, 0), .11 * th, .1 * th, .1 * th)
    so.sph(V(-.05, .38, 0), .1 * th, .085 * th, .09 * th)
    pr = [base + (top - base) * t for t in (.12, .45, .78, .97)]
    so.limb(pr, [.085 * th, .06 * th, .075 * th, .062 * th], flat=1.0)
    so.sph(V(armP.x, armP.y - .01, 0), .07 * th, .065, .1 * th)
    if k == 'wide':
        so.ell(base + (top - base) * .7, V(.07, 0, 0), V(0, .05, 0), V(0, 0, .12))
    if k == 'orchid':
        so.ell(base + (top - base) * .72, V(.08, 0, 0), V(0, .05, 0), V(0, 0, .11))
    parts = [so.build('thorax_c', 'Body', voxel=.007, smooth=4, faces=1100, belly='Light')]
    pd = (top - base).normalized()
    if k in ('leaf', 'devil', 'eye'):
        w = {'leaf': .2, 'devil': .16, 'eye': .11}[k]
        L = {'leaf': .24, 'devil': .3, 'eye': .13}[k]
        c = base + (top - base) * (.6 if k != 'eye' else .7)
        nrm = V(-pd.y, pd.x, 0)
        for s in (1, -1):
            wd = (V(0, 0, s) * .8 + nrm * .45).normalized()
            parts.append(ell_obj('pro', 'Body', c + wd * w * .5, pd * L, pd.cross(wd).normalized() * .016, wd * w * .7, seg=22))
            parts.append(tube('prv', 'Dark', [c + wd * .02, c + wd * w * .6 + pd * .03, c + wd * w * 1.0], .007, .004, 5, 3))
    if k == 'basic':
        for s in (1, -1):
            parts.append(tube('edge', 'Green', [base + (top - base) * t + V(0, 0, s * .055) for t in (.3, .6, .9)], .012, .01, 6))
    join(parts, 'thorax', V(0, 0, 0))

    # ================= ABDOMEN (pivot (-.02,.38,0)) =================
    aw, ah, al = sp['aw'], sp['ah'], sp['al']
    so = Soup(); N = 7
    prof = [.62, .9, 1.0, 1.0, .9, .72, .45]
    if k == 'wide': prof = [.62, .92, 1.05, 1.08, 1.0, .8, .5]
    if k == 'orchid': prof = [.6, .88, 1.05, 1.08, 1.0, .82, .55]
    for i in range(N):
        t = i / (N - 1); x = -.06 - al * .86 * t
        y = .03 * math.sin(t * math.pi) + (.06 * t * t if k == 'orchid' else 0) + (.16 * t ** 2.5 if k == 'leaf' else 0)
        so.sph(V(x, y, 0), al / N * .78, ah * prof[i], aw * prof[i], seg=18)
    so.sph(V(-.06 - al * .92, .0, 0), .05, .04, .04)
    parts = [so.build('abd_c', 'Body', voxel=.008, smooth=3, faces=1500, belly='Light')]
    for s in (1, -1):
        parts.append(tube('cerc', 'Dark', [V(-.06 - al * .9, .0, s * .02), V(-.06 - al * .98, .02, s * .05), V(-.06 - al * 1.04, .05, s * .06)], .012, .005, 6))
    if k in ('leaf', 'devil'):
        for i in range(3):
            t = (.35 + i * .22); x = -.06 - al * .86 * t; y = .16 * t ** 2.5 if k == 'leaf' else 0
            for s in (1, -1):
                wd = V(0, -.5, s).normalized()
                parts.append(ell_obj('lobe', 'Body', V(x, y - .02, s * aw * .8) + wd * .05, V(.1, 0, 0), V(1, 0, 0).cross(wd).normalized() * .012, wd * .07, seg=16))
    if k == 'orchid':
        for i in range(4):
            x = -.22 - i * al * .17
            for s in (1, -1):
                parts.append(ell_obj('flange', 'Light', V(x, .03 + .06 * (i / 3) ** 2, s * (aw + .03)), V(.1, 0, 0), V(0, .016, 0), V(0, .03, s * .085), seg=16))
    join(parts, 'abd', V(-.02, .38, 0))

    # ================= WINGS (adult only, same pivot as abd) =================
    wl = sp['wl']; parts = []
    wy = ah * .85 + .03
    for s in (1, -1):
        L = al * .5 * wl; cx = -.06 - L
        vz = s * aw * .42
        so = Soup()
        so.ell(V(cx, wy, vz), V(L, 0, 0), V(0, .018, 0), V(0, 0, aw * .62), seg=28)
        parts.append(so.build('fw', 'Wing', voxel=.006, smooth=2, faces=500))
        for zz in (.45, .1, -.25):
            parts.append(tube('vein', 'Dark', [V(-.08, wy + .022, vz + s * zz * aw * .55), V(cx, wy + .025, vz + s * zz * aw * .62), V(cx - L * .8, wy + .015, vz + s * zz * aw * .35)], .005, .003, 5, 4))
        if k == 'basic':
            parts.append(tube('costa', 'Green', [V(-.08, wy + .02, vz + s * aw * .55), V(cx, wy + .026, vz + s * aw * .62), V(cx - L * .85, wy + .015, vz + s * aw * .3)], .014, .007, 6, 6))
        if k == 'wide':
            parts.append(disc('stigma', 'White', V(cx + L * .38, wy + .025, vz + s * aw * .5), V(0, 1, 0), .035, .008, up=V(1, 0, 0)))
        if k == 'eye':
            c = V(cx + L * .1, wy + .03, vz + s * .01)
            parts.append(disc('eyeO', 'Yellow', c, V(0, 1, 0), .095, .006, seg=24, up=V(1, 0, 0)))
            parts.append(disc('eyeM', 'Black', c + V(0, .008, 0), V(0, 1, 0), .058, .006, seg=20, up=V(1, 0, 0)))
            parts.append(disc('eyeH', 'White', c + V(.018, .015, s * .014), V(0, 1, 0), .02, .005, up=V(1, 0, 0)))
        if k == 'leaf':
            for j in range(4):
                parts.append(tube('crinkle', 'Dark', [V(-.12 - j * L * .4, wy + .023, vz - s * aw * .3), V(-.18 - j * L * .4, wy + .028, vz + s * aw * .1), V(-.14 - j * L * .4, wy + .02, vz + s * aw * .5)], .006, .003, 5, 4))
        if k == 'orchid':
            parts.append(disc('blush', 'Pink', V(cx, wy + .022, vz), V(0, 1, 0), .06, .008, stretch=2, up=V(1, 0, 0)))
    join(parts, 'wings', V(-.02, .38, 0))

    # ================= HEAD (pivot = head centre; eyes/mouth/cheeks stay procedural in game) ==========
    so = Soup()
    so.sph(V(0, 0, 0), .19, .17, .21, seg=24)
    so.sph(V(.09, -.13, 0), .09, .08, .085)
    so.sph(V(.05, .02, .15), .1); so.sph(V(.05, .02, -.15), .1)
    parts = [so.build('head_c', 'Body', voxel=.006, smooth=4, faces=1100)]
    for z in (0, .04, -.04):
        parts.append(ell_obj('ocel', 'Light', V(.15, .1 - abs(z) * .5, z), V(.012, 0, 0), V(0, .016, 0), V(0, 0, .016), seg=10))
    for s in (1, -1):
        parts.append(ell_obj('mand', 'Dark', V(.15, -.19, s * .03), V(.025, 0, 0), V(0, .03, 0), V(0, 0, .02), seg=10))
        parts.append(tube('palp', 'Light', [V(.12, -.16, s * .06), V(.17, -.22, s * .07), V(.21, -.25, s * .06)], .012, .008, 6, 4))
        parts.append(tube('ant', 'Dark', [V(.06, .14, s * .06), V(.02, .3, s * .1), V(-.06, .46, s * .16), V(-.2, .58, s * .26), V(-.3, .62, s * .33)], .013, .006, 6, 6))
    if k == 'leaf':
        so = Soup()
        so.blade(V(-.05, .36, 0), V(-.3, 1, 0), .24, .12, .016, up=V(.3, 0, 1))
        so.blade(V(-.16, .58, .0), V(-.5, 1, 0), .12, .07, .014, up=V(-.3, 0, 1))
        parts.append(so.build('crest', 'Body', voxel=.005, smooth=2, faces=800))
        parts.append(tube('rib', 'Dark', [V(.0, .14, .0), V(-.07, .38, .02), V(-.2, .64, .0)], .009, .004, 5))
        for j in range(3):
            q = V(-.03 - j * .05, .26 + j * .12, 0)
            for s in (1, -1):
                parts.append(tube('rv', 'Dark', [q + V(0, 0, s * .008), q + V(.05, .05, s * .05)], .005, .003, 4, 2))
    if k == 'devil':
        so = Soup(); so.limb([V(-.01, .12, 0), V(-.04, .36, 0), V(-.07, .56, 0)], [.06, .035, .015], flat=.8)
        parts.append(so.build('horn', 'Body', voxel=.005, smooth=2, faces=500))
        for s in (1, -1):
            parts.append(ell_obj('hl', 'Body', V(-.05, .5, s * .045), V(.04, .02, 0), V(-.02, .09, 0), V(0, 0, .012), seg=14))
    if k in ('orchid', 'eye'):
        parts.append(cone('horn', 'Body', V(0, .13, 0), V(-.02, .13 + (.13 if k == 'orchid' else .09), 0), .045, 10))
    join(parts, 'head', top + V(.06, .12, 0))

    # ================= RAPTORIAL FORELEGS (pivot armP, mirrored) =================
    for s, nm in ((1, 'armL'), (-1, 'armR')):
        z = s * .04
        p1, p2, p3 = V(.22, -.24, z), V(.3, .06, z), V(.2, -.14, z)
        so = Soup()
        so.limb([V(0, 0, 0), p1], [.062, .052], flat=.85)
        mid = (p1 + p2) / 2 + V(.035, 0, 0)
        so.limb([p1, mid, p2], [.048, .064 if k != 'devil' else .05, .042], flat=.65)
        parts = [so.build('fem', 'Body', voxel=.006, smooth=3, faces=700)]
        parts.append(tube('tibia', 'Dark' if k not in ('orchid', 'eye', 'devil') else 'Body', [p2, V(.28, -.03, z), p3], .032, .022, 7, 5))
        parts.append(cone('claw', 'Dark', p3, V(.24, -.22, z), .02, 6))
        for j in range(5):
            t = .18 + j * .16; q = p1.lerp(p2, t) + V(.04, 0, 0)
            parts.append(cone('sp', 'Dark', q, q + V(.04, -.018, 0), .009, 5))
        for j in range(3):
            q = p2.lerp(p3, .3 + j * .2) + V(-.02, 0, 0)
            parts.append(cone('sp', 'Dark', q, q + V(-.03, -.01, 0), .007, 5))
        o = V(0, 0, s)
        if k == 'spot':
            c = V(.11, -.12, s * .085)
            parts.append(disc('ring', 'Black', c, o, .058, .01, seg=20))
            parts.append(disc('dot', 'White', c + o * .009 + V(.008, .008, 0), o, .022, .008))
        if k == 'dark':
            parts.append(disc('band', 'Black', V(.12, -.14, s * .08), o, .045, .01, stretch=1.4, up=p1))
            parts.append(disc('wdot', 'White', V(.14, -.06, s * .088), o, .018, .008))
        if k == 'wide':
            for j in range(3):
                parts.append(ell_obj('tub', 'Yellow', V(.085 + j * .055, -.05 - j * .062, s * .03), V(.028, 0, 0), V(0, .028, 0), V(0, 0, .028), seg=12))
        if k == 'devil':
            c = V(.15, -.12, s * .065)
            parts.append(ell_obj('sh', 'Body', c, V(.13, -.03, 0), V(.03, .16, 0), V(0, 0, .02), seg=24))
            parts.append(disc('s1', 'Purple', c + o * .02, o, .1, .01, stretch=1.25, up=V(.1, 1, 0)))
            parts.append(disc('s2', 'Red', c + o * .03 + V(0, -.02, 0), o, .065, .01, stretch=1.2, up=V(.1, 1, 0)))
            parts.append(disc('s3', 'White', c + o * .038 + V(.01, -.05, 0), o, .03, .008))
            parts.append(disc('s4', 'Black', c + o * .036 + V(-.02, .05, 0), o, .02, .008))
            parts.append(ell_obj('fl', 'Body', V(.31, -.02, z), V(.04, 0, 0), V(0, .06, 0), V(0, 0, .012), seg=12))
        if k == 'orchid':
            parts.append(ell_obj('pet', 'Body', V(.12, -.13, s * .05), V(.1, -.03, 0), V(.02, .08, 0), V(0, 0, .016), seg=18))
            parts.append(disc('petc', 'Pink', V(.13, -.13, s * .066), o, .045, .006, stretch=1.4, up=V(1, -.3, 0)))
        if k == 'leaf':
            parts.append(ell_obj('fl', 'Body', V(.26, .02, z + s * .02), V(.05, 0, 0), V(0, .035, 0), V(0, 0, .01), seg=12))
        if k == 'eye':
            parts.append(disc('dot', 'Orange', V(.1, -.1, s * .075), o, .03, .008))
        join(parts, nm, V(armP.x, armP.y, armP.z * s))

    # ================= WALKING LEGS =================
    LEG = [(V(.1, .42, .07), V(.22, .6, .38), V(.36, 0, .5)), (V(-.04, .38, .07), V(-.3, .58, .38), V(-.5, 0, .5))]
    for i, (a, kn, ft) in enumerate(LEG):
        for s, sfx in ((1, 'L'), (-1, 'R')):
            A = V(a.x, a.y, a.z * s); K = V(kn.x, kn.y, kn.z * s) - A; F = V(ft.x, ft.y, ft.z * s) - A
            so = Soup(); so.limb([V(0, 0, 0), K], [.038, .03], flat=.8)
            lm = 'Dark' if k == 'dark' else 'Body'
            parts = [so.build('femur', lm, voxel=.006, smooth=2, faces=260)]
            parts.append(tube('tib', 'Dark', [K, K.lerp(F, .5) + V(0, .02, 0), F], .024, .016, 6, 5))
            d = F - K; h = V(d.x, 0, d.z).normalized()
            t1 = F + h * .06 + V(0, .012, 0); t2 = t1 + h * .05
            parts.append(tube('tars', 'Dark', [F, t1, t2], .015, .009, 5, 3))
            parts.append(ell_obj('knee', 'Dark', K, V(.028, 0, 0), V(0, .028, 0), V(0, 0, .028), seg=10))
            side = V(K.z, 0, -K.x).normalized()
            kd = K.normalized(); dn = (V(0, -1, 0) - kd * (-kd.y)).normalized()  # 'down' perpendicular to femur
            hang = dn
            pn = kd.cross(hang).normalized()
            if k == 'orchid':   # signature: big heart-shaped petal lobes on every walking femur
                c = K * .5 + hang * .09
                parts.append(ell_obj('petal', 'Body', c, kd * .19, hang * .13, pn * .016, seg=24))
                for sg in (1, -1):
                    parts.append(ell_obj('petal2', 'Light', c + hang * .03 + pn * sg * .008, kd * .1, hang * .05, pn * .012, seg=18))
                fd = (F - K).normalized()
                parts.append(ell_obj('petal3', 'Body', K.lerp(F, .22), fd * .07, (kd - fd * fd.dot(kd)).normalized() * .05, fd.cross(kd).normalized() * .014, seg=14))
            if k in ('leaf', 'devil'):
                parts.append(ell_obj('lobe', 'Body', K * .5 + hang * .045, kd * .1, hang * .05, pn * .012, seg=16))
            join(parts, 'leg%d%s' % (i, sfx), A)

    path = os.path.join(OUT, 'm_' + k + '.gltf')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLTF_SEPARATE', export_apply=True, export_yup=True, export_materials='EXPORT', export_texcoords=False)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    print('exported', k, 'tris', tris)

for k in (ONLY or list(SPEC.keys())):
    build(k)
