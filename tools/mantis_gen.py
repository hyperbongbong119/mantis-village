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


# ======================================================================================
# Species are described by PROPORTIONS + FEATURE LISTS. Every feature is a small reusable
# builder, so a new species is a new dict, not new code. See .claude/skills/mantis-species.
# ======================================================================================
import random
D = dict(top=(.34, .92), th=1.0, aw=.15, ah=.15, al=.95, prof=[.62, .9, 1.0, 1.0, .9, .72, .45], curl=0.0, curlpow=2.5,
         wl=1.0, ww=.62, pro=[], head=[], abdf=[], wing=[], arm=[], leg=[], legmat='Body', legth=1.0, armth=1.0, fem=.064,
         spread=1.0, mottle=None)
SPEC = {
 # ---- Korea / East Asia / Europe ----
 'dark':   dict(aw=.15, ah=.16, al=.9, wl=.6, th=1.1, legmat='Dark', arm=['dark']),                       # 좀사마귀
 'basic':  dict(top=(.36, .98), aw=.125, ah=.135, al=1.2, wl=1.12, ww=.9, th=.8, legth=.9, armth=.92, pro=[('edge',)], wing=['costa']),                # 왕사마귀
 'spot':   dict(aw=.155, ah=.165, al=.9, wl=.92, arm=['spot'], eye_r=.082),                                            # 항라사마귀
 'wide':   dict(aw=.31, ah=.15, al=.9, wl=.95, ww=1.15, th=1.15, stig=.06, prof=[.62, .92, 1.05, 1.08, 1.0, .8, .5],
                pro=[('bulge', .12)], wing=['stigma'], arm=['tub']),                                      # 넓적배사마귀
 'eye':    dict(aw=.15, al=.8, wl=.85, pro=[('lobes', .11, .13, .7, 'Body')], head=[('cone', .09, .045, 'Body')],
                wing=['eyespot'], arm=['eye']),                                                           # 꽃사마귀
 'leaf':   dict(aw=.14, ah=.14, al=.88, wl=.95, th=.9, curl=.16, pro=[('lobes', .2, .24, .6, 'Body')], head=['leafcrest'],
                abdf=[('lobes', 1.0)], wing=['crinkle'], arm=['leaf'], leg=[('lobe', 1.0)]),               # 유령사마귀
 'orchid': dict(aw=.19, ah=.16, al=.82, wl=.8, th=1.05, prof=[.6, .88, 1.05, 1.08, 1.0, .82, .55], curl=.06, curlpow=2,
                pro=[('bulge', .11)], head=[('cone', .13, .045, 'Body')], abdf=['flange'], wing=['blush'],
                arm=['orchid'], leg=['petal']),                                                           # 난초사마귀
 'devil':  dict(top=(.38, 1.05), aw=.13, ah=.13, al=.95, wl=.95, th=.85, pro=[('lobes', .16, .3, .6, 'Body')],
                head=['devilhorn'], abdf=[('lobes', 1.0)], arm=['devil'], leg=[('lobe', 1.0)]),            # 악마꽃사마귀
 # ---- world species ----
 'stick':  dict(top=(.42, 1.0), th=.62, aw=.085, ah=.095, al=1.25, prof=[.7, .85, .95, 1.0, 1.0, .9, .7], wl=1.0, ww=.75,
                legth=.7, armth=.75, fem=.05, spread=1.15, pro=[('knobs', 4)], head=[('cone', .07, .03, 'Body')],
                wing=['mottle'], mottle=('Dark', 22)),                                                    # 나뭇가지사마귀
 'ant':    dict(top=(.3, .84), aw=.13, ah=.15, al=.62, prof=[.32, .5, .95, 1.06, 1.0, .82, .5], wl=.7, legth=.85,
                spread=.9),                                                                               # 개미사마귀
 'shield': dict(aw=.18, ah=.16, al=.95, wl=1.0, th=1.05, pro=[('shield', .3, .3, .6, 'Body', False)], wing=['costa']), # 방패사마귀
 'unicorn':dict(aw=.14, ah=.14, al=.95, wl=.95, th=.9, pro=[('lobes', .1, .18, .62, 'Body')], head=[('unicorn', .58)],
                abdf=[('lobes', .8)], wing=['crinkle'], arm=['lobe'], leg=[('lobe', .9)]),                 # 유니콘사마귀
 'thistle':dict(aw=.15, al=.85, wl=.85, pro=[('lobes', .12, .16, .65, 'Light')], head=['crown'], abdf=[('lobes', .9)],
                wing=['band'], arm=['lobe'], leg=[('lobe', 1.0)], mottle=('Dark', 30)),                   # 엉겅퀴사마귀
 'deadleaf':dict(aw=.17, al=.9, wl=.95, pro=[('shield', .34, .36, .58, 'Body', True)], head=[('cone', .08, .04, 'Body')],
                abdf=[('lobes', 1.1)], wing=['deadleaf'], arm=['lobe'], leg=[('lobe', 1.0)], mottle=('Dark', 12)),  # 죽은잎사마귀
 'violin': dict(top=(.46, 1.28), th=.6, aw=.12, ah=.12, al=.95, wl=.95, pro=[('violin', .14, .84)], head=[('forked', .3)],
                abdf=[('lobes', 1.5)], wing=['crinkle'], arm=['lobe'], leg=[('lobe', 1.4)], spread=1.1),   # 바이올린사마귀
 'spiny':  dict(aw=.14, ah=.14, al=.72, wl=.6, curl=.26, curlpow=1.8, pro=[('lobes', .07, .1, .72, 'Light')], head=[('cone', .07, .035, 'Body')],
                abdf=['spines', 'bands'], wing=['spiral'], arm=['spines2']),                                       # 가시꽃사마귀
}
def spec(k):
    s = dict(D); s.update(SPEC[k]); return s

def build(k):
    clear(); sp = spec(k); rnd = random.Random(k)
    top = V(*sp['top']); base = V(0, .38, 0); th = sp['th']
    armP = V(top.x - .06, top.y - .16, .08)
    pd = (top - base).normalized(); nrm = V(-pd.y, pd.x, 0)   # pronotum direction / its 'up' normal

    # ================= THORAX (pivot = body origin) =================
    so = Soup()
    so.sph(V(.0, .4, 0), .11 * th, .1 * th, .1 * th)
    so.sph(V(-.05, .38, 0), .1 * th, .085 * th, .09 * th)
    pr = [base + (top - base) * t for t in (.12, .45, .78, .97)]
    so.limb(pr, [.085 * th, .06 * th, .075 * th, .062 * th], flat=1.0)
    so.sph(V(armP.x, armP.y - .01, 0), .07 * max(th, .8), .065, .1 * max(th, .8))
    for f in sp['pro']:
        if f[0] == 'bulge':
            so.ell(base + (top - base) * .7, V(.075, 0, 0), V(0, .05, 0), V(0, 0, f[1]))
        if f[0] == 'knobs':   # twig nodes along the pronotum
            for i in range(f[1]):
                so.sph(base + (top - base) * (.25 + i * .18) + nrm * .03, .05 * th + .02)
    parts = [so.build('thorax_c', 'Body', voxel=.007, smooth=4, faces=1100, belly='Light')]
    for f in sp['pro']:
        if f[0] == 'edge':
            for s in (1, -1):
                parts.append(tube('edge', 'Green', [base + (top - base) * t + V(0, 0, s * .055) for t in (.3, .6, .9)], .012, .01, 6))
        if f[0] == 'lobes':   # lateral leafy expansions, tilted up so they read from side and above
            _, w, L, pos, m = f; c = base + (top - base) * pos
            for s in (1, -1):
                wd = (V(0, 0, s) * .8 + nrm * .45).normalized()
                parts.append(ell_obj('pro', m, c + wd * w * .5, pd * L, pd.cross(wd).normalized() * .016, wd * w * .7, seg=22))
                parts.append(tube('prv', 'Dark', [c + wd * .02, c + wd * w * .6 + pd * .03, c + wd * w * 1.0], .007, .004, 5, 3))
        if f[0] == 'shield':  # big plate over the pronotum (diamond, or wavy dead-leaf)
            _, w, L, pos, m, wavy = f; c = base + (top - base) * pos + nrm * .05
            so2 = Soup(); so2.ell(c, pd * L, nrm * .022, V(0, 0, w), seg=28)
            for s in (1, -1):
                so2.ell(c + V(0, 0, s * w * .8), pd * .07, nrm * .02, V(0, 0, w * .32), seg=12)   # pointed corners
            if wavy:
                for i in range(10):
                    a = i / 10 * 2 * math.pi; q = c + pd * (math.cos(a) * L * .92) + V(0, 0, math.sin(a) * w * .95)
                    so2.ell(q, pd * .06, nrm * .02, V(0, 0, .06), seg=10)
            parts.append(so2.build('shield', m, voxel=.006, smooth=2, faces=900))
            parts.append(tube('rib', 'Dark', [c - pd * L * .85 + nrm * .02, c + nrm * .026, c + pd * L * .85 + nrm * .02], .01, .006, 5))
            for s in (1, -1):
                for t in (-.4, .2):
                    parts.append(tube('rv', 'Dark', [c + pd * L * t + nrm * .024, c + pd * L * (t + .25) + V(0, 0, s * w * .7) + nrm * .02], .006, .003, 4, 2))
        if f[0] == 'violin':  # long thin neck with a rounded 'violin body' plate near the front
            _, r, pos = f; c = base + (top - base) * pos + nrm * .02
            so2 = Soup(); so2.ell(c, pd * r * 1.1, nrm * .02, V(0, 0, r), seg=24)
            for s in (1, -1): so2.ell(c - pd * r * .5 + V(0, 0, s * r * .55), pd * r * .5, nrm * .02, V(0, 0, r * .55), seg=14)
            parts.append(so2.build('violin', 'Body', voxel=.006, smooth=2, faces=700))
            parts.append(tube('vr', 'Dark', [c - pd * r + nrm * .02, c + nrm * .024, c + pd * r + nrm * .02], .008, .005, 5))
    if sp['mottle']:
        m, n = sp['mottle']
        for i in range(n // 3):
            t = rnd.uniform(.15, .95); q = base + (top - base) * t
            parts.append(disc('mt', m, q + nrm * (.065 * th) + V(0, 0, rnd.uniform(-.03, .03)), nrm, rnd.uniform(.012, .022), .006))
    join(parts, 'thorax', V(0, 0, 0))

    # ================= ABDOMEN (pivot (-.02,.38,0)) =================
    aw, ah, al, prof = sp['aw'], sp['ah'], sp['al'], sp['prof']
    N = len(prof)
    def ay(t): return .03 * math.sin(t * math.pi) + sp['curl'] * t ** sp['curlpow']
    def ar(t):
        i = min(N - 2, int(t * (N - 1))); f = t * (N - 1) - i; return prof[i] + (prof[i + 1] - prof[i]) * f
    so = Soup()
    for i in range(N):
        t = i / (N - 1); so.sph(V(-.06 - al * .86 * t, ay(t), 0), al / N * .78, ah * prof[i], aw * prof[i], seg=18)
    so.sph(V(-.06 - al * .92, ay(1), 0), .05, .04, .04)
    parts = [so.build('abd_c', 'Body', voxel=.008, smooth=3, faces=1500, belly='Light')]
    for s in (1, -1):
        parts.append(tube('cerc', 'Dark', [V(-.06 - al * .9, ay(1), s * .02), V(-.06 - al * .98, ay(1) + .02, s * .05), V(-.06 - al * 1.04, ay(1) + .05, s * .06)], .012, .005, 6))
    for f in sp['abdf']:
        if isinstance(f, tuple) and f[0] == 'lobes':   # leafy lateral lobes
            sc = f[1]
            for i in range(3):
                t = .35 + i * .22; x = -.06 - al * .86 * t
                for s in (1, -1):
                    wd = V(0, -.5, s).normalized()
                    parts.append(ell_obj('lobe', 'Body', V(x, ay(t) - .02, s * aw * ar(t) * .85) + wd * .05 * sc, V(.1 * sc, 0, 0), V(1, 0, 0).cross(wd).normalized() * .012, wd * .07 * sc, seg=16))
        if f == 'flange':
            for i in range(4):
                t = .18 + i * .2; x = -.06 - al * .86 * t
                for s in (1, -1):
                    parts.append(ell_obj('flange', 'Light', V(x, ay(t) + .03, s * (aw * ar(t) + .03)), V(.1, 0, 0), V(0, .016, 0), V(0, .03, s * .085), seg=16))
        if f == 'spines':
            for i in range(6):
                t = .15 + i * .14; x = -.06 - al * .86 * t
                for s in (1, -1):
                    b0 = V(x, ay(t) + ah * ar(t) * .45, s * aw * ar(t) * .78)
                    parts.append(cone('sp', 'Dark', b0, b0 + V(-.025, .085, s * .07), .022, 6))
        if f == 'bands':   # pink rings around the abdomen (spiny flower mantis)
            for t in (.3, .55, .78):
                x = -.06 - al * .86 * t
                parts.append(ell_obj('band', 'Pink', V(x, ay(t), 0), V(.014, 0, 0), V(0, ah * ar(t) * 1.04, 0), V(0, 0, aw * ar(t) * 1.04), seg=20))
    if sp['mottle']:
        m, n = sp['mottle']
        for i in range(n // 2):
            t = rnd.uniform(.05, .9); a = rnd.uniform(-1.2, 1.2)
            q = V(-.06 - al * .86 * t, ay(t) + math.cos(a) * ah * ar(t) * .98, math.sin(a) * aw * ar(t) * .98)
            parts.append(disc('mt', m, q, V(0, math.cos(a), math.sin(a)), rnd.uniform(.012, .024), .006))
    join(parts, 'abd', V(-.02, .38, 0))

    # ================= WINGS (adult only, same pivot as abd) =================
    wl = sp['wl']; parts = []; wy = ah * .85 + .03
    for s in (1, -1):
        L = al * .5 * wl; cx = -.06 - L; vz = s * aw * .42; W_ = aw * sp['ww']
        so = Soup(); so.ell(V(cx, wy, vz), V(L, 0, 0), V(0, .018, 0), V(0, 0, W_), seg=28)
        parts.append(so.build('fw', 'Wing', voxel=.006, smooth=2, faces=500))
        if 'deadleaf' not in sp['wing']:
            for zz in (.45, .1, -.25):
                parts.append(tube('vein', 'Dark', [V(-.08, wy + .022, vz + s * zz * aw * .55), V(cx, wy + .025, vz + s * zz * aw * .62), V(cx - L * .8, wy + .015, vz + s * zz * aw * .35)], .005, .003, 5, 4))
        up = V(0, 1, 0); top_y = wy + .022
        for p in sp['wing']:
            if p == 'costa':
                parts.append(tube('costa', 'Green', [V(-.08, wy + .02, vz + s * aw * .55), V(cx, wy + .026, vz + s * aw * .62), V(cx - L * .85, wy + .015, vz + s * aw * .3)], .014, .007, 6, 6))
            if p == 'stigma':
                parts.append(disc('stigma', 'White', V(cx + L * .38, wy + .025, vz + s * aw * .5), up, sp.get('stig', .035), .008, up=V(1, 0, 0)))
            if p == 'eyespot':
                c = V(cx + L * .1, wy + .03, vz + s * .01)
                parts.append(disc('eyeO', 'Yellow', c, up, .095, .006, seg=24, up=V(1, 0, 0)))
                parts.append(disc('eyeM', 'Black', c + V(0, .008, 0), up, .058, .006, seg=20, up=V(1, 0, 0)))
                parts.append(disc('eyeH', 'White', c + V(.018, .015, s * .014), up, .02, .005, up=V(1, 0, 0)))
            if p == 'spiral':   # '9'-shaped spiral eye of the spiny flower mantis
                c = V(cx + L * .15, wy + .028, vz + s * .01)
                for j, (r, m) in enumerate(((.085, 'Yellow'), (.065, 'Green'), (.045, 'Cream'), (.022, 'Black'))):
                    parts.append(disc('sp%d' % j, m, c + V(0, .005 * j, 0), up, r, .006, seg=22, up=V(1, 0, 0)))
                arc = [c + V(math.cos(a) * .075 - .0, .03, s * math.sin(a) * .075) for a in [i * .45 for i in range(9)]] + [c + V(-.16, .03, s * -.02)]
                parts.append(tube('spt', 'Black', arc, .009, .006, 5, 3))
            if p == 'crinkle':
                for j in range(4):
                    parts.append(tube('crinkle', 'Dark', [V(-.12 - j * L * .4, wy + .023, vz - s * aw * .3), V(-.18 - j * L * .4, wy + .028, vz + s * aw * .1), V(-.14 - j * L * .4, wy + .02, vz + s * aw * .5)], .006, .003, 5, 4))
            if p == 'blush':
                parts.append(disc('blush', 'Pink', V(cx, top_y, vz), up, .06, .008, stretch=2, up=V(1, 0, 0)))
            if p == 'band':
                parts.append(disc('band', 'Dark', V(cx - L * .35, top_y, vz), up, W_ * .8, .006, stretch=.35, up=V(1, 0, 0)))
                parts.append(disc('band2', 'Light', V(cx + L * .45, top_y, vz), up, W_ * .6, .006, stretch=.5, up=V(1, 0, 0)))
            if p == 'deadleaf':  # midrib + side veins + dark blotches: a dry leaf
                parts.append(tube('mid', 'Dark', [V(-.08, top_y, vz), V(cx, top_y + .006, vz + s * .01), V(cx - L * .9, top_y, vz)], .009, .005, 5, 5))
                for j in range(5):
                    x0 = -.12 - j * L * .36
                    for q in (1, -1):
                        parts.append(tube('sv', 'Dark', [V(x0, top_y + .002, vz), V(x0 - .1, top_y + .002, vz + q * W_ * .8)], .005, .003, 4, 2))
                for j in range(3):
                    parts.append(disc('bl', 'Dark', V(cx + rnd.uniform(-L * .6, L * .6), top_y + .004, vz + rnd.uniform(-W_ * .5, W_ * .5)), up, rnd.uniform(.02, .04), .005, up=V(1, 0, 0)))
            if p == 'mottle' and sp['mottle']:
                m, n = sp['mottle']
                for j in range(n // 2):
                    parts.append(disc('mt', m, V(cx + rnd.uniform(-L * .8, L * .8), top_y + .002, vz + rnd.uniform(-W_ * .6, W_ * .6)), up, rnd.uniform(.01, .02), .005, up=V(1, 0, 0)))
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
    for f in sp['head']:
        if f == 'leafcrest':
            so = Soup()
            so.blade(V(-.05, .36, 0), V(-.3, 1, 0), .24, .12, .016, up=V(.3, 0, 1))
            so.blade(V(-.16, .58, .0), V(-.5, 1, 0), .12, .07, .014, up=V(-.3, 0, 1))
            parts.append(so.build('crest', 'Body', voxel=.005, smooth=2, faces=800))
            parts.append(tube('rib', 'Dark', [V(.0, .14, .0), V(-.07, .38, .02), V(-.2, .64, .0)], .009, .004, 5))
            for j in range(3):
                q = V(-.03 - j * .05, .26 + j * .12, 0)
                for s in (1, -1):
                    parts.append(tube('rv', 'Dark', [q + V(0, 0, s * .008), q + V(.05, .05, s * .05)], .005, .003, 4, 2))
        if f == 'devilhorn':
            so = Soup(); so.limb([V(-.01, .12, 0), V(-.04, .36, 0), V(-.07, .56, 0)], [.06, .035, .015], flat=.8)
            parts.append(so.build('horn', 'Body', voxel=.005, smooth=2, faces=500))
            for s in (1, -1):
                parts.append(ell_obj('hl', 'Body', V(-.05, .5, s * .045), V(.04, .02, 0), V(-.02, .09, 0), V(0, 0, .012), seg=14))
        if f == 'crown':   # ring of little leafy points
            for i in range(5):
                a = (i - 2) * .5
                b0 = V(-.02, .15, math.sin(a) * .1); tip = b0 + V(-.04, .17 - abs(a) * .05, math.sin(a) * .05)
                parts.append(ell_obj('cr', 'Body', (b0 + tip) / 2, (tip - b0) * .55, V(.025, 0, 0), V(0, 0, .02), seg=12))
                parts.append(ell_obj('crt', 'Green', tip, V(.018, 0, 0), V(0, .018, 0), V(0, 0, .018), seg=8))
        if isinstance(f, tuple):
            if f[0] == 'cone':
                _, h, r, m = f; parts.append(cone('horn', m, V(0, .13, 0), V(-.02, .13 + h, 0), r, 10))
            if f[0] == 'unicorn':   # long horn that splits into two little leaves at the tip
                h = f[1]; so = Soup(); so.limb([V(0, .12, 0), V(-.05, .12 + h * .55, 0), V(-.1, .12 + h, 0)], [.075, .048, .024], flat=.7)
                parts.append(so.build('horn', 'Body', voxel=.005, smooth=2, faces=600))
                for s in (1, -1):
                    parts.append(ell_obj('hl', 'Light', V(-.12, .12 + h, s * .055), V(-.045, .075, 0), V(0, 0, s * .07), V(.014, .008, 0), seg=14))
            if f[0] == 'forked':    # bifid head process (violin mantis)
                h = f[1]; so = Soup(); so.limb([V(0, .12, 0), V(-.04, .12 + h * .7, 0)], [.045, .025], flat=.8)
                parts.append(so.build('horn', 'Body', voxel=.005, smooth=2, faces=400))
                for s in (1, -1):
                    parts.append(cone('fk', 'Body', V(-.04, .12 + h * .7, 0), V(-.07, .12 + h, s * .05), .02, 8))
    join(parts, 'head', top + V(.06, .12, 0))

    # ================= RAPTORIAL FORELEGS (pivot armP, mirrored) =================
    at = sp['armth']
    for s, nm in ((1, 'armL'), (-1, 'armR')):
        z = s * .04
        p1, p2, p3 = V(.22, -.24, z), V(.3, .06, z), V(.2, -.14, z)
        so = Soup()
        so.limb([V(0, 0, 0), p1], [.062 * at, .052 * at], flat=.85)
        mid = (p1 + p2) / 2 + V(.035, 0, 0)
        so.limb([p1, mid, p2], [.048 * at, (sp['fem'] if 'devil' not in sp['arm'] else .05) * at, .042 * at], flat=.65)
        parts = [so.build('fem', 'Body', voxel=.006, smooth=3, faces=700)]
        parts.append(tube('tibia', 'Dark' if k not in ('orchid', 'eye', 'devil', 'thistle', 'spiny') else 'Body', [p2, V(.28, -.03, z), p3], .032 * at, .022 * at, 7, 5))
        parts.append(cone('claw', 'Dark', p3, V(.24, -.22, z), .02, 6))
        nsp = 8 if 'spines2' in sp['arm'] else 5
        for j in range(nsp):
            t = .15 + j * (.7 / nsp) * 1.15; q = p1.lerp(p2, min(t, .95)) + V(.04 * at, 0, 0)
            parts.append(cone('sp', 'Dark', q, q + V(.04, -.018, 0) * (1.3 if nsp == 8 else 1), .009, 5))
        for j in range(3):
            q = p2.lerp(p3, .3 + j * .2) + V(-.02, 0, 0)
            parts.append(cone('sp', 'Dark', q, q + V(-.03, -.01, 0), .007, 5))
        o = V(0, 0, s)
        for f in sp['arm']:
            if f == 'spot':
                c = V(.11, -.12, s * .085)
                er = sp.get('eye_r', .058)
                parts.append(disc('ring', 'Black', c, o, er, .01, seg=20))
                parts.append(disc('dot', 'White', c + o * .009 + V(.008, .008, 0), o, er * .38, .008))
            if f == 'dark':
                parts.append(disc('band', 'Black', V(.12, -.14, s * .08), o, .045, .01, stretch=1.4, up=p1))
                parts.append(disc('wdot', 'White', V(.14, -.06, s * .088), o, .018, .008))
            if f == 'tub':
                for j in range(3):
                    parts.append(ell_obj('tub', 'Yellow', V(.085 + j * .055, -.05 - j * .062, s * .03), V(.028, 0, 0), V(0, .028, 0), V(0, 0, .028), seg=12))
            if f == 'devil':
                c = V(.15, -.12, s * .065)
                parts.append(ell_obj('sh', 'Body', c, V(.13, -.03, 0), V(.03, .16, 0), V(0, 0, .02), seg=24))
                parts.append(disc('s1', 'Purple', c + o * .02, o, .1, .01, stretch=1.25, up=V(.1, 1, 0)))
                parts.append(disc('s2', 'Red', c + o * .03 + V(0, -.02, 0), o, .065, .01, stretch=1.2, up=V(.1, 1, 0)))
                parts.append(disc('s3', 'White', c + o * .038 + V(.01, -.05, 0), o, .03, .008))
                parts.append(disc('s4', 'Black', c + o * .036 + V(-.02, .05, 0), o, .02, .008))
                parts.append(ell_obj('fl', 'Body', V(.31, -.02, z), V(.04, 0, 0), V(0, .06, 0), V(0, 0, .012), seg=12))
            if f == 'orchid':
                parts.append(ell_obj('pet', 'Body', V(.12, -.13, s * .05), V(.1, -.03, 0), V(.02, .08, 0), V(0, 0, .016), seg=18))
                parts.append(disc('petc', 'Pink', V(.13, -.13, s * .066), o, .045, .006, stretch=1.4, up=V(1, -.3, 0)))
            if f in ('leaf', 'lobe'):
                parts.append(ell_obj('fl', 'Body', V(.26, .02, z + s * .02), V(.05, 0, 0), V(0, .035, 0), V(0, 0, .01), seg=12))
                if f == 'lobe':
                    parts.append(ell_obj('cx', 'Body', V(.1, -.12, s * .05), V(.09, -.06, 0), V(.03, .05, 0), V(0, 0, .012), seg=16))
            if f == 'eye':
                parts.append(disc('dot', 'Orange', V(.1, -.1, s * .075), o, .03, .008))
        join(parts, nm, V(armP.x, armP.y, armP.z * s))

    # ================= WALKING LEGS =================
    sr = sp['spread']; lt = sp['legth']
    LEG = [(V(.1, .42, .07), V(.22, .6, .38), V(.36, 0, .5)), (V(-.04, .38, .07), V(-.3, .58, .38), V(-.5, 0, .5))]
    for i, (a, kn, ft) in enumerate(LEG):
        kn = V(kn.x * sr, kn.y, kn.z * sr); ft = V(ft.x * sr, 0, ft.z * sr)
        for s, sfx in ((1, 'L'), (-1, 'R')):
            A = V(a.x, a.y, a.z * s); K = V(kn.x, kn.y, kn.z * s) - A; F = V(ft.x, ft.y, ft.z * s) - A
            so = Soup(); so.limb([V(0, 0, 0), K], [.038 * lt, .03 * lt], flat=.8)
            parts = [so.build('femur', sp['legmat'], voxel=.006, smooth=2, faces=260)]
            parts.append(tube('tib', 'Dark', [K, K.lerp(F, .5) + V(0, .02, 0), F], .024 * lt, .016 * lt, 6, 5))
            d = F - K; h = V(d.x, 0, d.z).normalized()
            t1 = F + h * .06 + V(0, .012, 0); t2 = t1 + h * .05
            parts.append(tube('tars', 'Dark', [F, t1, t2], .015, .009, 5, 3))
            parts.append(ell_obj('knee', 'Dark', K, V(.028, 0, 0), V(0, .028, 0), V(0, 0, .028), seg=10))
            kd = K.normalized(); hang = (V(0, -1, 0) - kd * (-kd.y)).normalized(); pn = kd.cross(hang).normalized()
            for f in sp['leg']:
                if f == 'petal':   # big heart-shaped petal lobes on every walking femur
                    c = K * .5 + hang * .09
                    parts.append(ell_obj('petal', 'Body', c, kd * .19, hang * .13, pn * .016, seg=24))
                    for sg in (1, -1):
                        parts.append(ell_obj('petal2', 'Light', c + hang * .03 + pn * sg * .008, kd * .1, hang * .05, pn * .012, seg=18))
                    fd = (F - K).normalized()
                    parts.append(ell_obj('petal3', 'Body', K.lerp(F, .22), fd * .07, (kd - fd * fd.dot(kd)).normalized() * .05, fd.cross(kd).normalized() * .014, seg=14))
                if isinstance(f, tuple) and f[0] == 'lobe':
                    sc = f[1]
                    parts.append(ell_obj('lobe', 'Body', K * .5 + hang * .045 * sc, kd * .1 * sc, hang * .05 * sc, pn * .012, seg=16))
                    if sc > 1.2:
                        fd = (F - K).normalized()
                        parts.append(ell_obj('lobe2', 'Body', K.lerp(F, .3), fd * .06, (kd - fd * fd.dot(kd)).normalized() * .04, fd.cross(kd).normalized() * .012, seg=12))
            join(parts, 'leg%d%s' % (i, sfx), A)

    path = os.path.join(OUT, 'm_' + k + '.gltf')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLTF_SEPARATE', export_apply=True, export_yup=True, export_materials='EXPORT', export_texcoords=False)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    print('exported', k, 'tris', tris)

if __name__ == '__main__':
    for k in (ONLY or list(SPEC.keys())):
        build(k)
