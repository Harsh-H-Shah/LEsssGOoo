"""
Hardcoded F1 car build — rebuilt from photo reference.

Grid: width 16, depth 30, 8 layers.
  x = left-right (0..15). Symmetry axis between x=7 and x=8.
  y = front-to-back (0=front, 29=rear).
  rotation 0 = brick length along X.

Symmetry rules (rotation=0):
  2x4 at x=a  <->  2x4 at x=(12-a)    [spans 4 cols: a..a+3]
  2x2 at x=a  <->  2x2 at x=(14-a)    [spans 2 cols: a..a+1]

Top-down silhouette (front = top):

  y= 0- 3  FFFFFFFFFFFFFFFF   Front wing  full-width (x=0,4,8,12)
  y= 4- 5      BBBBBBBB       Nose/body   narrow (x=4,8)
  y= 6- 7  FFFFFFFFFFFFFFFF   Front AXLE  full-width  <-- wheel row
  y= 8-17      BBBBBBBB       Body        narrow (x=4,8) step-2 solid
  y=10-14      [cockpit]      Cockpit walls inside body rows
  y=18-19  RRRRRRRRRRRRRRRR   Rear  AXLE  full-width  <-- wheel row
  y=20-21      BBBBBBBB       Transition
  y=22-27  RRRRRRRRRRRRRRRR   Rear wing   full-width (x=0,4,8,12)

The axle rows (y=6, y=18) go full-width so the body and wheel extensions
are ONE continuous row — no floating islands.

Connectivity: every brick in layer N overlaps at least one brick in layer N-1.
All cases verified in comments.
"""

# ---------- helpers -----------------------------------------------------------
FW  = [0, 4,  8, 12]   # full-width positions (wings + axle rows)
BX  = [4, 8]            # narrow body x-positions
RW  = [0, 4,  8, 12]   # rear wing (same as FW)
# body y-positions: step-2 from y=4 to y=20, EXCLUDING y=6 and y=18
# (those two rows are handled by full-width axle rows)
BY_NARROW = [4, 8, 10, 12, 14, 16, 20]

def fw(y):  return [{"type":"2x4","x":x,"y":y,"rotation":0} for x in FW]
def rw(y):  return [{"type":"2x4","x":x,"y":y,"rotation":0} for x in RW]
def body(y):return [{"type":"2x4","x":x,"y":y,"rotation":0} for x in BX]
def ck(y):  # cockpit side walls: 2x2 symmetric pair
    # x=5 covers cols 5-6 (within body x=4 cols 4-7) -> supported
    # x=9 covers cols 9-10 (within body x=8 cols 8-11) -> supported
    return [{"type":"2x2","x":5,"y":y,"rotation":0},
            {"type":"2x2","x":9,"y":y,"rotation":0}]


HARDCODED_F1_LAYERS = [

    # ---- Layer 0: Ground (all on baseplate, all valid) -----------------------
    #
    # Front wing: y=0 and y=2   (rows 0-3, full 16 cols)
    # Nose:       y=4            (narrow)
    # FRONT AXLE: y=6            (full-width = body + wheel extensions, one row)
    # Body:       y=8..16 step-2 (narrow)
    # REAR AXLE:  y=18           (full-width = body + wheel extensions, one row)
    # Transition: y=20           (narrow)
    # Rear wing:  y=22, y=24, y=26  (full-width, 3 rows = 6 studs deep)
    [
        *fw(0), *fw(2),                  # front wing
        *body(4),                         # nose
        *fw(6),                           # front axle (full width)
        *body(8), *body(10), *body(12),   # body
        *body(14), *body(16),             # body
        *rw(18),                          # rear axle (full width)
        *body(20),                        # transition
        *rw(22), *rw(24), *rw(26),       # rear wing
    ],

    # ---- Layer 1: Bond layer — identical to layer 0 -------------------------
    # Every brick sits on its twin -> all attached. OK
    [
        *fw(0), *fw(2),
        *body(4),
        *fw(6),
        *body(8), *body(10), *body(12),
        *body(14), *body(16),
        *rw(18),
        *body(20),
        *rw(22), *rw(24), *rw(26),
    ],

    # ---- Layer 2: Front wing trims to 1 row; wheel rows become narrow body --
    # fw(0)          <- layer1 fw(0)                                   OK
    # body(4)        <- layer1 body(4)                                 OK
    # body(6) x=4    <- layer1 fw(6) x=4 (cols 4-7), overlap 4-7      OK
    # body(6) x=8    <- layer1 fw(6) x=8 (cols 8-11), overlap 8-11    OK
    # body(8..16)    <- layer1 same                                    OK
    # body(18) x=4   <- layer1 rw(18) x=4, overlap 4-7                OK
    # body(18) x=8   <- layer1 rw(18) x=8, overlap 8-11               OK
    # body(20)       <- layer1 body(20)                                OK
    # rw(24), rw(26) <- layer1 same                                    OK
    [
        *fw(0),
        *body(4), *body(6),
        *body(8), *body(10), *body(12),
        *body(14), *body(16), *body(18),
        *body(20),
        *rw(24), *rw(26),
    ],

    # ---- Layer 3: Cockpit side walls open at y=10,12,14 --------------------
    # body(4,6,8)    <- layer2 same                                    OK
    # ck(10) x=5 (cols 5-6) <- layer2 body(10) x=4 (cols 4-7), overlap OK
    # ck(10) x=9 (cols 9-10)<- layer2 body(10) x=8 (cols 8-11), overlap OK
    # ck(12), ck(14) same logic                                        OK
    # body(16,18,20) <- layer2 same                                    OK
    # rw(24,26)      <- layer2 same                                    OK
    [
        *body(4), *body(6), *body(8),
        *ck(10), *ck(12), *ck(14),
        *body(16), *body(18), *body(20),
        *rw(24), *rw(26),
    ],

    # ---- Layer 4: Cockpit narrows to y=10,12 --------------------------------
    # body(4,6,8)    <- layer3 same                                    OK
    # ck(10,12)      <- layer3 ck(10,12)                               OK
    # body(14) x=4   <- layer3 ck(14) x=5 (cols5-6) in body x=4(4-7) OK
    # body(14) x=8   <- layer3 ck(14) x=9 (cols9-10) in body x=8(8-11) OK
    # body(16,18,20) <- layer3 same                                    OK
    # rw(26)         <- layer3 rw(26)                                  OK
    [
        *body(4), *body(6), *body(8),
        *ck(10), *ck(12),
        *body(14), *body(16), *body(18), *body(20),
        *rw(26),
    ],

    # ---- Layer 5: Cockpit top cap — single row at y=10 ----------------------
    # body(4,6,8)    <- layer4 same                                    OK
    # ck(10)         <- layer4 ck(10)                                  OK
    # body(12) x=4   <- layer4 ck(12) x=5 (cols5-6) in x=4 (4-7)     OK
    # body(12) x=8   <- layer4 ck(12) x=9 (cols9-10) in x=8 (8-11)   OK
    # body(14..20)   <- layer4 same                                    OK
    # rw(26)         <- layer4 rw(26)                                  OK
    [
        *body(4), *body(6), *body(8),
        *ck(10),
        *body(12), *body(14), *body(16), *body(18), *body(20),
        *rw(26),
    ],

    # ---- Layer 6: Upper body only + rear wing peak --------------------------
    # body(10) x=4   <- layer5 ck(10) x=5 (cols5-6) in x=4 (4-7)     OK
    # body(10) x=8   <- layer5 ck(10) x=9 (cols9-10) in x=8 (8-11)   OK
    # body(12,14,16) <- layer5 same                                    OK
    # rw(26)         <- layer5 rw(26)                                  OK
    [
        *body(10), *body(12), *body(14), *body(16),
        *rw(26),
    ],

    # ---- Layer 7: Rear wing peak only ---------------------------------------
    # rw(26) <- layer6 rw(26)                                          OK
    [
        *rw(26),
    ],
]

_total_bricks = sum(len(layer) for layer in HARDCODED_F1_LAYERS)

HARDCODED_F1_METADATA = {
    "voxel_dimensions": [16, 30, 8],
    "total_bricks": _total_bricks,
    "attempts": 1,
}


def get_hardcoded_f1_build():
    """Return (layers, metadata) for the hardcoded F1 car."""
    return HARDCODED_F1_LAYERS, HARDCODED_F1_METADATA