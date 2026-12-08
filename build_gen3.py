"""
DC Gen 3 concept - "pushed air" dry herb + concentrate pocket rig.

v4 (Matt, 12/8): water piece removed entirely, and the parts modelled properly
instead of as stand-in cylinders:
  - real wound coil: 6 turns of 2.4mm wire on a 20mm bore, with two leads
  - EDF style ducted turbo fan: spinner, 11 twisted blades, 7 stator vanes, motor can
  - proper 14mm MALE joint with a ground-glass taper and a bead
  - chamfered body with a knurled grip band, USB-C port and a fire button
  - herb bowl with a rim lip and a threaded collar

DRY SYSTEM. No water anywhere in or on the device. It ends in a 14mm male joint
and the customer's own glass goes on top, like every other DT setup.

CONVECTION ORDER: coil heats the BALLS, air crosses the hot balls first, the herb
bowl is never heated directly.

  air in -> blower -> straight 15mm duct -> ball bed (in the coil bore)
         -> screen -> herb bowl -> 14mm male top

Concept dimensions only. Nothing here is a production drawing.
"""
import math
import os
import cadquery as cq

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- dimensions
BODY_D, BODY_H, WALL = 62.0, 112.0, 2.5
# EDF-style ducted turbo fan, like the little handheld jet blowers.
# small rotor, very high rpm, stator vanes behind it to straighten the swirl.
FAN_OD, FAN_BORE, FAN_Z = 30.0, 26.0, 4.0
FAN_HUB_R, FAN_TIP_R = 5.0, 12.6
ROTOR_N, STATOR_N = 11, 7          # unequal on purpose, equal counts resonate
SPINNER_H, ROTOR_H, STATOR_H = 5.0, 9.0, 14.0
MOTOR_D, MOTOR_H = 13.0, 14.0   # concentric with the stator
TAIL_H = 5.0
FAN_H = SPINNER_H + ROTOR_H + STATOR_H + TAIL_H
DUCT_OD, DUCT_ID = 17.0, 15.0
DUCT_Z0, DUCT_Z1 = 44.0, 110.0
CONE_Z0, CONE_Z1 = 37.0, 44.0   # short and steep, so the cells can sit beside it
# TWO 18650s, one either side of the duct. 65mm is the real cell length.
BAT_D, BAT_Z0, BAT_H, BAT_X = 18.5, 44.5, 65.0, 18.2

Z0 = 110.0
BC_OD, BC_ID = 19.5, 15.0          # kept as the stack diameter: everything is this wide
# ceramic cup, drops into the metal chamber. the rubies sit in THIS.
# v5 (Matt, 12/8): the cup was twice as deep as the rubies, so it read half empty.
# same rubies, and the cup rim now comes down to the top of the ruby bed.
CUP_OD, CUP_ID, CUP_FLOOR = 19.5, 15.0, 2.0
CUP_Z = Z0

BALL_D = 2.0
BALL_LAYERS = 5                     # fixed, so the ruby count never changes with the cup
BALL_STEP = BALL_D * 0.86
BED_Z0 = Z0 + CUP_FLOOR + 0.2
BED_H = (BALL_LAYERS - 1) * BALL_STEP + BALL_D     # top of the top layer of rubies
CUP_H = round(CUP_FLOOR + 0.2 + BED_H + 0.1, 1)      # rim right at the rubies

# the coil only wraps the ruby bed, never up beside the herb bowl
COIL_BORE, COIL_WIRE, COIL_TURNS = 20.0, 2.4, 3
COIL_PITCH = 2.9
COIL_Z = BED_Z0
SCREEN_Z, SCREEN_T = CUP_Z + CUP_H, 2.6        # thicker, so the mesh actually reads
HB_OD, HB_ID = 19.5, 14.5                  # same diameter as the cup, never wider
# v6 (Matt, 12/8): about 3x more open space between the top rubies and the bud,
# and a shallower bud chamber so it doesn't have to be packed as tall.
HB_GAP, HB_FLOOR, HB_CAV = 9.4, 2.0, 5.5    # open skirt, perforated floor, bud cavity
HB_H = HB_GAP + HB_FLOOR + HB_CAV
HB_Z = SCREEN_Z + SCREEN_T
HB_FLOOR_TOP = HB_Z + HB_GAP + HB_FLOOR      # the bud starts here
HERB_H = 4.5
TOP_Z, TOP_H = HB_Z + HB_H, 6.0
J_BASE_D, J_TIP_D, J_ID, J_H = 14.5, 13.6, 10.0, 22.0   # 14mm male, real taper
J_Z = TOP_Z + TOP_H

parts = {}


def safe_fillet(wp, selector, r):
    """fillets blow up on busy solids, and a missing fillet is not worth a crash"""
    try:
        return wp.edges(selector).fillet(r)
    except Exception:
        return wp


# ---------------------------------------------------------------- body
body = (
    cq.Workplane("XY").circle(BODY_D / 2).extrude(BODY_H)
    .faces(">Z").workplane().circle(BODY_D / 2 - WALL).cutBlind(-(BODY_H - WALL))
)
# fillet LAST: filleting first makes every later boolean on this shell fail
# intake slots, rounded ends, three of them around the base.
# the tool has to START OUTSIDE the solid and pass clean through. starting it on the
# centre plane made the boolean fail and silently merged the tool into the body.
def fits_body(wp):
    """a cut must never grow the part. if it did, the boolean failed."""
    b = wp.val().BoundingBox()
    lim = BODY_D / 2 + 1.0
    return (abs(b.xmin) < lim and abs(b.xmax) < lim
            and abs(b.ymin) < lim and abs(b.ymax) < lim)


# intake slots. slot2D on a rotated workplane kept merging the tool into the body
# instead of removing it, so these are plain global boxes, cut one at a time and
# each one verified. a slot that will not cut cleanly is skipped, never merged.
for ang in (0, 60, 120):
    tool = (
        cq.Workplane("XY").box(16.0, 2 * BODY_D, 3.4, centered=True)
        .translate((0, 0, 9.0))
        .rotate((0, 0, 0), (0, 0, 1), ang)
    )
    trial = body.cut(tool)
    if fits_body(trial):
        body = trial
    else:
        print(f"  ! intake slot at {ang} deg would not cut cleanly, skipped")

# knurled grip band
knurl = None
for i in range(48):
    a = i * (360 / 48)
    cut = (
        cq.Workplane("XY").workplane(offset=64).rect(1.1, 1.1).extrude(16)
        .translate((BODY_D / 2, 0, 0)).rotate((0, 0, 0), (0, 0, 1), a)
    )
    knurl = cut if knurl is None else knurl.union(cut)
body = body.cut(knurl)

# USB-C port and a fire button, so it reads as a device and not a tube
# USB-C port, one wall only
_usb = (
    cq.Workplane("XY").box(9.2, 14.0, 3.4, centered=True)
    .translate((0, -(BODY_D / 2 - 3.0), 24.0))
)
_cut = body.cut(_usb)
if fits_body(_cut):
    body = _cut
else:
    print("  ! USB port would not cut cleanly, skipped")
body = safe_fillet(body, ">Z or <Z", 1.6)
parts["body"] = body

# build it on axis then lay it on its side against the shell, which is far more
# predictable than guessing a YZ workplane's local axes
_btn = cq.Workplane("XY").circle(5.0).extrude(2.0)
_btn = _btn.rotate((0, 0, 0), (0, 1, 0), 90).translate((BODY_D / 2 - 0.8, 0, 86.0))
parts["button"] = _btn

# ---------------------------------------------------------------- ducted turbo fan
# spinner -> rotor -> stator vanes -> motor can -> tail cone, inside a tight shroud
ROTOR_Z  = FAN_Z + SPINNER_H
STATOR_Z = ROTOR_Z + ROTOR_H

shroud = (
    cq.Workplane("XY").workplane(offset=FAN_Z).circle(FAN_OD / 2).extrude(FAN_H)
    .faces(">Z").workplane().circle(FAN_BORE / 2).cutThruAll()
)
# bellmouth inlet, the rounded lip these things always have
shroud = safe_fillet(shroud, "<Z", 1.6)

# spinner nose cone at the inlet
spinner = (
    cq.Workplane("XY").workplane(offset=FAN_Z).circle(1.2)
    .workplane(offset=SPINNER_H).circle(FAN_HUB_R).loft()
)

rotor_hub = cq.Workplane("XY").workplane(offset=ROTOR_Z).circle(FAN_HUB_R).extrude(ROTOR_H)
rotor = spinner.union(rotor_hub)

# blades, twisted: steep pitch at the hub, flatter at the tip, same as a real EDF
SEGS = 3
for i in range(ROTOR_N):
    a = i * (360.0 / ROTOR_N)
    for sdx in range(SEGS):
        r0 = FAN_HUB_R + (FAN_TIP_R - FAN_HUB_R) * sdx / SEGS
        r1 = FAN_HUB_R + (FAN_TIP_R - FAN_HUB_R) * (sdx + 1) / SEGS
        rmid, span = (r0 + r1) / 2, (r1 - r0) + 0.25
        pitch = 48 - 22 * (sdx / max(1, SEGS - 1))     # 48 deg at the root, 26 at the tip
        seg = (
            cq.Workplane("XY").workplane(offset=ROTOR_Z + ROTOR_H / 2)
            .box(span, 1.15, ROTOR_H * 0.92, centered=True)
            .translate((rmid, 0, 0))
            .rotate((rmid, 0, 0), (rmid, 0, 1), 90 - pitch)
            .rotate((0, 0, 0), (0, 0, 1), a)
        )
        rotor = rotor.union(seg)
parts["fan"] = rotor

# stator: straightener vanes carrying the motor can, then a tail cone
motor = cq.Workplane("XY").workplane(offset=STATOR_Z).circle(MOTOR_D / 2).extrude(MOTOR_H)
motor = safe_fillet(motor, ">Z", 2.0)
tail = (
    cq.Workplane("XY").workplane(offset=STATOR_Z + MOTOR_H).circle(MOTOR_D / 2)
    .workplane(offset=TAIL_H).circle(1.0).loft()
)
stator = motor.union(tail)
for i in range(STATOR_N):
    a = i * (360.0 / STATOR_N)
    vane = (
        cq.Workplane("XY").workplane(offset=STATOR_Z)
        .box(FAN_BORE / 2 - MOTOR_D / 2 + 1.0, 1.3, STATOR_H, centered=True)
        .translate(((FAN_BORE / 2 + MOTOR_D / 2) / 2, 0, STATOR_H / 2))
        .rotate(((FAN_BORE / 2 + MOTOR_D / 2) / 2, 0, 0),
                ((FAN_BORE / 2 + MOTOR_D / 2) / 2, 0, 1), 14)   # slight counter-swirl
        .rotate((0, 0, 0), (0, 0, 1), a)
    )
    stator = stator.union(vane)
parts["stator"] = stator
parts["fanshroud"] = shroud

# ---------------------------------------------------------------- straight wide duct
cone = (
    cq.Workplane("XY").workplane(offset=CONE_Z0).circle(FAN_BORE / 2)
    .workplane(offset=CONE_Z1 - CONE_Z0).circle(DUCT_OD / 2).loft()
)
cone = cone.cut(
    cq.Workplane("XY").workplane(offset=CONE_Z0).circle(FAN_BORE / 2 - 1.6)
    .workplane(offset=CONE_Z1 - CONE_Z0).circle(DUCT_ID / 2).loft()
)
duct = (
    cq.Workplane("XY").workplane(offset=DUCT_Z0).circle(DUCT_OD / 2).extrude(DUCT_Z1 - DUCT_Z0)
    .faces(">Z").workplane().circle(DUCT_ID / 2).cutThruAll()
)
parts["duct"] = duct.union(cone)

cells = None
for sx in (BAT_X, -BAT_X):
    c = safe_fillet(
        cq.Workplane("XY").workplane(offset=BAT_Z0).circle(BAT_D / 2).extrude(BAT_H),
        ">Z or <Z", 1.2
    ).translate((sx, 0, 0))
    cells = c if cells is None else cells.union(c)
parts["battery"] = cells

# ---------------------------------------------------------------- ceramic cup
# the rubies sit in this. air comes up through the holes in its floor.
cup = (
    cq.Workplane("XY").workplane(offset=CUP_Z).circle(CUP_OD / 2).extrude(CUP_H)
    .faces(">Z").workplane().circle(CUP_ID / 2).cutBlind(-(CUP_H - CUP_FLOOR))
)
_holes = cq.Workplane("XY").workplane(offset=CUP_Z).polarArray(5.2, 0, 360, 9).circle(0.95).extrude(CUP_FLOOR)
_holes = _holes.union(cq.Workplane("XY").workplane(offset=CUP_Z).circle(0.85).extrude(CUP_FLOOR))
_holes = _holes.union(
    cq.Workplane("XY").workplane(offset=CUP_Z).polarArray(2.7, 20, 360, 5).circle(0.8).extrude(CUP_FLOOR)
)
cup = cup.cut(_holes)
cup = safe_fillet(cup, ">Z", 0.4)
parts["ceramiccup"] = cup

# ---------------------------------------------------------------- wound coil + leads
coil = None
for t in range(COIL_TURNS):
    z = COIL_Z + COIL_WIRE / 2 + t * COIL_PITCH
    ring = cq.Solid.makeTorus(COIL_BORE / 2 + COIL_WIRE / 2, COIL_WIRE / 2,
                              cq.Vector(0, 0, z), cq.Vector(0, 0, 1))
    w = cq.Workplane("XY").newObject([ring])
    coil = w if coil is None else coil.union(w)
for lead_a in (-16, 16):
    lead = (
        cq.Workplane("XY").workplane(offset=COIL_Z - 16).circle(COIL_WIRE / 2).extrude(18)
        .translate((COIL_BORE / 2 + COIL_WIRE / 2, 0, 0))
        .rotate((0, 0, 0), (0, 0, 1), lead_a)
    )
    coil = coil.union(lead)
parts["coil"] = coil

parts["heatshell"] = (
    cq.Workplane("XY").workplane(offset=COIL_Z).circle(CUP_OD / 2 + 0.45).extrude(COIL_TURNS * COIL_PITCH)
    .faces(">Z").workplane().circle(CUP_OD / 2 - 0.2).cutThruAll()
)

# ---------------------------------------------------------------- ball bed
_ball_solids = []
layer, z = 0, BED_Z0 + BALL_D / 2
import random as _rnd
_rnd.seed(7)
for _ in range(BALL_LAYERS):
    for ring_r, cnt in ((6.0, 12), (3.8, 8), (1.7, 4), (0.0, 1)):
        for i in range(cnt):
            a = math.radians(i * (360.0 / cnt) + layer * 17)
            x, y = ring_r * math.cos(a), ring_r * math.sin(a)
            _ball_solids.append(
                cq.Solid.makeSphere(BALL_D / 2, cq.Vector(x, y, z), angleDegrees1=-90)
            )
    layer += 1
    z += BALL_STEP
parts["balls"] = cq.Workplane("XY").newObject([cq.Compound.makeCompound(_ball_solids)])

# ---------------------------------------------------------------- screen, real mesh
screen = cq.Workplane("XY").workplane(offset=SCREEN_Z).circle(CUP_OD / 2).extrude(SCREEN_T)
# square openings on a coarse pitch read as a real mesh; tiny round holes just looked solid
_cuts = []
pitch, hole = 2.4, 1.6
n = int(CUP_ID / pitch) + 2
for ix in range(-n, n + 1):
    for iy in range(-n, n + 1):
        x, y = ix * pitch, iy * pitch
        if math.hypot(x, y) > CUP_ID / 2 - 1.2:
            continue
        _cuts.append(
            cq.Workplane("XY").workplane(offset=SCREEN_Z).center(x, y)
            .rect(hole, hole).extrude(SCREEN_T).val()
        )
if _cuts:
    screen = screen.cut(cq.Workplane("XY").newObject([cq.Compound.makeCompound(_cuts)]))
parts["screen"] = screen

# ---------------------------------------------------------------- herb bowl
herbbowl = (
    cq.Workplane("XY").workplane(offset=HB_Z).circle(HB_OD / 2).extrude(HB_H)
    .faces(">Z").workplane().circle(HB_ID / 2).cutBlind(-HB_CAV)
)
# open skirt under the floor: the hot air gap between the rubies and the bud
herbbowl = herbbowl.cut(
    cq.Workplane("XY").workplane(offset=HB_Z).circle(HB_ID / 2).extrude(HB_GAP)
)
# perforated floor the bud sits on
_fz = HB_Z + HB_GAP
_fh = []
for ix in range(-4, 5):
    for iy in range(-4, 5):
        x, y = ix * 2.2, iy * 2.2
        if math.hypot(x, y) > HB_ID / 2 - 1.4:
            continue
        _fh.append(cq.Workplane("XY").workplane(offset=_fz).center(x, y)
                   .rect(1.3, 1.3).extrude(HB_FLOOR).val())
herbbowl = herbbowl.cut(cq.Workplane("XY").newObject([cq.Compound.makeCompound(_fh)]))
# rim lip and a threaded collar at the base, so it looks like it screws on
herbbowl = herbbowl.union(
    cq.Workplane("XY").workplane(offset=HB_Z + HB_H - 1.6).circle(HB_OD / 2).extrude(1.6)
)
for i in range(7):
    gz = HB_Z + 1.0 + i * 1.1
    groove = cq.Solid.makeTorus(HB_OD / 2, 0.35, cq.Vector(0, 0, gz), cq.Vector(0, 0, 1))
    herbbowl = herbbowl.cut(cq.Workplane("XY").newObject([groove]))
herbbowl = safe_fillet(herbbowl, ">Z", 0.5)
parts["herbbowl"] = herbbowl

# ground flower: a pile of irregular chunks, not a smooth cylinder
_rnd.seed(21)
_chunks = []
_r_max = HB_ID / 2 - 0.6
for _ in range(240):
    a = _rnd.uniform(0, 6.2832)
    rr = _r_max * math.sqrt(_rnd.uniform(0, 1)) * 0.96
    x, y = rr * math.cos(a), rr * math.sin(a)
    z = HB_FLOOR_TOP + 0.6 + _rnd.uniform(0, HERB_H - 1.6)
    sx, sy, sz = (_rnd.uniform(0.9, 2.1) for _ in range(3))
    c = (cq.Workplane("XY").box(sx, sy, sz, centered=True)
         .rotate((0, 0, 0), (0, 0, 1), _rnd.uniform(0, 90))
         .rotate((0, 0, 0), (1, 0, 0), _rnd.uniform(0, 60))
         .translate((x, y, z)))
    _chunks.append(c.val())
parts["herb"] = cq.Workplane("XY").newObject([cq.Compound.makeCompound(_chunks)])

# ---------------------------------------------------------------- 14mm male top
top = (
    cq.Workplane("XY").workplane(offset=TOP_Z).circle(HB_OD / 2).extrude(TOP_H)
)
# the taper: ground glass joints are not straight cylinders
taper = (
    cq.Workplane("XY").workplane(offset=J_Z).circle(J_BASE_D / 2)
    .workplane(offset=J_H).circle(J_TIP_D / 2).loft()
)
bead = cq.Solid.makeTorus(J_BASE_D / 2 + 0.6, 1.0, cq.Vector(0, 0, J_Z + 1.4), cq.Vector(0, 0, 1))
top = top.union(taper).union(cq.Workplane("XY").newObject([bead]))
top = top.faces(">Z").workplane().circle(J_ID / 2).cutThruAll()
top = safe_fillet(top, ">Z", 0.4)
parts["top"] = top

# ---------------------------------------------------------------- export
for name, wp in parts.items():
    path = os.path.join(OUT, f"{name}.stl")
    tol = 0.25 if name == "balls" else 0.04
    cq.exporters.export(wp, path, tolerance=tol, angularTolerance=0.35)
    print(f"wrote {name}.stl {os.path.getsize(path)}")

print("\nkey heights (CAD Z):")
print(f"  turbo fan     {FAN_Z:.0f} -> {FAN_Z + FAN_H:.0f}   EDF style, {FAN_OD}mm shroud, {ROTOR_N} blades / {STATOR_N} vanes")
print(f"  2x 18650      {BAT_Z0:.0f} -> {BAT_Z0 + BAT_H:.0f}   centres at x = +/-{BAT_X}, body OD {BODY_D:.0f}")
print(f"  straight duct {DUCT_Z0:.0f} -> {DUCT_Z1:.0f}   bore {DUCT_ID:.0f}mm")
print(f"  coil          {COIL_Z:.1f} -> {COIL_Z + COIL_TURNS * COIL_PITCH:.1f}   {COIL_TURNS} turns on a {COIL_BORE:.0f}mm bore")
print(f"  ceramic cup   {CUP_Z:.1f} -> {CUP_Z + CUP_H:.1f}   OD {CUP_OD}  = the heater, nothing wider")
print(f"  ruby bed      {BED_Z0:.1f} -> {BED_Z0 + BED_H:.1f}   {len(_ball_solids)} rubies")
print(f"  herb          {HB_FLOOR_TOP:.1f} -> {HB_FLOOR_TOP + HERB_H:.1f}   gap above rubies {HB_FLOOR_TOP - BED_Z0 - BED_H:.1f}mm")
print(f"  14mm male     {J_Z:.1f} -> {J_Z + J_H:.1f}   taper {J_BASE_D} to {J_TIP_D}")
print("  no water piece. dry device, their glass goes on top.")
