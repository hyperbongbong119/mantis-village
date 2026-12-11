# "My room" terrarium scene + tour boat for 사마귀 마을.  Run:
#   <blender-python> -I assets-src/room_gen.py -- <gltf_out_dir> [models_dir] [room boat]
# three.js coordinates (y up, +z toward the camera). Same helpers/checks as fac_gen.py.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fac_lib import *

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/room_out'
MODELS = argv[1] if len(argv) > 1 and os.path.isdir(argv[1]) else None
ONLY = [a for a in argv[1:] if not os.path.isdir(a)]
PI = math.pi

# ===================================================================================== ROOM + TERRARIUM
IX, IZ, IH = 3.2, 2.4, 3.0          # tank interior (x, z, y)
GT = .05                              # glass thickness
FY = -4.6                             # room floor height (desk is ~4.45 tall: a child's desk at mantis scale)

def build_room():
    """Origin = centre of the tank floor (top of floor_base at y=0). +z = front glass / camera side.
    Interior x+-1.6, z+-1.2, y 0..3.0 is left EMPTY for procedural substrate/branches."""
    clear()
    hx, hz = IX / 2, IZ / 2
    # ---- tank
    n = Node('floor_base', (0, 0, 0))
    box(n, 'WoodLight', (0, -.075, 0), (IX + .3, .15, IZ + .3), bev=.03)
    box(n, 'WoodDark', (0, -.12, 0), (IX + .36, .06, IZ + .36), bev=.02)
    for side, nm, c, size in ((0, 'glass_front', (0, IH / 2, hz + GT / 2), (IX, IH, GT)),
                              (0, 'glass_back', (0, IH / 2, -hz - GT / 2), (IX, IH, GT)),
                              (0, 'glass_l', (-hx - GT / 2, IH / 2, 0), (GT, IH, IZ)),
                              (0, 'glass_r', (hx + GT / 2, IH / 2, 0), (GT, IH, IZ))):
        g = Node(nm, (c[0], 0, c[2]))
        box(g, 'Glass', c, size, bev=.012)
    n = Node('tank_frame', (0, 0, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(n, 'WoodDark', (sx * (hx + .06), IH / 2 + .05, sz * (hz + .06)), (.12, IH + .1, .12), bev=.03)
    for sz in (-1, 1): box(n, 'WoodDark', (0, IH + .05, sz * (hz + .06)), (IX + .24, .1, .12), bev=.03)
    for sx in (-1, 1): box(n, 'WoodDark', (sx * (hx + .06), IH + .05, 0), (.12, .1, IZ), bev=.03)
    # lid: wooden frame + screen + two bars + knob; pivot on the back edge so it can flip open
    n = Node('lid', (0, IH + .1, -hz - .12))
    for sz in (-1, 1): box(n, 'WoodLight', (0, IH + .15, sz * (hz + .06)), (IX + .3, .1, .16), bev=.03)
    for sx in (-1, 1): box(n, 'WoodLight', (sx * (hx + .07), IH + .15, 0), (.16, .1, IZ - .1), bev=.03)
    box(n, 'Screen', (0, IH + .14, 0), (IX - .02, .03, IZ - .02), bev=0)
    for x in (-.55, .55): box(n, 'WoodLight', (x, IH + .17, 0), (.07, .05, IZ - .1), bev=.015)
    ell(n, 'Yellow', V(0, IH + .24, hz + .02), (.13, .07, .09), seg=10, rings=5)
    # ---- desk
    n = Node('desk', (0, -.15, 0))
    DX0, DX1, DZ0, DZ1 = -4.0, 4.4, -2.45, 2.0
    box(n, 'Wood', ((DX0 + DX1) / 2, -.275, (DZ0 + DZ1) / 2), (DX1 - DX0, .25, DZ1 - DZ0), bev=.06)
    for x in (DX0 + .3, 1.6):
        for z in (DZ0 + .3, DZ1 - .3):
            box(n, 'WoodDark', (x, (FY - .4) / 2, z), (.32, -.4 - FY, .32), bev=.05)
    box(n, 'Wood', (3.05, -1.75, (DZ0 + DZ1) / 2), (2.4, 2.7, DZ1 - DZ0 - .2), bev=.06)    # drawer unit
    for y in (-1.05, -2.35):
        box(n, 'WoodLight', (3.05, y, DZ1 - .08), (2.1, 1.1, .08), bev=.04)
        ell(n, 'Yellow', V(3.05, y, DZ1), (.12, .12, .08), seg=10, rings=5)
    box(n, 'WoodDark', (-1.2, -1.0, DZ0 + .3), (5.6, .3, .2), bev=.04)                     # back stretcher
    # ---- room shell
    n = Node('room_floor', (0, FY, 0))
    RX0, RX1, RZ0, RZ1 = -8.0, 7.0, -3.0, 6.6
    box(n, 'WoodLight', ((RX0 + RX1) / 2, FY - .1, (RZ0 + RZ1) / 2), (RX1 - RX0, .2, RZ1 - RZ0), bev=.03)
    for k in range(9):
        z = RZ0 + (k + 1) * (RZ1 - RZ0) / 10
        box(n, 'Wood', ((RX0 + RX1) / 2, FY + .004, z), (RX1 - RX0 - .1, .01, .05), bev=0)
    WH = 13.5
    n = Node('room_wall_back', (0, FY, RZ0))
    box(n, 'Paper', ((RX0 + RX1) / 2, FY + WH / 2, RZ0 + .1), (RX1 - RX0, WH, .2), bev=.02)
    box(n, 'Mint', ((RX0 + RX1) / 2, FY + 1.4, RZ0 + .22), (RX1 - RX0, 2.6, .06), bev=.02)       # wainscot
    box(n, 'Wood', ((RX0 + RX1) / 2, FY + 2.75, RZ0 + .27), (RX1 - RX0, .14, .12), bev=.03)       # chair rail
    box(n, 'Wood', ((RX0 + RX1) / 2, FY + .2, RZ0 + .28), (RX1 - RX0, .4, .12), bev=.03)          # skirting
    n = Node('room_wall_left', (RX0, FY, 0))
    box(n, 'Paper', (RX0 + .1, FY + WH / 2, (RZ0 + RZ1) / 2), (.2, WH, RZ1 - RZ0), bev=.02)
    box(n, 'Mint', (RX0 + .22, FY + 1.4, (RZ0 + RZ1) / 2 + .2), (.06, 2.6, RZ1 - RZ0 - .4), bev=.02)
    box(n, 'Wood', (RX0 + .27, FY + 2.75, (RZ0 + RZ1) / 2 + .2), (.12, .14, RZ1 - RZ0 - .4), bev=.03)
    box(n, 'Wood', (RX0 + .28, FY + .2, (RZ0 + RZ1) / 2 + .2), (.12, .4, RZ1 - RZ0 - .4), bev=.03)
    # ---- window (daylight panes) behind the tank, curtains, rod
    WX0, WX1, WY0, WY1, WZ = -2.5, 3.1, 1.7, 6.5, RZ0 + .2
    n = Node('window', ((WX0 + WX1) / 2, WY0, WZ))
    box(n, 'Daylight', ((WX0 + WX1) / 2, (WY0 + WY1) / 2, WZ + .03), (WX1 - WX0, WY1 - WY0, .04), bev=0)
    for x in (WX0, WX1): box(n, 'Petal', (x, (WY0 + WY1) / 2, WZ + .1), (.26, WY1 - WY0 + .26, .18), bev=.05)
    for y in (WY0, WY1): box(n, 'Petal', ((WX0 + WX1) / 2, y, WZ + .1), (WX1 - WX0 + .26, .26, .18), bev=.05)
    box(n, 'Petal', ((WX0 + WX1) / 2, (WY0 + WY1) / 2, WZ + .09), (.14, WY1 - WY0, .12), bev=.03)
    box(n, 'Petal', ((WX0 + WX1) / 2, (WY0 + WY1) / 2 + .4, WZ + .09), (WX1 - WX0, .14, .12), bev=.03)
    box(n, 'Petal', ((WX0 + WX1) / 2, WY0 - .14, WZ + .3), (WX1 - WX0 + .7, .14, .5), bev=.04)          # sill
    ell(n, 'Petal', V(WX0 + 1.0, 5.4, WZ + .06), (.55, .2, .02), seg=10, rings=4)                    # clouds outside
    ell(n, 'Petal', V(WX0 + 1.5, 5.55, WZ + .06), (.45, .26, .02), seg=10, rings=4)
    ell(n, 'Yellow', V(WX1 - 1.0, 5.6, WZ + .06), (.38, .38, .02), seg=12, rings=4)                  # sun
    n = Node('curtain_rod', ((WX0 + WX1) / 2, 7.0, WZ + .45))
    cyl(n, 'Wood', (WX0 - 1.6, 7.0, WZ + .45), (WX1 + 1.6, 7.0, WZ + .45), .07, seg=8, bev=0)
    for x in (WX0 - 1.7, WX1 + 1.7): ell(n, 'Yellow', V(x, 7.0, WZ + .45), .15, seg=10, rings=5)
    for x in (WX0 - 1.2, WX1 + 1.2): box(n, 'Wood', (x, 7.0, WZ + .22), (.1, .1, .46), bev=.02)
    for side, nm in ((-1, 'curtain_l'), (1, 'curtain_r')):
        x0 = WX0 - 1.45 if side < 0 else WX1 - .15
        n = Node(nm, (x0 + .8, 7.0, WZ + .45))
        W, A, th = 1.6, .13, .08
        top = [(u * W / 16, A * math.sin(u * PI / 2)) for u in range(17)]
        pts = top + [(p[0], p[1] - th) for p in reversed(top)]
        prism(n, 'Curtain', pts, 5.5, c=(x0, 7.0 - 2.75, WZ + .45), rot=(-PI / 2, 0, 0), bev=0)
        box(n, 'Yellow', (x0 + .8, 3.4, WZ + .45), (W + .1, .22, .34), bev=.05)                         # tie band
        for k in range(5): ell(n, 'Petal', V(x0 + .2 + k * .3, 1.75, WZ + .5 + A * math.sin(k * 1.5)), .07, seg=6, rings=3)
    # ---- shelf with books and a plant pot (left of the window)
    n = Node('shelf', (-5.2, 3.6, RZ0))
    SX0, SX1, SY = -6.9, -3.5, 3.6
    box(n, 'Wood', ((SX0 + SX1) / 2, SY, RZ0 + .65), (SX1 - SX0, .15, .9), bev=.04)
    for x in (SX0 + .4, SX1 - .4):
        prism(n, 'WoodDark', [(0, 0), (.7, 0), (0, -.6)], .12, c=(x, SY - .075, RZ0 + .2), rot=(0, -PI / 2, 0), bev=.02)
    x = SX0 + .25
    for k, (c, h, w) in enumerate((('BookR', 1.0, .26), ('BookB', 1.15, .3), ('BookY', .9, .24), ('BookG', 1.1, .28), ('BookP', .95, .26))):
        box(n, c, (x + w / 2, SY + .075 + h / 2, RZ0 + .62), (w, h, .72), rot=(0, 0, -.2 if k == 4 else 0), bev=.04)
        box(n, 'Petal', (x + w / 2, SY + .075 + h * .7, RZ0 + .99), (w * .6, .06, .01), bev=0)
        x += w + .05 + (.12 if k == 4 else 0)
    px = SX1 - .75
    lathe(n, 'Pot', [(0, SY + .075), (.3, SY + .075), (.42, SY + .62), (.47, SY + .7), (0, SY + .7)], seg=14, c=(px, 0, RZ0 + .6), sharp=(2,))
    ell(n, 'Inside', V(px, SY + .69, RZ0 + .6), (.4, .04, .4), seg=12, rings=3)
    for k in range(5):
        a = k * 2 * PI / 5 + .3
        ell(n, 'Leaf' if k % 2 else 'LeafDark', V(px + .32 * math.cos(a), SY + 1.0, RZ0 + .6 + .32 * math.sin(a)),
            (.34, .1, .16), rot=(0, -a, .7), seg=10, rings=4)
    # ---- rug
    n = Node('rug', (.5, FY, 3.5))
    lathe(n, 'Rug1', [(0, FY), (2.9, FY), (2.95, FY + .04), (2.3, FY + .05), (1.5, FY + .05), (.8, FY + .055), (0, FY + .055)],
          seg=36, c=(.5, 0, 3.5), M=None, bands=[0, 0, 0, 1, 2, 1], mats=['Rug1', 'Rug2', 'Rug3'])
    # ---- desk deco: lamp, spray bottle (mantis care), pencil cup, notebook
    n = Node('deco_lamp', (3.3, -.15, -1.4))
    LX, LZ = 3.3, -1.4
    lathe(n, 'Yellow', [(0, -.15), (.5, -.15), (.5, -.05), (.15, .0), (0, .0)], seg=14, c=(LX, 0, LZ), sharp=(2,))
    tube(n, 'Yellow', [V(LX, 0, LZ), V(LX, 1.4, LZ + .1), V(LX - .4, 2.4, LZ + .4), V(LX - .8, 2.45, LZ + .6)], .07, sides=6, res=4)
    lathe(n, 'Yellow', [(0, -.45), (.5, -.45), (.45, -.35), (.2, 0), (0, .02)], seg=14, c=(LX - .9, 2.75, LZ + .6))
    ell(n, 'Glow', V(LX - .9, 2.33, LZ + .6), (.22, .16, .22), seg=10, rings=5)
    n = Node('deco_spray', (2.6, -.15, 1.25))
    lathe(n, 'Mint', [(0, -.15), (.26, -.15), (.28, .7), (.16, .85), (.1, .95), (0, .95)], seg=12, c=(2.6, 0, 1.25))
    box(n, 'Petal', (2.6, 1.05, 1.25), (.2, .2, .22), bev=.05)
    cyl(n, 'Petal', (2.6, 1.08, 1.25), (2.6, 1.08, 1.5), .04, seg=6, bev=0)
    box(n, 'Petal', (2.6, .9, 1.38), (.08, .25, .1), rot=(.3, 0, 0), bev=.02)
    prism(n, 'Sky', [(0, .12), (.08, -.02), (0, -.08), (-.08, -.02)], .02, c=(2.6, .35, 1.53), bev=0)  # dew-drop label
    n = Node('deco_desk', (-3.0, -.15, 1.1))
    lathe(n, 'Sky', [(0, -.15), (.32, -.15), (.34, .55), (0, .55)], seg=12, c=(-3.0, 0, 1.1))
    for k, (dx, dz, col, h) in enumerate(((-.12, .05, 'Red', 1.0), (.1, -.08, 'BookB', 1.1), (.05, .14, 'Yellow', .9))):
        cyl(n, col, (-3.0 + dx, .3, 1.1 + dz), (-3.0 + dx * 1.6, .3 + h, 1.1 + dz * 1.6), .05, seg=6, bev=0)
    box(n, 'Rug3', (-2.4, -.1, -.2), (1.2, .1, 1.6), rot=(0, .25, 0), bev=.03)
    box(n, 'Petal', (-2.4, -.04, -.2), (1.05, .03, 1.45), rot=(0, .25, 0), bev=0)
    return None

def interior_empty():
    """count vertices of non-glass nodes inside the tank interior (must be 0)"""
    bad = {}
    for nd in NODES:
        if nd.name.startswith('glass') or not getattr(nd, 'obj', None): continue
        o = nd.obj
        for v in o.data.vertices:
            p = tv(o.matrix_world @ v.co)
            if abs(p.x) < IX / 2 - .01 and abs(p.z) < IZ / 2 - .01 and .01 < p.y < IH - .01:
                bad[nd.name] = bad.get(nd.name, 0) + 1
    return {'interior_intruders': bad}

# ===================================================================================== TOUR BOAT
def build_boat():
    """Walnut-shell hull, leaf awning, flag. Origin = hull centre on the waterline, bow = +x.
    seat_0 (front, x=.5) / seat_1 (back, x=-.5): pivot = centre of the cushion top (y=.40, .455 above the deck top -.055)."""
    clear()
    SXS = 1.8 / .84                                          # lathe radius .84 -> half length 1.8
    def wrinkle(i, a, r, y):
        if 1 <= i <= 4: return r * (1 + .028 * math.sin(9 * a + 4 * y) * math.sin(5 * a)), y
        return r, y
    prof = [(0, -.55), (.42, -.5), (.68, -.32), (.8, -.05), (.84, .2), (.88, .3), (.84, .4), (.75, .36), (.72, .1), (.6, -.06), (0, -.1)]
    n = Node('hull', (0, 0, 0))
    lathe(n, 'Walnut', prof, seg=40, M=Matrix.Diagonal((SXS, 1, .9, 1)), rfun=wrinkle,
          bands=[0, 0, 0, 0, 1, 1, 1, 2, 2, 2], mats=['Walnut', 'WalnutDark', 'WalnutIn'], sharp=(4, 7))
    # little pointed tip at the bow and a curly stem at the stern (walnut shell look)
    ell(n, 'WalnutDark', V(1.83, .3, 0), (.14, .1, .1), seg=8, rings=4)
    n = Node('deck', (0, -.08, 0))
    for k in range(5):
        z = -.36 + k * .18
        L = 2 * (.6 * SXS) * math.sqrt(max(0, 1 - (abs(z) + .09) ** 2 / .54 ** 2)) - .1
        box(n, 'WoodLight' if k % 2 else 'Wood', (0, -.08, z), (L, .05, .17), bev=.02)
    # ---- seats (benches face the bow)
    for k, x in enumerate((.5, -.5)):
        s = Node('seat_%d' % k, (x, .40, 0))                                  # pivot = top of the cushion
        box(s, 'Wood', (x, .335, 0), (.34, .07, 1.0), bev=.03)
        for z in (-.38, .38): box(s, 'WoodDark', (x, .14, z), (.26, .36, .08), bev=.02)
        box(s, 'Red', (x, .38, 0), (.28, .04, .86), bev=.02)                        # cushion, top y=.40 (.455 above deck)
        box(s, 'Wood', (x - .19, .6, 0), (.06, .42, .95), rot=(0, 0, .15), bev=.025)   # backrest (benches face +x)
    # ---- awning: two posts on the centre line + a big curled leaf
    n = Node('pillar_poles', (0, 0, 0))
    for x in (1.15, -1.15):
        cyl(n, 'WoodDark', (x, -.06, 0), (x, 1.92, 0), .045, seg=8, bev=0)
        cyl(n, 'WoodDark', (x, -.06, 0), (x, .1, 0), .09, seg=8, bev=.02)
    n = Node('roof_leaf', (0, 1.95, 0))
    for sz in (-1, 1):
        ell(n, 'Leaf', V(0, 1.9, sz * .4), (1.55, .04, .5), rot=(sz * -.32, 0, 0), seg=16, rings=6)
    tube(n, 'LeafDark', [V(-1.6, 1.95, 0), V(0, 2.0, 0), V(1.6, 1.9, 0)], .05, .025, sides=6, res=4)
    for x in (-.9, -.3, .3, .9):
        for sz in (-1, 1):
            tube(n, 'LeafDark', [V(x, 1.99, 0), V(x + .3, 1.92, sz * .35), V(x + .45, 1.82, sz * .7)], .018, .01, sides=4, res=3)
    tube(n, 'LeafDark', [V(-1.6, 1.95, 0), V(-1.85, 1.85, 0), V(-1.9, 1.65, 0), V(-1.75, 1.6, 0)], .04, .03, sides=6, res=3)  # stalk curl
    n = Node('mast', (-1.15, 1.95, 0))
    cyl(n, 'Wood', (-1.15, 1.9, 0), (-1.15, 2.85, 0), .035, seg=8, bev=0)
    ell(n, 'Yellow', V(-1.15, 2.88, 0), .07, seg=8, rings=5)
    n = Node('flag', (-1.15, 2.6, 0))
    fl = [(0, 0), (-.18, .02), (-.4, -.03), (-.62, -.12), (-.4, -.2), (-.18, -.28), (0, -.3)]
    prism(n, 'Red', fl, .025, c=(-1.15, 2.8, 0), bev=0)
    prism(n, 'Yellow', [(0, .07), (.05, 0), (0, -.06), (-.05, 0)], .01, c=(-1.4, 2.66, .02), bev=0)
    prism(n, 'Yellow', [(0, .07), (.05, 0), (0, -.06), (-.05, 0)], .01, c=(-1.4, 2.66, -.02), bev=0)
    # ---- deco: bow lantern, life ring, stern stem curl
    n = Node('deco_lantern', (1.55, .3, 0))
    cyl(n, 'WoodDark', (1.5, -.06, 0), (1.5, .75, 0), .035, seg=6, bev=0)
    ell(n, 'Glow', V(1.5, .85, 0), (.1, .12, .1), seg=10, rings=5)
    lathe(n, 'WalnutDark', [(0, .95), (.13, .95), (0, 1.07)], seg=8, c=(1.5, 0, 0))
    n = Node('deco_ring', (0, .1, 0))
    for sz in (-1, 1):
        M = T((-.05, .12, sz * .78))
        torus(n, 'Red', (0, 0, 0), .2, .065, rot=(PI / 2, 0, 0), seg=16, sides=6, M=M)
        for a in (0, PI / 2, PI, 1.5 * PI):
            box(n, 'Petal', (.2 * math.cos(a), .2 * math.sin(a), 0), (.07, .07, .15), rot=(0, 0, a), bev=.02, M=M)
    n = Node('deco_stem', (-1.82, .3, 0))
    tube(n, 'WalnutDark', [V(-1.78, .3, 0), V(-1.98, .45, 0), V(-2.0, .66, 0), V(-1.86, .72, 0), V(-1.82, .6, 0)], .06, .03, sides=6, res=3)
    return None

BUILD = {'room': ('room_terrarium', build_room, FY - .2, interior_empty), 'boat': ('ride_boat', build_boat, -.56, None)}
for k in (ONLY or list(BUILD)):
    name, fn, ground, extra = BUILD[k]
    fn()
    finish(OUT, name, None, MODELS, ground=ground, extra=extra)
