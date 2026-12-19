"""
Al-Jazari's water-driven saqiya (water-raising machine 3) - Fusion 360 generator

Builds every printable part of the model as its own component, positioned in
the assembled layout, so you can inspect it, add joints and export STLs.

How to run:
    Fusion 360 > Utilities > Add-Ins > Scripts and Add-Ins > Scripts tab
    > "+" (or the green plus) > pick this folder > select it > Run.
    Run it in a NEW, empty design.

Power path (same as al-Jazari's drawing, bottom to top):
    pool outlet -> paddle (scoop) wheel -> lower peg gears -> vertical shaft
    (carries the cow) -> upper peg gears -> pot drum -> chain of pots -> trough

All dimensions are in millimetres. The layout follows the manuscript
illustration; the sizes were chosen to fit a 220 x 220 x 250 mm printer,
they are not al-Jazari's own measurements.

SCALE shrinks or enlarges the whole model. The dimensions below are written
for full size (SCALE = 1.0); the script scales them as it builds. A few things
are real sizes that never scale: the clearances, the rod diameters, the cord
holes and the minimum wall/leg thicknesses (see "Real sizes").

Coordinates: X = left/right (machine runs along -X), Y = front/back, Z = up.
Origin = centre of the vertical shaft at table level.
"""

import adsk.core
import adsk.fusion
import traceback
import math

# ---------------------------------------------------------------------------
# SCALE
# ---------------------------------------------------------------------------
SCALE = 0.75       # 1.0 = full size (~50 h of printing); 0.75 = ~22-25 h

# ---------------------------------------------------------------------------
# Real sizes (mm) - these do NOT scale
# ---------------------------------------------------------------------------
CLR_REAL = 0.3         # clearance PER SIDE on holes that must turn freely
FIX_REAL = 0.05        # extra per side on holes fixed to an axle (glue them)
AXLE_ROD = 5.0         # horizontal axles: steel/brass rod diameter you will use
SHAFT_ROD = 6.0        # vertical shaft: rod diameter you will use
CORD_HOLE = 2.2        # holes in the pots for the cord
MIN_WALL = 1.2         # thinnest wall (pots)
MIN_THIN_WALL = 2.0    # trough, inlet chute and garden cup walls
MIN_LEG = 2.5          # thinnest leg / peg (the cow's legs)
MIN_HORN = 2.0         # cow's horns and tail
MIN_OUTLET = 7.0       # hole in the pool floor that drops water on the wheel


def A(mm):
    """Convert a real size in mm to full-size design units (undo SCALE)."""
    return mm / SCALE


# ---------------------------------------------------------------------------
# SETTINGS (full-size mm; the script multiplies these by SCALE)
# ---------------------------------------------------------------------------
CLR = A(CLR_REAL)
FIX = A(FIX_REAL)
AXLE_D = A(AXLE_ROD)
SHAFT_D = A(SHAFT_ROD)
TROUGH_LEG_Y = 11.5
TROUGH_SLOPE = 3.0  # degrees: the trough tilts down towards the garden cup
PIN_D = 5.0        # gear pegs

# Base tank (catches all water) - sits on the table
BASIN_X0, BASIN_X1, BASIN_Y, BASIN_H, WALL = -215.0, -14.0, 65.0, 40.0, 3.0
BASIN_SPLIT_X, BASIN_LAP = -110.0, 10.0   # used only if the basin is too long for the printer
PRINT_BED = 220.0                          # real mm; the basin is split if it doesn't fit

# Paddle (scoop) wheel and its axle
PADDLE_AXLE_Z = 75.0
PW_X, PW_R, PW_W, PW_N = -120.0, 50.0, 30.0, 12
LIP_LEN = 12.0     # length of each scoop's lip
LIP_SIDE = -1      # flip to +1 if the scoops face the wrong way
AXLE1_X0, AXLE1_X1 = -236.0, -38.0

# Lower gear pair (3 : 1 reduction) - slimmer, shorter pegs so they never clash
LOWER_PIN_D, C1_PEG_LEN = 4.0, 8.0
G1_X, G1_N, G1_R_DISC, G1_R_TIP = -48.0, 8, 9.0, 20.0
C1_ZFACE, C1_N, C1_RP, C1_R_DISC = 97.5, 24, 48.0, 54.0   # pegs point down
GEAR_T, PEG_LEN = 5.0, 12.0

# Vertical shaft, cow platform
SHAFT_Z0, SHAFT_Z1 = 20.5, 185.0
PLATFORM_Z, PLATFORM_R = 145.0, 50.0
COW_R = 38.0

# Upper gear pair (pegs up on the crown, 16 : 12 = 1.33 : 1 reduction)
C2_ZFACE, C2_N, C2_RP, C2_R_DISC = 185.0, 12, 30.0, 36.0
G2_X, G2_N, G2_R_DISC, G2_R_TIP = -30.0, 16, 33.0, 45.0
TOP_AXLE_Z = C2_ZFACE + 1.5 + G2_R_TIP          # 231.5
AXLE2_X0, AXLE2_X1 = -168.0, -20.0

# Pool (fed by your supply tank; pots dip into it; outlet drives the wheel)
POOL_X0, POOL_X1, POOL_Y = -205.0, -60.0, 55.0
POOL_FLOOR_Z, POOL_TOP_Z = 130.0, 165.0
OUTLET_X, OUTLET_Y = PW_X, 25.0
OUTLET_D = max(8.0, A(MIN_OUTLET))               # drops water on the wheel
OVERFLOW_Z = 158.0                               # max water level
INLET_X, INLET_W, INLET_L = -95.0, 16.0, 30.0    # inlet chute on the front wall

# Garden cup: hangs on the pool's left wall and catches the lifted water
CUP_X0, CUP_X1, CUP_Y, CUP_H = -255.0, -207.0, 25.0, 30.0

# Pot drum (lantern wheel, open on the far side so the trough can enter)
DRUM_HUB_X0, DRUM_HUB_X1 = -168.0, -165.0
DRUM_RING_X0, DRUM_RING_X1 = -197.0, -195.0
RUNG_R, RUNG_D, RUNG_N = 26.0, 4.0, 8    # 8 rungs = 22 mm apart at the cord, like sprocket teeth
CORD_R = RUNG_R + RUNG_D / 2                     # 28
POT_X = (DRUM_RING_X1 + DRUM_HUB_X0) / 2         # -181.5

# Pots
POT_D, POT_L = 14.0, 18.0
POT_WALL = max(1.5, A(MIN_WALL))
THIN_WALL = max(2.0, A(MIN_THIN_WALL))
TAB_T = max(3.0, A(CORD_HOLE + 2.0))                  # at least 1 mm of plastic each side of the cord holes
CORD_Y = CORD_R + TAB_T / 2                            # where the cords run when wrapped on the drum
POT_PITCH = 2 * CORD_Y * math.sin(math.pi / RUNG_N)    # pot spacing = rung spacing at the cords
POT_REACH = TAB_T / 2 - 1 + POT_D                      # how far a pot sticks out beyond its cords
CHAIN_BOTTOM_Z = POOL_FLOOR_Z + WALL + 2 + POT_REACH   # lowest cord point: pots clear the pool floor
LUG_DEPTH = 4.5    # lug on each pot's tab that drops between two rungs

# Posts
POST = 12.0
FOOT = 20.0
PADDLE_POST_XS = (-150.0, -75.0)   # stand in the basin
TOP_POST_XS = (-150.0, -78.0)      # stand on the pool floor

# Locating sockets (raised rims the legs and post feet drop into)
SOCKET_H = 4.0     # rim height
SOCKET_W = 2.0     # rim thickness
POOL_LEG = 8.0
SLOT_DEPTH = 5.0   # slot in the pool wall for the trough's leg

# ---------------------------------------------------------------------------
# Geometry helpers (Temporary B-Rep: no sketches needed)
# ---------------------------------------------------------------------------
_tbm = None


def tbm():
    global _tbm
    if _tbm is None:
        _tbm = adsk.fusion.TemporaryBRepManager.get()
    return _tbm


def P(x, y, z):
    k = SCALE / 10.0                                             # mm -> cm, scaled
    return adsk.core.Point3D.create(x * k, y * k, z * k)


def V(x, y, z):
    return adsk.core.Vector3D.create(x, y, z)


def cyl(p1, p2, r):
    rr = r * SCALE / 10.0
    return tbm().createCylinderOrCone(P(*p1), rr, P(*p2), rr)


def box(center, size, xdir=(1, 0, 0), ydir=(0, 1, 0)):
    obb = adsk.core.OrientedBoundingBox3D.create(
        P(*center), V(*xdir), V(*ydir),
        size[0] * SCALE / 10.0, size[1] * SCALE / 10.0, size[2] * SCALE / 10.0)
    return tbm().createBox(obb)


def box_span(x0, x1, y0, y1, z0, z1):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0))


def union(a, b):
    tbm().booleanOperation(a, b, adsk.fusion.BooleanTypes.UnionBooleanType)
    return a


def cut(a, b):
    tbm().booleanOperation(a, b, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return a


def rotated(body, angle_deg, axis, origin):
    b = tbm().copy(body)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(angle_deg), V(*axis), P(*origin))
    tbm().transform(b, m)
    return b


def x_hole(x, y, z, r, half_len=20.0):
    return cyl((x - half_len, y, z), (x + half_len, y, z), r)


def z_hole(x, y, z0, z1, r):
    return cyl((x, y, z0), (x, y, z1), r)


# ---------------------------------------------------------------------------
# Parts
# ---------------------------------------------------------------------------
def open_box(x0, x1, y, z0, z1, wall):
    """Tray with floor and four walls, open on top."""
    cx = (x0 + x1) / 2
    outer = box((cx, 0, (z0 + z1) / 2), (x1 - x0, 2 * y, z1 - z0))
    inner = box((cx, 0, (z0 + wall + z1 + 1) / 2),
                (x1 - x0 - 2 * wall, 2 * y - 2 * wall, z1 + 1 - z0 - wall))
    return cut(outer, inner)


def socket_rim(x, y, z, size):
    """Square rim on a floor at height z; a part of the given footprint drops in."""
    inner = size + 2 * CLR
    outer = inner + 2 * SOCKET_W
    rim = box((x, y, z + SOCKET_H / 2 - 0.25), (outer, outer, SOCKET_H + 0.5))
    return cut(rim, box((x, y, z + SOCKET_H / 2), (inner, inner, SOCKET_H + 2)))


def pool_leg_positions():
    return [(lx, ly) for lx in (POOL_X0 + 4, POOL_X1 - 4)
            for ly in (-POOL_Y + 4, POOL_Y - 4)]


def basin_halves():
    """The basin cut in two at BASIN_SPLIT_X. The right half carries a U-shaped
    lip that slides inside the left half, giving a glued, sealed overlap joint."""
    full = basin()
    left = cut(tbm().copy(full), box_span(BASIN_SPLIT_X, BASIN_X1 + 5, -BASIN_Y - 5, BASIN_Y + 5, -5, BASIN_H + 5))
    right = cut(tbm().copy(full), box_span(BASIN_X0 - 5, BASIN_SPLIT_X, -BASIN_Y - 5, BASIN_Y + 5, -5, BASIN_H + 5))
    x0, x1 = BASIN_SPLIT_X - BASIN_LAP, BASIN_SPLIT_X + 0.01
    yi = BASIN_Y - WALL - CLR          # gap to the left half's inner walls
    t = 1.6                            # lip thickness
    union(right, box_span(x0, x1, -yi, yi, WALL, WALL + t))                  # floor lip
    for sgn in (-1, 1):
        y_a, y_b = sorted((sgn * yi, sgn * (yi - t)))
        union(right, box_span(x0, x1, y_a, y_b, WALL, BASIN_H))              # wall lips
        y_c, y_d = sorted((sgn * (yi - t), sgn * (BASIN_Y - WALL + 0.5)))
        union(right, box_span(BASIN_SPLIT_X, BASIN_SPLIT_X + 3, y_c, y_d, WALL, BASIN_H))  # roots
    union(right, box_span(BASIN_SPLIT_X, BASIN_SPLIT_X + 3, -yi, yi, WALL - 0.5, WALL + t))
    return left, right


def basin():
    body = open_box(BASIN_X0, BASIN_X1, BASIN_Y, 0, BASIN_H, WALL)
    for lx, ly in pool_leg_positions():
        union(body, socket_rim(lx, ly, WALL, POOL_LEG))
    for px in PADDLE_POST_XS:
        union(body, socket_rim(px, 0, WALL, FOOT))
    return body


def pool():
    body = open_box(POOL_X0, POOL_X1, POOL_Y, POOL_FLOOR_Z, POOL_TOP_Z, WALL)
    # legs down to the basin floor
    for lx, ly in pool_leg_positions():
        h = POOL_FLOOR_Z + 0.5 - WALL
        union(body, box((lx, ly, WALL + h / 2), (POOL_LEG, POOL_LEG, h)))
    # sockets for the top-axle posts
    for px in TOP_POST_XS:
        union(body, socket_rim(px, 0, POOL_FLOOR_Z + WALL, FOOT))
    # slot in the left wall for the trough's leg
    cut(body, box((POOL_X0 + WALL / 2, TROUGH_LEG_Y, POOL_TOP_Z - SLOT_DEPTH / 2 + 1),
                  (WALL + 2, 4 + 2 * CLR, SLOT_DEPTH + 2)))
    # outlet nozzle under the floor
    union(body, z_hole(OUTLET_X, OUTLET_Y, POOL_FLOOR_Z - 6, POOL_FLOOR_Z + 0.5, OUTLET_D / 2 + 2))
    cut(body, z_hole(OUTLET_X, OUTLET_Y, POOL_FLOOR_Z - 7, POOL_FLOOR_Z + WALL + 1, OUTLET_D / 2))
    # overflow notch on the right wall (spills into the basin)
    cut(body, box((POOL_X1 - WALL / 2, -40, (OVERFLOW_Z + POOL_TOP_Z + 2) / 2),
                  (WALL + 2, 10, POOL_TOP_Z + 2 - OVERFLOW_Z)))
    # inlet chute on the front wall: pour or pipe the supply water in here
    y_out = -POOL_Y - INLET_L + 6          # outer end, outside the pool
    y_in = -POOL_Y + 6                     # inner end, over the water
    union(body, box((INLET_X, (y_out + y_in) / 2, POOL_TOP_Z + 2),
                    (INLET_W, y_in - y_out, 8)))
    cut(body, box((INLET_X, (y_out + 2 + y_in + 1) / 2, POOL_TOP_Z + 5),
                  (INLET_W - 2 * THIN_WALL, y_in + 1 - y_out - 2, 8)))
    return body


def garden_cup():
    """Planter that hangs on the pool's left wall, under the trough's spout."""
    z0 = POOL_TOP_Z + 1
    cx = (CUP_X0 + CUP_X1) / 2
    body = box((cx, 0, z0 + CUP_H / 2), (CUP_X1 - CUP_X0, 2 * CUP_Y, CUP_H))
    cut(body, box((cx, 0, z0 + THIN_WALL + CUP_H / 2), (CUP_X1 - CUP_X0 - 2 * THIN_WALL, 2 * CUP_Y - 2 * THIN_WALL, CUP_H)))
    # hook over the wall (kept clear of the trough's leg)
    hx0, hx1 = CUP_X1 - 1, POOL_X0 + WALL + 2.1
    union(body, box(((hx0 + hx1) / 2, -5, POOL_TOP_Z + 1.5), (hx1 - hx0, 20, 3)))
    union(body, box((hx1 - 1, -5, POOL_TOP_Z - 3), (2, 20, 9)))
    return body


def post(x, z0, z1, axle_z):
    body = box((x, 0, (z0 + z1) / 2), (POST, POST, z1 - z0))
    union(body, box((x, 0, z0 + 1.5), (FOOT, FOOT, 3)))
    cut(body, x_hole(x, 0, axle_z, AXLE_D / 2 + CLR))
    return body


def paddle_wheel():
    x0, x1 = PW_X - PW_W / 2, PW_X + PW_W / 2
    zc = PADDLE_AXLE_Z
    body = cyl((x0, 0, zc), (x1, 0, zc), 10)
    union(body, cyl((x0, 0, zc), (x0 + 2, 0, zc), PW_R))      # side plates make
    union(body, cyl((x1 - 2, 0, zc), (x1, 0, zc), PW_R))      # closed buckets
    inner = PW_W - 4 + 1
    for i in range(PW_N):
        plate = box((PW_X, 0, zc + (9 + PW_R) / 2), (inner, 2, PW_R - 9))
        lip = box((PW_X, LIP_SIDE * LIP_LEN / 2, zc + PW_R - 1), (inner, LIP_LEN, 2))
        union(plate, lip)
        union(body, rotated(plate, 360.0 * i / PW_N, (1, 0, 0), (PW_X, 0, zc)))
    cut(body, x_hole(PW_X, 0, zc, AXLE_D / 2 + FIX, PW_W))
    return body


def upright_peg_gear(x, zc, n, r_disc, r_tip, phase_deg=0.0, pin_d=PIN_D):
    """Gear standing upright on a horizontal (X) axle, pegs pointing outward."""
    body = cyl((x - GEAR_T / 2, 0, zc), (x + GEAR_T / 2, 0, zc), r_disc)
    union(body, cyl((x - GEAR_T / 2 - 4, 0, zc), (x + GEAR_T / 2 + 4, 0, zc), 7))  # hub
    for i in range(n):
        a = math.radians(phase_deg + 360.0 * i / n)
        dy, dz = math.cos(a), math.sin(a)
        union(body, cyl((x, (r_disc - 1) * dy, zc + (r_disc - 1) * dz),
                        (x, r_tip * dy, zc + r_tip * dz), pin_d / 2))
    cut(body, x_hole(x, 0, zc, AXLE_D / 2 + FIX))
    return body


def crown_peg_gear(zface, n, rp, r_disc, pegs_down, phase_deg, pin_d=PIN_D, peg_len=PEG_LEN):
    """Flat gear on the vertical shaft, pegs pointing up or down."""
    if pegs_down:
        body = z_hole(0, 0, zface, zface + GEAR_T, r_disc)
        za, zb = zface - peg_len, zface + 0.5
        union(body, z_hole(0, 0, zface + GEAR_T - 0.5, zface + GEAR_T + 4, 9))  # hub
    else:
        body = z_hole(0, 0, zface - GEAR_T, zface, r_disc)
        za, zb = zface - 0.5, zface + peg_len
        union(body, z_hole(0, 0, zface - GEAR_T - 4, zface - GEAR_T + 0.5, 9))  # hub
    for i in range(n):
        a = math.radians(phase_deg + 360.0 * i / n)
        union(body, z_hole(rp * math.cos(a), rp * math.sin(a), za, zb, pin_d / 2))
    cut(body, z_hole(0, 0, zface - 30, zface + 30, SHAFT_D / 2 + FIX))
    return body


def shaft():
    return z_hole(0, 0, SHAFT_Z0, SHAFT_Z1, SHAFT_D / 2)


def shaft_support():
    body = box_span(BASIN_X1, 85, -BASIN_Y, BASIN_Y, 0, 4)          # base plate
    union(body, z_hole(0, 0, 3.5, 40, 12))                          # pedestal
    union(body, box((70, 0, 64), (POST, POST, 120)))                # post
    union(body, box((35, 0, 121), (70, 20, 6)))                     # arm
    union(body, z_hole(0, 0, 118, 124, 12))                         # arm ring
    # two hooks over the basin's right wall keep the support in place
    w_out = BASIN_X1                 # basin wall: x from w_out - WALL to w_out
    top = BASIN_H + CLR              # underside of the hook's top bar
    for hy in (-40, 40):
        union(body, box_span(w_out + CLR, w_out + CLR + 3, hy - 10, hy + 10, 3.5, top + 3))  # upright
        union(body, box_span(w_out - WALL - CLR - 2, w_out + CLR + 3, hy - 10, hy + 10, top, top + 3))  # top bar
        union(body, box_span(w_out - WALL - CLR - 2, w_out - WALL - CLR, hy - 10, hy + 10, top - 6, top + 3))  # inner lip
    cut(body, z_hole(0, 0, 20, 41, SHAFT_D / 2 + CLR))              # socket
    cut(body, z_hole(0, 0, 117, 125, SHAFT_D / 2 + CLR))            # bearing
    return body


def platform():
    body = z_hole(0, 0, PLATFORM_Z, PLATFORM_Z + 4, PLATFORM_R)
    union(body, z_hole(0, 0, PLATFORM_Z - 4, PLATFORM_Z + 0.5, 9))
    cut(body, z_hole(0, 0, PLATFORM_Z - 5, PLATFORM_Z + 5, SHAFT_D / 2 + FIX))
    return body


def cow():
    z = PLATFORM_Z + 4
    body = box((COW_R, 0, z + 14), (12, 30, 12))                   # body
    for dx in (-4, 4):
        for dy in (-11, 11):
            leg = max(3.0, A(MIN_LEG))
            union(body, box((COW_R + dx, dy, z + 4.25), (leg, leg, 8.5)))   # legs
    union(body, box((COW_R, 18, z + 21), (9, 9, 9)))               # head
    for dx in (-3, 3):
        sx = 1 if dx > 0 else -1
        union(body, cyl((COW_R + dx, 18, z + 25), (COW_R + dx + 2 * sx, 18, z + 29), max(1.0, A(MIN_HORN) / 2)))  # horns
    union(body, cyl((COW_R, -15, z + 18), (COW_R, -18, z + 10), max(1.0, A(MIN_HORN) / 2)))  # tail
    return body


def axle(x0, x1, z):
    return cyl((x0, 0, z), (x1, 0, z), AXLE_D / 2)


def crank():
    z = PADDLE_AXLE_Z
    body = box((AXLE1_X0 + 5, 0, z + 15), (4, 12, 42))
    union(body, cyl((AXLE1_X0 + 3.5, 0, z + 30), (AXLE1_X0 - 15, 0, z + 30), 3.5))
    cut(body, x_hole(AXLE1_X0 + 5, 0, z, AXLE_D / 2 + FIX))
    return body


def pot_drum():
    z = TOP_AXLE_Z
    body = cyl((DRUM_HUB_X0, 0, z), (DRUM_HUB_X1, 0, z), CORD_R + 3)        # hub flange
    union(body, cyl((DRUM_HUB_X1 - 0.5, 0, z), (DRUM_HUB_X1 + 8, 0, z), 7))  # boss
    ring = cyl((DRUM_RING_X0, 0, z), (DRUM_RING_X1, 0, z), CORD_R + 2)     # open-end flange
    cut(ring, cyl((DRUM_RING_X0 - 1, 0, z), (DRUM_RING_X1 + 1, 0, z), RUNG_R - RUNG_D / 2))
    union(body, ring)
    for i in range(RUNG_N):
        a = math.radians(360.0 * i / RUNG_N)
        y, dz = RUNG_R * math.cos(a), RUNG_R * math.sin(a)
        union(body, cyl((DRUM_RING_X0 + 0.5, y, z + dz), (DRUM_HUB_X0 + 0.5, y, z + dz), RUNG_D / 2))
    cut(body, cyl((DRUM_HUB_X0 - 1, 0, z), (DRUM_HUB_X1 + 9, 0, z), AXLE_D / 2 + FIX))
    return body


def trough():
    """Open channel inside the pot drum. It slopes gently down towards the
    open spout end, so the lifted water runs out into the garden cup."""
    z = TOP_AXLE_Z
    x0, x1 = -210.0, DRUM_HUB_X0 - 2          # from the spout end into the drum
    cx, L = (x0 + x1) / 2, x1 - x0
    tw = THIN_WALL
    body = box((cx, 0, z + 10), (L, 20, 12))
    # channel: open at the spout end (x0), closed at the drum end (x1)
    cut(body, box_span(x0 - 1, x1 - tw, -10 + tw, 10 - tw, z + 4 + tw, z + 20))
    # tilt it: the drum end stays put, the spout end drops
    body = rotated(body, -TROUGH_SLOPE, (0, 1, 0), (x1, 0, z + 4))
    # leg resting in the slot in the pool's left wall, up to the sloped underside
    leg_x = POOL_X0 + WALL / 2
    leg_z0 = POOL_TOP_Z - SLOT_DEPTH
    leg_top = z + 4 - (x1 - leg_x) * math.tan(math.radians(TROUGH_SLOPE)) + 0.5
    union(body, box_span(leg_x - (WALL - 2 * CLR) / 2, leg_x + (WALL - 2 * CLR) / 2,
                         TROUGH_LEG_Y - 2, TROUGH_LEG_Y + 2, leg_z0, leg_top))
    return body


def pot():
    """One pot of the chain. Its tab rests on the drum's rungs, the lug drops
    between two rungs, and the two cords run through holes in the tab."""
    z0 = 191.0
    tab_y0, tab_y1 = CORD_R, CORD_R + TAB_T          # tab rests on the rungs
    y_c = tab_y1 - 1 + POT_D / 2                     # pot body just outside the tab
    body = z_hole(POT_X, y_c, z0, z0 + POT_L, POT_D / 2)
    cut(body, z_hole(POT_X, y_c, z0 + POT_WALL, z0 + POT_L + 1, POT_D / 2 - POT_WALL))
    tab_w = (DRUM_HUB_X0 - DRUM_RING_X1) - 2         # fits between the flanges
    union(body, box_span(POT_X - tab_w / 2, POT_X + tab_w / 2, tab_y0, tab_y1, z0 + 5, z0 + 13))
    inset = max(2.0, A(CORD_HOLE / 2 + 1.0))         # keep at least 1 mm of plastic round each hole
    for dx in (-(tab_w / 2 - inset), tab_w / 2 - inset):
        cut(body, z_hole(POT_X + dx, CORD_Y, z0 + 4, z0 + 14, A(CORD_HOLE) / 2))   # cord holes
    # lug: drops between two rungs of the drum so the rungs push the chain round
    union(body, box_span(POT_X - 7, POT_X + 7, CORD_R - LUG_DEPTH, tab_y0 + 0.5, z0 + 5, z0 + 13))
    return body


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def add_part(root, design, name, body):
    """body may be one body, or a list of (body name, body) to keep in one component."""
    items = body if isinstance(body, list) else [(name, body)]
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = name
    parametric = design.designType == adsk.fusion.DesignTypes.ParametricDesignType
    bf = None
    if parametric:
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
    for i, (bname, b) in enumerate(items):
        if parametric:
            comp.bRepBodies.add(b, bf)
        else:
            comp.bRepBodies.add(b)
        try:
            comp.bRepBodies.item(i).name = bname
        except Exception:
            pass
    if parametric:
        bf.finishEdit()
    return occ


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('Open a Fusion design first, then run this script.')
            return
        root = design.rootComponent

        parts = [
            # static frame
            ('Basin', list(zip(('Basin - left half', 'Basin - right half'), basin_halves()))
                      if (BASIN_X1 - BASIN_X0) * SCALE > PRINT_BED - 15 else basin()),
            ('Pool', pool()),
            ('Post - paddle axle 1', post(PADDLE_POST_XS[0], WALL, PADDLE_AXLE_Z + 8, PADDLE_AXLE_Z)),
            ('Post - paddle axle 2', post(PADDLE_POST_XS[1], WALL, PADDLE_AXLE_Z + 8, PADDLE_AXLE_Z)),
            ('Post - top axle 1', post(TOP_POST_XS[0], POOL_FLOOR_Z + WALL, TOP_AXLE_Z + 10, TOP_AXLE_Z)),
            ('Post - top axle 2', post(TOP_POST_XS[1], POOL_FLOOR_Z + WALL, TOP_AXLE_Z + 10, TOP_AXLE_Z)),
            ('Shaft support', shaft_support()),
            ('Trough', trough()),
            ('Garden cup', garden_cup()),
            # group A - turns with the paddle wheel
            ('Paddle axle', axle(AXLE1_X0, AXLE1_X1, PADDLE_AXLE_Z)),
            ('Paddle wheel', paddle_wheel()),
            ('Lower upright gear', upright_peg_gear(G1_X, PADDLE_AXLE_Z, G1_N, G1_R_DISC, G1_R_TIP,
                                                     pin_d=LOWER_PIN_D)),
            ('Hand crank', crank()),
            # group B - turns with the vertical shaft
            ('Vertical shaft', shaft()),
            ('Lower crown gear', crown_peg_gear(C1_ZFACE, C1_N, C1_RP, C1_R_DISC, True, 180.0 / C1_N,
                                                 pin_d=LOWER_PIN_D, peg_len=C1_PEG_LEN)),
            ('Cow platform', platform()),
            ('Cow', cow()),
            ('Upper crown gear', crown_peg_gear(C2_ZFACE, C2_N, C2_RP, C2_R_DISC, False, 180.0 / C2_N)),
            # group C - turns with the pot drum
            ('Top axle', axle(AXLE2_X0, AXLE2_X1, TOP_AXLE_Z)),
            ('Upper upright gear', upright_peg_gear(G2_X, TOP_AXLE_Z, G2_N, G2_R_DISC, G2_R_TIP)),
            ('Pot drum', pot_drum()),
            ('Pot (print many)', pot()),
        ]
        for name, body in parts:
            add_part(root, design, name, body)

        # half-circle over the drum + two straight runs + a curve at the bottom of the same size
        wrap = 2 * RUNG_N * CORD_Y * math.sin(math.pi / RUNG_N)   # once round the drum's 8 sides
        loop = wrap + 2 * (TOP_AXLE_Z - (CHAIN_BOTTOM_Z + CORD_Y))
        n_pots = int(loop // POT_PITCH)    # round down, so the pots never touch the pool floor
        loop = n_pots * POT_PITCH          # whole number of pots, so the chain fits the rungs
        S = SCALE
        ui.messageBox(
            'Saqiya parts created at {:.0f}% scale ({} components).\n\n'
            'Rods: cut a {:.0f} mm rod to {:.0f} mm (paddle axle) and {:.0f} mm (top axle);\n'
            '      a {:.0f} mm rod to {:.0f} mm (vertical shaft).\n\n'
            'Chain loop length: about {:.0f} mm per cord (2 cords)\n'
            'Pots to print: {} (one every {:.1f} mm, to match the drum rungs)\n\n'
            'Next: ground the Basin, add revolute joints for the paddle axle (X), '
            'vertical shaft (Z) and top axle (X), then Motion Links:\n'
            '  paddle axle 360 deg -> shaft 120 deg\n'
            '  shaft 360 deg -> top axle 270 deg'.format(
                S * 100, len(parts), AXLE_ROD, (AXLE1_X1 - AXLE1_X0) * S, (AXLE2_X1 - AXLE2_X0) * S,
                SHAFT_ROD, (SHAFT_Z1 - SHAFT_Z0) * S, loop * S, n_pots, POT_PITCH * S))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
