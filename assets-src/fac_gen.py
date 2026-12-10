# Facility model generator for 사마귀 마을.  Run:
#   <blender-python> -I assets-src/fac_gen.py -- <gltf_out_dir> [models_dir] [cafe library icecream nursery spa]
# Coordinates are three.js (y up). Origin = ground centre of the facility, same as buildFac() in index.html.
# Node prefixes drive the in-game build animation: found_* -> wall_*/pillar_* -> roof_* -> deco_*; 'door' pivots at its hinge.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fac_lib import *

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/fac_out'
MODELS = argv[1] if len(argv) > 1 and os.path.isdir(argv[1]) else None
ONLY = [a for a in argv[1:] if not os.path.isdir(a)]
PI = math.pi

def flowers(n, base, spread, cols=('Pink', 'Yellow', 'Petal'), r=.055, seed=0):
    """little round flower heads with a leaf under each"""
    for k in range(spread):
        c = cols[(k + seed) % len(cols)]; p = Vector(base) + V((k - (spread - 1) / 2) * r * 2.2, 0, 0)
        ell(n, 'Leaf', p + V(0, -.01, 0), (r * 1.3, r * .5, r * 1.1), seg=8, rings=4)
        ell(n, c, p + V(0, r * .6, 0), (r, r * .8, r), seg=8, rings=5)
        ell(n, 'Yellow' if c != 'Yellow' else 'Coral', p + V(0, r * 1.25, 0), r * .38, seg=6, rings=4)

def round_window(name, c, out, r=.2, mull=True, frame='WoodDark', lo=False, tilt=0.0):
    """porthole window facing direction `out` (three space, horizontal). pivot = window centre. lo = cheaper mesh"""
    n = Node(name, c)
    d = Vector(out).normalized(); yaw = math.atan2(d.x, d.z)
    M = T(c, (0, yaw, 0)) @ T((0, 0, 0), (-tilt, 0, 0))  # local +z = out
    ell(n, 'Glow', V(0, 0, 0), (r * .92, r * .92, .05), seg=10 if lo else 12, rings=4, M=M)
    torus(n, frame, V(0, 0, .03), r, .045, rot=(PI / 2, 0, 0), seg=12 if lo else 14, sides=4 if lo else 5, M=M)
    if mull:
        box(n, frame, V(0, 0, .05), (r * 1.8, .035, .03), bev=0 if lo else .01, M=M)
        box(n, frame, V(0, 0, .05), (.035, r * 1.8, .03), bev=0 if lo else .01, M=M)
    return n, M

def arched_door(D, DW, DH, y0, wall_node, frame_mat='Wood', door_mat='Wood', strap='WoodDark', depth=.42, frame_depth=.3,
                x0=0.0, porthole=True):
    """Arched doorway facing +z at plane z=D: dark vestibule + swept frame into wall_node; returns hinge (x, y0, D).
    Door node 'door' pivots on the -x jamb; rotation.y < 0 swings it outward (toward +z)."""
    n = wall_node
    prism(n, 'Inside', [(u + x0, v) for u, v in arch_pts(DW + .02, DH + .01, 8)], depth, c=(0, y0, D - depth / 2 - .02), bev=0)
    sweep_rect(n, frame_mat, [(u + x0, v) for u, v in arch_path(DW + .16, DH + .08, 8, y0=y0)], .16, frame_depth,
               M=T((0, 0, D - frame_depth / 2 + .1)), bev=.035)
    for sx in (-1, 1):
        for y in (.5, 1.1):
            ell(n, 'Metal', V(x0 + sx * (DW / 2 + .08), y0 + y - .05, D + .11), (.03, .03, .02), seg=8, rings=4)
    box(n, 'WoodDark', (x0, y0 + .005, D + .02), (DW + .28, .03, .34), bev=.012)
    hx = x0 - DW / 2
    d = Node('door', (hx, y0, D))
    prism(d, door_mat, [(u + DW / 2 - .01 + hx, v) for u, v in arch_pts(DW - .04, DH - .02, 8)], .07, c=(0, y0 + .01, D), bev=.022)
    for y in (.38, 1.15):
        box(d, strap, (hx + DW / 2 - .01, y0 + y - .05, D + .045), (DW - .1, .07, .03), bev=.012)
        for x in (.12, DW - .14): ell(d, 'Metal', V(hx + x, y0 + y - .05, D + .065), (.022, .022, .015), seg=6, rings=4)
    if porthole:
        ell(d, 'Glow', V(x0, y0 + DH - .33, D + .04), (.13, .13, .03), seg=12, rings=5)
        torus(d, strap, (x0, y0 + DH - .33, D + .045), .13, .025, rot=(PI / 2, 0, 0), seg=12, sides=4)
    ell(d, 'Yellow', V(hx + DW - .14, y0 + .77, D + .07), .045, seg=8, rings=5)
    return (hx, y0, D)

def sign_post(name, base, yaw, h=.9, r=.27, board='Cream', rim='Wood'):
    """round sign board on a post; returns (node, M) where M is the board frame (board centre at local (0,h+.1,.03))"""
    n = Node(name, base)
    M = T(base, (0, yaw, 0))
    box(n, 'WoodDark', V(0, h / 2, -.02), (.07, h, .07), bev=.02, M=M)
    prism(n, board, circle_pts(r, 16), .05, c=(0, h + .1, .03), bev=0, M=M)
    torus(n, rim, (0, h + .1, .03), r, .035, rot=(PI / 2, 0, 0), seg=16, sides=5, M=M)
    return n, M

# =====================================================================================  CAFE
def build_cafe():
    """버섯 카페: giant red-cap mushroom, door at +z (0,0,1.0). Terrace table T=(1.9,.9) with 3 stools at r=.85."""
    clear()
    # ---- foundation: stone plinth flush with the ground + stepping stones to the door
    n = Node('found_base')
    lathe(n, 'Stone', [(0, 0), (1.18, 0), (1.24, .03), (1.17, .06), (0, .06)], seg=24, sharp=(3,))
    for k, (x, z, s) in enumerate([(.05, 1.42, .23), (-.08, 1.85, .2), (.1, 2.25, .18), (1.15, 1.3, .17)]):
        ell(n, 'Stone', V(x, .0, z), (s, .045, s * .8), rot=(0, k * .7, 0), seg=8, rings=4)
    # ---- walls: the mushroom stem (slightly wobbly) + arched door porch
    n = Node('wall_stem')
    stem = [(0, .05), (.95, .05), (.96, .13), (.9, .36), (.86, .9), (.84, 1.5), (.82, 2.15), (0, 2.15)]
    lathe(n, 'Cream', stem, seg=24, rfun=lambda i, a, r, y: (r * (1 + .015 * math.sin(3 * a + y * 2)), y))
    D, DW, DH = 1.0, .9, 1.7          # door plane z, opening width, opening height (top of arch)
    prism(n, 'Inside', arch_pts(DW + .02, DH + .01, 8), .42, c=(0, .05, D - .23), bev=0)
    sweep_rect(n, 'Wood', arch_path(DW + .16, DH + .08, 8, y0=.05), .16, .3, M=T((0, 0, D - .05)), bev=.035)
    for s in (-1, 1):  # bolts on the frame, toy style
        for y in (.5, 1.1):
            ell(n, 'Metal', V(s * (DW / 2 + .08), y, D + .11), (.03, .03, .02), seg=8, rings=4)
    box(n, 'WoodDark', (0, .055, D + .02), (DW + .28, .03, .34), bev=.012)  # threshold board (flush, 3cm)
    # ---- door (pivot = hinge on the -x jamb, swings around y; rotation.y<0 opens outward)
    hx = -DW / 2
    n = Node('door', (hx, .05, D))
    prism(n, 'Wood', [(u + DW / 2 - .01, v) for u, v in arch_pts(DW - .04, DH - .02, 8)], .07, c=(hx, .06, D), bev=.022)
    for y in (.38, 1.15):
        box(n, 'WoodDark', (hx + DW / 2 - .01, y, D + .045), (DW - .1, .07, .03), bev=.012)
        for x in (.12, DW - .14): ell(n, 'Metal', V(hx + x, y, D + .065), (.022, .022, .015), seg=6, rings=4)
    ell(n, 'Glow', V(0, 1.42, D + .04), (.13, .13, .03), seg=12, rings=5)
    torus(n, 'WoodDark', (0, 1.42, D + .045), .13, .025, rot=(PI / 2, 0, 0), seg=12, sides=4)
    ell(n, 'Yellow', V(hx + DW - .14, .82, D + .07), .045, seg=8, rings=5)
    # ---- windows (portholes on the stem) + flower boxes under them
    for k, phi in enumerate((-.95, .95)):
        rr = .9; c = V(math.sin(phi) * rr, 1.12, math.cos(phi) * rr); out = V(math.sin(phi), 0, math.cos(phi))
        round_window('win_%d' % (k + 1), c, out, r=.2)
        n = Node('deco_flowerbox%d' % (k + 1), c - V(0, .3, 0))
        M = T(c + out * .1 - V(0, .33, 0), (0, math.atan2(out.x, out.z), 0))
        box(n, 'Wood', V(0, 0, 0), (.46, .12, .17), bev=.02, M=M)
        for i in range(4):
            col = ('Pink', 'Yellow', 'Petal', 'Pink')[i]; x = -.16 + i * .107
            ell(n, 'Leaf', V(x, .08, 0), (.06, .04, .06), seg=6, rings=3, M=M)
            ell(n, col, V(x, .12, 0), (.045, .035, .045), seg=6, rings=3, M=M)
    # ---- roof: red cap with cream gills underneath, white dots, little chimney
    cap = [(0, 2.12), (.8, 2.12), (1.3, 2.03), (1.62, 1.96), (1.78, 1.97), (1.86, 2.1), (1.78, 2.42), (1.52, 2.8),
           (1.08, 3.08), (.55, 3.22), (0, 3.26)]
    n = Node('roof_cap', (0, 2.0, 0))
    def capwob(i, a, r, y):
        if i in (1, 2, 3): return r, y + .025 * math.cos(20 * a)          # gill ridges
        return r * (1 + .018 * math.sin(5 * a + 1)), y
    lathe(n, 'CapRed', cap, seg=40, bands=[0, 0, 0, 1, 1, 1, 1, 1, 1, 1], mats=['Gill', 'CapRed'], sharp=(3,), rfun=capwob)
    n = Node('roof_dots', (0, 2.6, 0))
    outer = cap[4:]
    for k, (a, rr, s) in enumerate([(.3, .55, .26), (1.5, .95, .22), (2.6, .5, .2), (3.5, 1.15, .27), (4.4, .85, .2),
                                    (5.4, 1.3, .22), (.9, 1.45, .2), (2.1, 1.5, .18), (3.0, 1.62, .16), (5.9, .3, .17), (4.9, 1.65, .15)]):
        y = prof_y(outer, rr); y2 = prof_y(outer, rr + .02); slope = math.atan2(y - y2, .02)
        c = V(math.cos(a) * rr, y - .01, math.sin(a) * rr)
        ell(n, 'Dot', V(0, 0, 0), (s, .035, s * .85), seg=9, rings=4, M=T(c, (0, -a, 0)) @ T((0, 0, 0), (0, 0, -slope)))
    n = Node('roof_chimney', (-.75, 2.9, -.55))
    cyl(n, 'Stone', (-.75, 2.8, -.55), (-.75, 3.55, -.55), .13, seg=10, bev=.03)
    torus(n, 'StoneDark', (-.75, 3.53, -.55), .14, .04, seg=12, sides=5)
    # ---- deco: standing sign with a steaming-cup icon, hanging lantern, terrace furniture, baby mushrooms
    n = Node('deco_sign', (.88, 0, 1.3))
    M = T((.88, 0, 1.3), (0, .35, 0))
    box(n, 'WoodDark', V(0, .45, -.02), (.07, .9, .07), bev=.02, M=M)
    prism(n, 'Cream', circle_pts(.27, 16), .05, c=(0, 1.0, .03), bev=0, M=M)
    torus(n, 'Wood', (0, 1.0, .03), .27, .035, rot=(PI / 2, 0, 0), seg=16, sides=5, M=M)
    cup = [(-.11, -.1), (.11, -.1), (.13, .07), (-.13, .07)]
    prism(n, 'Pink', cup, .03, c=(0, .97, .075), bev=.008, M=M)
    torus(n, 'Pink', (.135, .97, .075), .05, .015, rot=(PI / 2, 0, 0), seg=10, sides=4, M=M)
    for k, x in enumerate((-.05, .04)):
        tube(n, 'Petal', [V(x, 1.06, .08), V(x + .03, 1.1, .08), V(x - .01, 1.15, .08), V(x + .02, 1.19, .08)], .012, .008, sides=4, res=2, M=M)
    n = Node('deco_lantern', (-.82, 2.02, 1.12))
    tube(n, 'WoodDark', [V(-.82, 2.06, 1.12), V(-.82, 1.72, 1.12)], .012, sides=5, res=1)
    cyl(n, 'WoodDark', (-.82, 1.72, 1.12), (-.82, 1.62, 1.12), .03, .09, seg=10, bev=.0)
    ell(n, 'Glow', V(-.82, 1.52, 1.12), (.08, .1, .08), seg=10, rings=6)
    cyl(n, 'WoodDark', (-.82, 1.43, 1.12), (-.82, 1.4, 1.12), .07, seg=10, bev=.01)
    n = Node('deco_terrace', (1.9, 0, .9))
    TX, TZ = 1.9, .9
    lathe(n, 'Cream', [(0, 0), (.17, 0), (.1, .06), (.09, .45), (0, .45)], seg=10, c=(TX, 0, TZ))
    lathe(n, 'WoodLight', [(0, .44), (.36, .45), (.43, .5), (.42, .55), (0, .56)], seg=18, c=(TX, 0, TZ), sharp=(2,))
    lathe(n, 'CreamLight', [(0, .56), (.055, .56), (.065, .66), (0, .655)], seg=12, c=(TX + .12, 0, TZ - .05))
    torus(n, 'CreamLight', (TX + .19, .61, TZ - .05), .03, .01, rot=(PI / 2, 0, 0), seg=8, sides=4)
    lathe(n, 'Petal', [(0, .56), (.12, .56), (.13, .575), (0, .575)], seg=14, c=(TX - .12, 0, TZ + .08))
    ell(n, 'Cone', V(TX - .12, .595, TZ + .08), (.06, .022, .06), seg=10, rings=4)
    for a in (0, 2.1, 4.2):
        x, z = TX + math.cos(a) * .85, TZ + math.sin(a) * .85
        lathe(n, 'Cream', [(0, 0), (.1, 0), (.07, .05), (.065, .3), (0, .3)], seg=8, c=(x, 0, z))
        lathe(n, 'Coral', [(0, .29), (.17, .29), (.22, .33), (.18, .38), (0, .39)], seg=12, c=(x, 0, z), sharp=(2,))
    n = Node('deco_mushrooms', (-1.05, 0, -.3))
    for x, z, h, s in ((-1.12, -.25, .28, .12), (-1.22, .12, .18, .08)):
        cyl(n, 'Cream', (x, 0, z), (x, h, z), s * .45, seg=6, bev=.0)
        ell(n, 'CapRed', V(x, h, z), (s, s * .6, s), seg=10, rings=4)
        ell(n, 'Dot', V(x + s * .3, h + s * .5, z), s * .2, seg=6, rings=3)
    return dict(hinge=(hx, .05, D), along=(1, 0, 0), width=DW, normal=(0, 0, 1)), dict(cx=0, cz=D + .08, fy=0)


# =====================================================================================  LIBRARY
def build_library():
    """솔방울 도서관: pinecone tower on a plank stump. door +z (0,0,1.08). bench x1.4..2.6 z.3 (seat .42), shelf (2.1,-1.1)."""
    clear()
    n = Node('found_base')
    lathe(n, 'Stone', [(0, 0), (1.32, 0), (1.38, .03), (1.3, .06), (0, .06)], seg=20, sharp=(3,))
    for k, (x, z, s) in enumerate([(.0, 1.5, .22), (.12, 1.92, .19), (-.06, 2.3, .17), (1.35, .95, .16), (2.1, -.65, .22)]):
        ell(n, 'Stone', V(x, 0, z), (s, .045, s * .8), rot=(0, k * .8, 0), seg=8, rings=4)
    # ---- wall: plank stump (vertical grooves) with a dark band, door, two portholes
    n = Node('wall_base')
    def planks(i, a, r, y):
        j = round(a / (2 * PI) * 30) % 3
        return (r - .02 if j == 0 else r), y
    lathe(n, 'WoodLight', [(0, .06), (1.0, .06), (1.0, 2.15), (0, 2.15)], seg=30, rfun=planks)
    torus(n, 'WoodDark', (0, 2.0, 0), 1.0, .05, seg=24, sides=5)
    hinge = arched_door(1.08, .92, 1.7, .06, n)
    for k, phi in enumerate((-1.05, 1.05)):
        c = V(math.sin(phi) * 1.0, 1.12, math.cos(phi) * 1.0)
        round_window('win_%d' % (k + 1), c, V(math.sin(phi), 0, math.cos(phi)), r=.19, lo=True)
    # ---- the pinecone: core + scalloped scale tiers (lower tiers = wall phase, upper = roof phase)
    n = Node('wall_cone', (0, 2.1, 0))
    core = [(0, 1.95), (1.05, 1.95), (1.18, 2.4), (1.12, 3.0), (.88, 3.55), (.55, 4.0), (.22, 4.3), (0, 4.34)]
    lathe(n, 'Scale', core, seg=20)
    def rcore(y):
        for (r0, y0), (r1, y1) in zip(core[1:], core[2:]):
            if y0 <= y <= y1: return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
        return .2
    tiers = [(1.9, 1.46, 11), (2.32, 1.5, 11), (2.74, 1.38, 10), (3.14, 1.15, 8), (3.52, .86, 6), (3.86, .55, 4)]
    for k, (yl, ro, N) in enumerate(tiers):
        nn = Node(('wall_scales%d' if k < 2 else 'roof_scales%d') % (k + 1), (0, yl, 0))
        ri0, ri1 = rcore(yl + .12) - .08, rcore(min(4.25, yl + .62)) - .1
        prof = [(ri0, yl + .12), (ro - .05, yl), (ro + .02, yl + .08), ((ro + ri1) / 2 + .1, yl + .4), (ri1, yl + .62)]
        ph = PI / N if k % 2 else 0
        def scal(i, a, r, y, N=N, ph=ph):
            lob = 1 - abs(math.sin(N * (a - ph) / 2))          # 1 at a scale's centre, 0 at the seam (V-shaped tip)
            if i in (1, 2): return r + .07 * lob, y - .2 * lob
            if i == 3: return r + .04 * lob - .04 * (1 - lob), y - .06 * lob
            return r, y
        def seam(i, a, mi, N=N, ph=ph):                         # dark seam between neighbouring scales
            return 0 if (i in (1, 2) and abs(math.sin(N * (a - ph) / 2)) > .8) else mi
        lathe(nn, 'Scale', prof, seg=4 * N, bands=[0, 1, 1, 0], mats=['Scale', 'ScaleTip'],
              rfun=scal, phase=ph, cap=False, sharp=(2,), fmat=seam)
    n = Node('roof_top', (0, 4.3, 0))
    lathe(n, 'ScaleTip', [(0, 4.1), (.3, 4.1), (.26, 4.3), (.12, 4.45), (0, 4.48)], seg=10)
    cyl(n, 'WoodDark', (0, 4.4, 0), (.05, 4.72, .02), .05, .035, seg=8, bev=0)
    for s, a in ((1, .5), (-1, 2.6)):
        ell(n, 'Leaf', V(.05 + s * .16, 4.7, .02), (.18, .03, .08), rot=(0, a, s * .35), seg=8, rings=4)
    # dormer windows peeking out of the cone
    for k, (phi, y, rr) in enumerate(((-.55, 2.62, 1.36), (2.3, 3.03, 1.24))):
        c = V(math.sin(phi) * rr, y, math.cos(phi) * rr)
        round_window('win_%d' % (k + 3), c, V(math.sin(phi), 0, math.cos(phi)), r=.15, lo=True, tilt=.25)
    # ---- deco: bench (readers face +z), bookshelf with a scale roof, book sign, lamp post
    n = Node('deco_bench', (2.0, 0, .3))
    box(n, 'Wood', (2.0, .38, .3), (1.42, .08, .42), bev=.03)
    for x in (1.45, 2.55):
        box(n, 'WoodDark', (x, .17, .3), (.1, .34, .34), bev=.025)
    for x in (1.5, 2.5): box(n, 'WoodDark', (x, .55, .1), (.06, .5, .06), bev=.02)
    box(n, 'Wood', (2.0, .74, .1), (1.3, .14, .05), bev=.02)
    n = Node('deco_shelf', (2.1, 0, -1.1))
    SX, SZ = 2.1, -1.1
    box(n, 'Wood', (SX, .55, SZ - .13), (.92, 1.1, .05), bev=.015)
    for x in (-.45, .45): box(n, 'Wood', (SX + x, .55, SZ), (.06, 1.1, .32), bev=.02)
    for y in (.06, .42, .78): box(n, 'WoodDark', (SX, y, SZ), (.9, .05, .3), bev=.012)
    cols = ['BookR', 'BookB', 'BookY', 'BookG', 'BookP', 'BookR', 'BookY', 'BookB', 'BookG', 'BookP', 'BookB', 'BookR']
    x = -.38
    for k, cn in enumerate(cols):
        row = k // 6; h = (.26, .3, .22, .28, .24, .3)[k % 6]; w = (.09, .1, .08, .11, .09, .1)[k % 6]
        if k % 6 == 0: x = -.38
        lean = .18 if k in (5, 10) else 0
        box(n, cn, (SX + x + w / 2, .085 + row * .36 + h / 2, SZ + .02), (w, h, .22), rot=(0, 0, -lean), bev=.015 if k % 2 else 0)
        x += w + .02
    prism(n, 'ScaleTip', [(-.62, 0), (.62, 0), (0, .3)], .5, c=(SX, 1.1, SZ - .02), bev=.03)
    n, M = sign_post('deco_sign', (-.98, 0, 1.38), .3)
    prism(n, 'Petal', [(-.02, -.1), (-.02, .06), (-.08, .1), (-.18, .1), (-.2, -.05), (-.1, -.1)], .03, c=(0, 1.0, .075), bev=0, M=M)
    prism(n, 'Petal', [(.02, -.1), (.1, -.1), (.2, -.05), (.18, .1), (.08, .1), (.02, .06)], .03, c=(0, 1.0, .075), bev=0, M=M)
    prism(n, 'BookB', [(-.22, -.13), (.22, -.13), (.22, -.09), (0, -.12), (-.22, -.09)], .03, c=(0, 1.0, .07), bev=0, M=M)
    box(n, 'BookR', (0, 1.06, .08), (.03, .17, .02), bev=0, M=M)
    n = Node('deco_lamp', (1.02, 0, 1.0))
    cyl(n, 'WoodDark', (1.02, 0, 1.0), (1.02, 1.45, 1.0), .04, seg=8, bev=0)
    cyl(n, 'WoodDark', (1.02, 0, 1.0), (1.02, .1, 1.0), .1, .08, seg=10, bev=.02)
    ell(n, 'Glow', V(1.02, 1.56, 1.0), (.11, .13, .11), seg=10, rings=5)
    lathe(n, 'ScaleTip', [(0, 1.66), (.17, 1.66), (.05, 1.82), (0, 1.84)], seg=10)
    return dict(hinge=hinge, along=(1, 0, 0), width=.92, normal=(0, 0, 1)), dict(cx=0, cz=1.16, fy=0)

# =====================================================================================  ICE CREAM STALL
def build_icecream():
    """이슬 아이스크림 가게: front = +x (buyers at (1.15,+-.45)), clerk inside at (-.85,0).
    Clerk room is entered by a full-height side door on +z between the back post and the counter."""
    clear()
    yr = lambda x: 1.98 + (.8 - x) * .1333          # roof underside height (slopes down toward the front)
    n = Node('found_deck')
    for k in range(5):
        box(n, 'Wood' if k % 2 else 'WoodLight', (-.33, .025, -.8 + k * .4), (2.04, .05, .39), bev=.015)
    # ---- counter (front panel stripes + ice-cream badge)
    n = Node('wall_counter', (.12, 0, 0))
    box(n, 'Wall', (.125, .05 + .365, 0), (.75, .73, 1.7), bev=.03)
    box(n, 'WoodLight', (.15, .815, 0), (.92, .07, 1.84), bev=.025)
    for k, z in enumerate((-.68, -.34, .34, .68)):
        box(n, 'Mint' if k % 2 == 0 else 'CreamLight', (.51, .44, z), (.04, .64, .3), bev=.012)
    Mb = T((.54, .45, 0), (0, PI / 2, 0))
    prism(n, 'Pink', circle_pts(.25, 16), .05, bev=.0, M=Mb)
    torus(n, 'CreamLight', (0, 0, 0), .25, .03, rot=(PI / 2, 0, 0), seg=16, sides=4, M=Mb)
    prism(n, 'Cone', [(-.09, .0), (.09, .0), (0, -.17)], .03, c=(0, 0, .04), bev=0, M=Mb)
    prism(n, 'Scoop3', circle_pts(.1, 12, 0, .06), .03, c=(0, 0, .045), bev=0, M=Mb)
    ell(n, 'Cherry', V(0, .18, .06), .035, seg=6, rings=4, M=Mb)
    # low side wall on -z, back wall with shelf + window, side door frame on +z
    n = Node('wall_room', (-.75, 0, 0))
    box(n, 'Wall', (-.77, .45, -.9), (.98, .8, .06), bev=.02)
    box(n, 'Mint', (-.77, .87, -.9), (1.02, .05, .1), bev=.015)
    box(n, 'Wall', (-1.3, .05 + 1.07, 0), (.06, 2.14, 1.84), bev=.02)
    box(n, 'Mint', (-1.3, .3, 0), (.08, .5, 1.86), bev=.02)
    box(n, 'Wood', (-.29, .05 + .87, .92), (.08, 1.74, .1), bev=.02)          # front jamb
    box(n, 'WoodDark', (-.77, 1.76, .92), (1.0, .08, .12), bev=.02)          # lintel at 1.72
    # ---- pillars: candy-striped posts
    for k, (x, z) in enumerate(((.6, -.92), (.6, .92), (-1.25, -.92), (-1.25, .92))):
        n = Node('pillar_%d' % (k + 1), (x, 0, z))
        top = yr(x) - .01; ys = [.05 + (top - .05) * t / 8 for t in range(9)]
        prof = [(0, .05)] + [(.055, y) for y in ys] + [(0, top)]
        lathe(n, 'Awning2', prof, seg=8, c=(x, 0, z), bands=[0] + [k2 % 2 for k2 in range(8)] + [0], mats=['Awning2', 'Awning1'])
        ell(n, 'Awning1', V(x, top - .02, z), .075, seg=8, rings=4)
    # ---- roof: striped awning strips + scalloped valance
    ang = math.atan(.1333)
    n = Node('roof_awning', (-.33, yr(-.33), 0))
    for k in range(7):
        z = -.9 + k * .3
        box(n, 'Awning1' if k % 2 == 0 else 'Awning2', (-.33, yr(-.33) + .03, z), (2.3, .06, .3), rot=(0, 0, -ang), bev=.02)
        half = [(.15 * math.cos(PI * t / 6), -.15 * math.sin(PI * t / 6)) for t in range(7)]
        prism(n, 'Awning1' if k % 2 == 0 else 'Awning2', half, .03, c=(.82, yr(.82) + .02, z), rot=(0, PI / 2, 0), bev=0)
        prism(n, 'Awning1' if k % 2 == 0 else 'Awning2', half, .03, c=(-1.48, yr(-1.48) + .02, z), rot=(0, PI / 2, 0), bev=0)
    # ---- door (full height, hinge on the back post)
    DW, hx, D = .84, -1.19, .92
    d = Node('door', (hx, .05, D))
    box(d, 'Mint', (hx + DW / 2, .05 + .83, D), (DW - .02, 1.64, .06), bev=.03)
    for y in (.45, 1.15):
        box(d, 'CreamLight', (hx + DW / 2, y, D + .035), (DW - .22, .5 if y < 1 else .3, .02), bev=.01)
    ell(d, 'Glow', V(hx + DW / 2, 1.4, D + .04), (.11, .11, .025), seg=10, rings=4)
    torus(d, 'WoodDark', (hx + DW / 2, 1.4, D + .045), .11, .022, rot=(PI / 2, 0, 0), seg=12, sides=4)
    ell(d, 'Yellow', V(hx + DW - .1, .85, D + .05), .04, seg=8, rings=4)
    # ---- window in the back wall (faces -x)
    round_window('win_back', V(-1.34, 1.55, 0), V(-1, 0, 0), r=.18, lo=True)
    # ---- deco: giant cone sign on the roof, tubs on the counter, wheels, lanterns, cone shelf
    n = Node('deco_sign', (-.35, yr(-.35), 0))
    SX = -.35
    cyl(n, 'WoodDark', (SX, yr(SX), 0), (SX, 2.45, 0), .05, seg=8, bev=0)
    cone = [(0, 2.4)] + [(.09 + .36 * t / 5, 2.58 + .18 * t) for t in range(6)] + [(.47, 3.34), (0, 3.34)]
    lathe(n, 'Cone', cone, seg=16, mats=['Cone', 'ConeDark'], fmat=lambda i, a, mi: (i + int(a / (2 * PI) * 16)) % 2 if 0 < i < 6 else 0)
    def drip(i, a, r, y):
        if i in (1, 2): return r * (1 + .03 * math.sin(3 * a)), y - .09 * max(0, math.sin(5 * a)) ** 2
        return r, y
    lathe(n, 'Scoop1', [(0, 3.28), (.42, 3.28), (.53, 3.35), (.54, 3.46), (.45, 3.64), (.26, 3.76), (0, 3.79)], seg=20, rfun=drip)
    lathe(n, 'Scoop2', [(0, 3.7), (.32, 3.7), (.41, 3.76), (.42, 3.86), (.34, 4.02), (.18, 4.11), (0, 4.13)], seg=18, rfun=drip, phase=.4)
    ell(n, 'Cherry', V(SX + .03, 4.2, 0), .1, seg=10, rings=6)
    tube(n, 'LeafDark', [V(SX + .03, 4.27, 0), V(SX + .06, 4.38, .02), V(SX + .12, 4.44, .03)], .015, .01, sides=4, res=3)
    n = Node('deco_tubs', (.15, .85, 0))
    for z, c in ((-.5, 'Scoop1'), (0, 'Scoop3'), (.5, 'Scoop2')):
        lathe(n, 'Metal', [(0, .85), (.12, .85), (.15, .97), (0, .97)], seg=12, c=(.18, 0, z))
        ell(n, c, V(.18, .98, z), (.13, .09, .13), seg=10, rings=5)
        ell(n, c, V(.2, 1.07, z + .02), .07, seg=8, rings=4)
    n = Node('deco_wheels', (.05, .3, 0))
    for s in (-1, 1):
        M = T((.05, .3, s * .99))
        torus(n, 'Awning1', (0, 0, 0), .27, .045, rot=(PI / 2, 0, 0), seg=16, sides=5, M=M)
        for a in (0, PI / 3, 2 * PI / 3):
            box(n, 'CreamLight', (0, 0, 0), (.5, .04, .03), rot=(0, 0, a), bev=0, M=M)
        ell(n, 'Yellow', V(0, 0, 0), (.07, .07, .05), seg=8, rings=4, M=M)
        cyl(n, 'WoodDark', (.05, .3, s * .85), (.05, .3, s * .98), .03, seg=6, bev=0)
    n = Node('deco_lanterns', (.72, 1.8, 0))
    for z in (-.6, .6):
        tube(n, 'WoodDark', [V(.72, yr(.72) + .02, z), V(.72, 1.78, z)], .01, sides=4, res=1)
        ell(n, 'Glow', V(.72, 1.7, z), (.07, .09, .07), seg=8, rings=5)
        lathe(n, 'Awning1', [(0, 1.76), (.09, 1.76), (0, 1.83)], seg=8, c=(.72, 0, z))
    n = Node('deco_shelf', (-1.2, 1.1, 0))
    box(n, 'WoodDark', (-1.18, 1.1, 0), (.2, .04, 1.2), bev=.01)
    for z in (-.45, -.15, .15, .45):
        lathe(n, 'Cone', [(0, 1.12), (.06, 1.3), (0, 1.31)], seg=8, c=(-1.18, 0, z))
    return dict(hinge=(hx, .05, D), along=(1, 0, 0), width=DW, normal=(0, 0, 1)), dict(cx=-.77, cz=1.0, fy=90)

# =====================================================================================  NURSERY
def build_nursery():
    """꼬마 유치원: room x-1.6..-.4 (door on +z wall at x=-1.0), gable roof x-1.85..0.92 covering an open veranda where the
    kid stools sit ((.3,+-.7), (-.1,0), seat .16). Teacher stands at (1.25,0) facing the easel chalkboard at x=1.6."""
    clear()
    n = Node('found_floor')
    box(n, 'WoodLight', (-.38, .025, 0), (2.56, .05, 2.04), bev=.02)
    for k in range(5): box(n, 'Wood', (-.38, .052, -.8 + k * .4), (2.5, .006, .02), bev=0)
    for x, z, s_ in ((1.25, .1, .2), (1.0, .7, .17), (1.45, -.6, .16)):
        ell(n, 'Stone', V(x, 0, z), (s_, .04, s_ * .8), seg=8, rings=4)
    # ---- room walls (door opening in the +z wall), gable triangles
    n = Node('wall_room', (-1.0, 0, 0))
    X0, X1, Z, H = -1.6, -.4, .85, 1.9
    box(n, 'Wall', (X0 + .05, .05 + H / 2, 0), (.1, H, 1.8), bev=.02)       # back
    box(n, 'Wall', (X1 - .05, .05 + H / 2, 0), (.1, H, 1.8), bev=.02)       # front (faces veranda)
    box(n, 'Wall', ((X0 + X1) / 2, .05 + H / 2, -Z), (1.2, H, .1), bev=.02) # -z side
    DX, DW, DH = -1.0, .9, 1.68
    box(n, 'Wall', ((X0 + DX - DW / 2) / 2, .05 + H / 2, Z), (DX - DW / 2 - X0, H, .1), bev=.02)
    box(n, 'Wall', ((X1 + DX + DW / 2) / 2, .05 + H / 2, Z), (X1 - DX - DW / 2, H, .1), bev=.02)
    box(n, 'Wall', (DX, .05 + DH + (H - DH) / 2, Z), (DW, H - DH, .1), bev=.01)
    box(n, 'Inside', (DX, .05 + DH / 2, Z - .2), (DW, DH, .3), bev=0)
    for sx in (-1, 1): box(n, 'Wood', (DX + sx * (DW / 2 + .05), .05 + DH / 2 + .04, Z + .04), (.1, DH + .08, .12), bev=.025)
    box(n, 'Wood', (DX, .05 + DH + .06, Z + .04), (DW + .2, .1, .14), bev=.025)
    box(n, 'WoodDark', (DX, .056, Z + .06), (DW + .2, .024, .26), bev=.01)
    for x in (X0 + .05, X1 - .05):
        prism(n, 'Wall', [(-.9, 0), (.9, 0), (0, 1.0)], .1, c=(x, H + .04, 0), rot=(0, PI / 2, 0), bev=.01)
    box(n, 'Pink', (-1.0, .2, -Z - .055), (1.2, .3, .02), bev=0)                  # skirting stripe outside
    box(n, 'Pink', (X0 - .055, .2, 0), (.02, .3, 1.8), bev=0)
    # ---- veranda pillars + front beam with open gable
    for k, z in enumerate((-.95, .95)):
        n = Node('pillar_%d' % (k + 1), (.78, 0, z))
        cyl(n, 'WoodLight', (.78, .05, z), (.78, 1.92, z), .07, seg=10, bev=.02)
        cyl(n, 'Pink', (.78, .05, z), (.78, .2, z), .1, seg=10, bev=.02)
    n = Node('pillar_beam', (.78, 1.95, 0))
    box(n, 'Wood', (.78, 1.98, 0), (.14, .16, 2.12), bev=.03)
    prism(n, 'Wall', [(-.95, 0), (.95, 0), (0, .9)], .08, c=(.8, 2.05, 0), rot=(0, PI / 2, 0), bev=.01)
    # ---- roof: two pink slabs with shingle rolls, yellow ridge with finials
    L, RX0, RX1 = 1.82, -1.88, .95
    for side, nm in ((1, 'roof_right'), (-1, 'roof_left')):
        n = Node(nm, (-.46, 3.05, 0))
        d = V(0, -.7071, side * .7071); cx = (RX0 + RX1) / 2
        c = V(cx, 3.05, 0) + d * (L / 2)
        box(n, 'Roof', c, (RX1 - RX0, .1, L), rot=(side * PI / 4, 0, 0), bev=.04)
        for t in (.3, .6, .9):
            p = V(0, 3.05, 0) + d * (L * t) + V(0, .7071, side * .7071) * .045
            cyl(n, 'RoofDark', (RX0 + .02, p.y, p.z), (RX1 - .02, p.y, p.z), .06, seg=8, bev=0)
    n = Node('roof_ridge', (-.46, 3.1, 0))
    cyl(n, 'Yellow', (RX0 - .02, 3.1, 0), (RX1 + .02, 3.1, 0), .08, seg=10, bev=.02)
    for x in (RX0 - .05, RX1 + .05): ell(n, 'Yellow', V(x, 3.12, 0), .13, seg=10, rings=6)
    cyl(n, 'StoneDark', (-1.2, 2.6, -.45), (-1.2, 3.45, -.45), .1, seg=8, bev=.02)        # little chimney
    cyl(n, 'Stone', (-1.2, 3.4, -.45), (-1.2, 3.5, -.45), .13, seg=8, bev=.02)
    # ---- door (hinge at x=-1.45, z=.9)
    hx, D = DX - DW / 2, Z + .05
    d = Node('door', (hx, .05, D))
    box(d, 'Sky', (hx + DW / 2, .05 + DH / 2, D), (DW - .03, DH - .02, .06), bev=.04)
    box(d, 'CreamLight', (hx + DW / 2, .45, D + .035), (DW - .25, .45, .02), bev=.01)
    ell(d, 'Glow', V(hx + DW / 2, 1.3, D + .04), (.16, .16, .025), seg=12, rings=4)
    torus(d, 'WoodDark', (hx + DW / 2, 1.3, D + .045), .16, .025, rot=(PI / 2, 0, 0), seg=12, sides=4)
    ell(d, 'Yellow', V(hx + DW - .12, .85, D + .05), .045, seg=8, rings=4)
    # ---- windows
    round_window('win_front', V(X1 + .02, 1.2, 0), V(1, 0, 0), r=.3, lo=True)
    round_window('win_side', V(-1.0, 1.15, -Z - .02), V(0, 0, -1), r=.22, lo=True)
    # ---- deco: kid stools, chalkboard easel, sign with flower icon, bunting, toy blocks, flower box
    n = Node('deco_stools', (.17, 0, 0))
    for (x, z), c in zip(((.3, -.7), (.3, .7), (-.1, 0)), ('Red', 'Blue', 'Yellow')):
        lathe(n, c, [(0, .05), (.15, .05), (.18, .1), (.15, .16), (0, .165)], seg=12, c=(x, 0, z))
    n = Node('deco_board', (1.6, 0, 0))
    for z in (-.5, .5):
        box(n, 'Wood', (1.62, .55, z), (.06, 1.1, .06), rot=(0, 0, -.12), bev=.015)
        box(n, 'Wood', (1.86, .45, z * .9), (.05, .9, .05), rot=(0, 0, .28), bev=.015)
    box(n, 'Wood', (1.64, .66, 0), (.08, .76, 1.16), rot=(0, 0, -.12), bev=.025)
    box(n, 'Board', (1.6, .66, 0), (.04, .66, 1.04), rot=(0, 0, -.12), bev=.01)
    Mb = T((1.575, .66, 0), (0, 0, -.12)) @ T((0, 0, 0), (0, -PI / 2, 0))
    torus(n, 'Yellow', (-.28, .12, 0), .09, .015, rot=(PI / 2, 0, 0), seg=10, sides=3, M=Mb)
    prism(n, 'Chalk', star_pts(.1, .045), .01, c=(.25, .1, 0), bev=0, M=Mb)
    prism(n, 'Pink', circle_pts(.05, 8, 0, -.1), .01, c=(-.02, 0, 0), bev=0, M=Mb)
    for a in range(5):
        prism(n, 'Chalk', circle_pts(.035, 6, -.02 + .08 * math.cos(a * 1.2566), -.1 + .08 * math.sin(a * 1.2566)), .01, bev=0, M=Mb)
    box(n, 'Wood', (1.58, .3, 0), (.12, .04, 1.0), bev=.01)
    n = Node('deco_sign', (.86, 2.35, 0))
    Ms = T((.86, 2.33, 0), (0, PI / 2, 0))
    prism(n, 'CreamLight', circle_pts(.25, 16), .05, bev=0, M=Ms)
    torus(n, 'Pink', (0, 0, 0), .25, .035, rot=(PI / 2, 0, 0), seg=16, sides=4, M=Ms)
    for a in range(5):
        aa = a * 2 * PI / 5 + PI / 2
        ell(n, 'PinkLight' if a % 2 else 'Lilac', V(.1 * math.cos(aa), .1 * math.sin(aa), .04), (.07, .07, .02), seg=8, rings=3, M=Ms)
    ell(n, 'Yellow', V(0, 0, .05), (.06, .06, .025), seg=8, rings=3, M=Ms)
    n = Node('deco_bunting', (.86, 1.82, 0))
    pts = [V(.87, 1.92, -1.0 + 2.0 * t / 8) + V(0, -.12 * math.sin(PI * t / 8), 0) for t in range(9)]
    tube(n, 'WoodDark', pts, .008, sides=3, res=1)
    for k in range(8):
        p = (pts[k] + pts[k + 1]) / 2
        prism(n, ('Red', 'Yellow', 'Sky', 'Mint')[k % 4], [(-.09, 0), (.09, 0), (0, -.17)], .015, c=(p.x + .01, p.y + .005, p.z), rot=(0, PI / 2, 0), bev=0)
    n = Node('deco_toys', (.55, 0, -.15))
    for (x, y, z, c, r) in ((.5, .1, -.2, 'Red', .1), (.62, .1, -.05, 'Sky', -.3), (.55, .26, -.12, 'Yellow', .4)):
        box(n, c, (x, y, z), (.15, .15, .15), rot=(0, r, 0), bev=.03)
    ell(n, 'Mint', V(-.35, .17, -.62), .12, seg=10, rings=6)
    n = Node('deco_flowerbox', (-1.0, .8, -1.0))
    box(n, 'Wood', (-1.0, .82, -Z - .13), (.6, .13, .16), bev=.02)
    for i in range(5):
        x = -1.24 + i * .12
        ell(n, 'Leaf', V(x, .9, -Z - .13), (.06, .04, .06), seg=6, rings=3)
        ell(n, ('Pink', 'Yellow', 'Petal', 'Lilac', 'Pink')[i], V(x, .94, -Z - .13), (.045, .035, .045), seg=6, rings=3)
    return dict(hinge=(hx, .05, D), along=(1, 0, 0), width=DW, normal=(0, 0, 1)), dict(cx=DX, cz=D + .1, fy=0)

# =====================================================================================  SPA
def build_spa():
    """폭포 온천: pool r~1.45 at the origin (slots (-.6,.1), (.4,-.5), (.5,.6) stand in it, water surface y=.2),
    stone rim with an entry gap on +z, waterfall cliff behind (-z), changing hut at x1.65..2.85 z-1.55..-.55, door on +z."""
    clear()
    n = Node('found_pool')
    lathe(n, 'Water', [(0, 0), (1.5, 0), (1.5, .2), (0, .2)], seg=32, sharp=(2,))
    box(n, 'WoodLight', (2.25, .025, -1.0), (1.32, .05, 1.2), bev=.02)          # hut floor deck
    for k in range(4): box(n, 'Wood', (2.25, .052, -1.45 + k * .3), (1.28, .006, .02), bev=0)
    for x, z, sc in ((.1, 1.85, .24), (-.15, 2.25, .2), (2.25, -.15, .22), (2.2, .3, .19)):
        ell(n, 'Stone', V(x, 0, z), (sc, .045, sc * .8), seg=8, rings=4)
    # ---- rim stones (gap at +z for stepping in)
    n = Node('wall_rim')
    import random; rnd = random.Random(7)
    for k in range(16):
        a = 2 * PI * k / 16 - PI / 2
        if abs(math.sin(a) - 1) < .05: continue     # entry gap facing +z
        r = 1.62 + rnd.uniform(-.04, .04)
        x, z = math.cos(a) * r, math.sin(a) * r
        if x > 1.4 and z < -.35: continue            # leave the hut corner clear
        ell(n, 'Stone' if k % 3 else 'StoneDark', V(x, .12, z), (.3, .2 + rnd.uniform(0, .07), .24), rot=(0, -a + rnd.uniform(-.3, .3), 0), seg=8, rings=4)
    for x, z in ((-.32, 1.55), (.32, 1.55)):
        ell(n, 'StoneDark', V(x, .1, z), (.16, .14, .14), seg=8, rings=4)
    # ---- waterfall cliff (boulders), moss
    n = Node('wall_cliff', (-.25, 0, -1.95))
    for c, r, rot, m in (((-1.4, .45, -1.95), (.72, .6, .55), .3, 'StoneDark'), ((.8, .42, -1.95), (.68, .55, .5), -.2, 'StoneDark'),
                         ((-.85, 1.2, -2.05), (.6, .55, .5), .5, 'Stone'), ((.4, 1.15, -2.08), (.55, .6, .45), -.4, 'Stone'),
                         ((-.25, 1.75, -2.2), (.62, .45, .45), .1, 'StoneDark'), ((-.2, .5, -2.15), (.55, .55, .45), 0, 'Stone')):
        ell(n, m, V(*c), r, rot=(0, rot, .15 * rot), seg=10, rings=6)
    for c, r in (((-.85, 1.72, -2.0), (.42, .1, .35)), ((.42, 1.72, -2.05), (.38, .1, .3)), ((-.25, 2.17, -2.2), (.45, .1, .32)), ((-1.45, 1.02, -1.95), (.4, .08, .3))):
        ell(n, 'Moss', V(*c), r, seg=9, rings=4)
    # ---- roof phase: hut barrel roof (walls are wall_hut)
    n = Node('wall_hut', (2.25, 0, -1.05))
    HX0, HX1, HZ0, HZ1, HH = 1.65, 2.85, -1.55, -.55, 1.85
    DX, DW, DH, hz = 2.25, .88, 1.65, HZ1
    box(n, 'Wall', ((HX0 + HX1) / 2, .05 + HH / 2, HZ0 + .05), (HX1 - HX0, HH, .1), bev=.02)
    box(n, 'Wall', (HX0 + .05, .05 + HH / 2, (HZ0 + HZ1) / 2), (.1, HH, HZ1 - HZ0), bev=.02)
    box(n, 'Wall', (HX1 - .05, .05 + HH / 2, (HZ0 + HZ1) / 2), (.1, HH, HZ1 - HZ0), bev=.02)
    box(n, 'Wall', ((HX0 + DX - DW / 2) / 2, .05 + HH / 2, hz - .05), (DX - DW / 2 - HX0, HH, .1), bev=.015)
    box(n, 'Wall', ((HX1 + DX + DW / 2) / 2, .05 + HH / 2, hz - .05), (HX1 - DX - DW / 2, HH, .1), bev=.015)
    box(n, 'Wall', (DX, .05 + DH + (HH - DH) / 2, hz - .05), (DW, HH - DH, .1), bev=.01)
    box(n, 'Inside', (DX, .05 + DH / 2, hz - .25), (DW, DH, .3), bev=0)
    for x in (HX0, HX1):
        for z in (HZ0, HZ1): cyl(n, 'WoodDark', (x, .05, z), (x, HH + .05, z), .07, seg=6, bev=0)
    for y in (.62,):
        box(n, 'Wood', ((HX0 + HX1) / 2, y, HZ0 - .005), (HX1 - HX0, .08, .1), bev=.02)
        box(n, 'Wood', (HX1 + .005, y, (HZ0 + HZ1) / 2), (.1, .08, HZ1 - HZ0), bev=.02)
    for sx in (-1, 1): box(n, 'Wood', (DX + sx * (DW / 2 + .05), .05 + DH / 2 + .04, hz + .01), (.1, DH + .08, .12), bev=.025)
    box(n, 'Wood', (DX, .05 + DH + .06, hz + .01), (DW + .2, .1, .14), bev=.025)
    n = Node('roof_hut', (2.25, 1.9, -1.05))
    prism(n, 'Sky', arch_pts(1.5, .76, 8), 1.42, c=(2.25, HH + .03, -1.05), rot=(0, PI / 2, 0), bev=.04)
    for x in (1.56, 2.94):
        sweep_rect(n, 'CreamLight', arch_path(1.5, .76, 8), .07, .06, M=T((x, HH + .03, -1.05), (0, PI / 2, 0)), bev=.015)
    cyl(n, 'WoodDark', (2.6, 2.4, -1.05), (2.6, 2.85, -1.05), .08, seg=8, bev=.02)
    ell(n, 'WoodDark', V(2.6, 2.88, -1.05), (.13, .06, .13), seg=8, rings=4)
    # ---- door (hinge at x=1.81, opens toward +z)
    hx, D = DX - DW / 2, hz + .02
    d = Node('door', (hx, .05, D))
    box(d, 'Wood', (hx + DW / 2, .05 + DH / 2, D), (DW - .03, DH - .02, .06), bev=.035)
    for k in range(3): box(d, 'WoodDark', (hx + .17 + k * .27, .05 + DH / 2, D + .032), (.02, DH - .2, .01), bev=0)
    ell(d, 'Glow', V(hx + DW / 2, 1.33, D + .04), (.14, .14, .025), seg=12, rings=4)
    torus(d, 'WoodDark', (hx + DW / 2, 1.33, D + .045), .14, .025, rot=(PI / 2, 0, 0), seg=12, sides=4)
    ell(d, 'Yellow', V(hx + DW - .12, .82, D + .05), .045, seg=8, rings=4)
    # ---- windows
    round_window('win_hut', V(HX0 - .02, 1.15, -1.05), V(-1, 0, 0), r=.2, lo=True)
    # ---- deco: waterfall stream + foam, towel rack, buckets, lamp, plants, a little duck
    n = Node('deco_waterfall', (-.2, 1.0, -1.5))
    path = [(-1.78, 1.98), (-1.6, 1.92), (-1.47, 1.6), (-1.38, 1.1), (-1.32, .6), (-1.28, .22)]
    sweep_rect(n, 'Water', [(-z, y) for z, y in path], .07, .5, M=T((-.2, 0, 0), (0, PI / 2, 0)), bev=0)
    for x, z, r in ((-.2, -1.25, .17), (-.42, -1.2, .12), (.03, -1.22, .12), (-.2, -1.05, .1)):
        ell(n, 'Foam', V(x, .22, z), (r, r * .55, r), seg=8, rings=4)
    ell(n, 'Foam', V(-.2, 1.97, -1.78), (.27, .06, .1), seg=8, rings=4)
    n = Node('deco_towels', (1.55, 0, .95))
    for z in (.65, 1.25):
        cyl(n, 'WoodDark', (1.55, 0, z), (1.55, .95, z), .035, seg=6, bev=0)
    cyl(n, 'WoodDark', (1.55, .95, .6), (1.55, .95, 1.3), .03, seg=6, bev=0)
    for z, c in ((.8, 'Pink'), (1.1, 'Sky')):
        box(n, c, (1.55, .78, z), (.1, .36, .24), bev=.03)
    n = Node('deco_buckets', (3.05, 0, -.3))
    for (x, z, y0, c) in ((3.1, -.25, 0, 'Wood'), (3.1, -.25, .3, 'WoodLight')):
        lathe(n, c, [(0, y0), (.15, y0), (.18, y0 + .28), (.15, y0 + .3), (0, y0 + .28)], seg=12, c=(x, 0, z))
        torus(n, 'WoodDark', (x, y0 + .14, z), .165, .018, seg=12, sides=3)
    box(n, 'Towel', (3.1, .62, -.25), (.22, .05, .2), bev=.02)
    n = Node('deco_lamp', (-1.55, 0, .95))
    lathe(n, 'StoneDark', [(0, 0), (.16, 0), (.12, .1), (.07, .12), (.07, .75), (0, .75)], seg=8, c=(-1.55, 0, .95))
    box(n, 'Stone', (-1.55, .78, .95), (.3, .06, .3), bev=.02)
    ell(n, 'Glow', V(-1.55, .93, .95), (.12, .13, .12), seg=10, rings=5)
    lathe(n, 'StoneDark', [(0, 1.04), (.22, 1.04), (.05, 1.2), (0, 1.22)], seg=8, c=(-1.55, 0, .95))
    n = Node('deco_plants', (-1.9, 0, -.5))
    for (x, z, s_) in ((-1.95, -.6, .32), (-2.0, .2, .24), (1.2, -1.85, .28)):
        ell(n, 'LeafDark', V(x, s_ * .55, z), (s_, s_ * .8, s_), seg=9, rings=5)
        ell(n, 'Leaf', V(x + .08, s_ * 1.05, z + .05), (s_ * .65, s_ * .55, s_ * .65), seg=8, rings=4)
        ell(n, 'Pink', V(x - .1, s_ * 1.2, z + s_ * .5), .05, seg=6, rings=3)
    n = Node('deco_duck', (.05, .2, -.05))
    ell(n, 'Yellow', V(.05, .24, -.05), (.12, .08, .09), seg=10, rings=5)
    ell(n, 'Yellow', V(.13, .35, -.05), .065, seg=8, rings=5)
    ell(n, 'Coral', V(.2, .34, -.05), (.04, .015, .03), seg=6, rings=3)
    return dict(hinge=(hx, .05, D), along=(1, 0, 0), width=DW, normal=(0, 0, 1)), dict(cx=DX, cz=D + .1, fy=0)

BUILD = {'cafe': build_cafe, 'library': build_library, 'icecream': build_icecream, 'nursery': build_nursery, 'spa': build_spa}
for k in (ONLY or list(BUILD)):
    door, cam = BUILD[k]()
    rep = finish(OUT, 'fac_' + k, door, MODELS)
    print('CAM', k, cam)
