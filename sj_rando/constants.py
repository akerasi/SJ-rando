"""ROM layout constants for Solar Jetman (NES, NTSC).

All offsets are offsets into the .nes *file* (i.e. they include the iNES
header). The game is patched directly; no IPS patches are used.

Each constant documents the vanilla value where known. Offsets are grouped
by subsystem; pairs/tuples mean "this value is written to every one of these
offsets" (the game keeps a compare copy or duplicates the routine).
"""

from typing import Dict, Tuple

# MD5 hashes of known-good vanilla ROM dumps ("filename hint": md5).
# Fill these in from your reference dump; generation refuses unknown ROMs
# unless validation is explicitly skipped.
KNOWN_ROM_HASHES: Dict[str, str] = {
    # No-Intro USA release (iNES 1.0, 262160 bytes)
    "Solar Jetman - Hunt for the Golden Warpship (USA)": "cb0b2214d0b86eb73546993993b898c2",
}

# Smallest ROM image that contains every offset this randomizer writes to.
# Used to sanity-check the input ROM when no hash is known.
MIN_ROM_SIZE = 0x3C3E0


# ---------------------------------------------------------------------------
# Astronaut physics
# ---------------------------------------------------------------------------
ASTRO_X_MAXSPEED: Tuple[int, int] = (0x3A25, 0x3A2E)        # vanilla 7 (effective ~3.56)
ASTRO_Y_UP_MAXSPEED: Tuple[int, int] = (0x3A8F, 0x3A98)     # vanilla 3
ASTRO_X_FRICTION = 0x4497                                    # vanilla 2
ASTRO_X_ACCEL = 0x44D9                                       # vanilla >= friction + 12
ASTRO_Y_UP_ACCEL: Tuple[int, int] = (0x454A, 0x4559)        # vanilla 20 / 30

# ---------------------------------------------------------------------------
# Rocket (pod) physics
# ---------------------------------------------------------------------------
ROCKET_X_MAXSPEED: Tuple[int, int] = (0x3B8A3, 0x3B8AC)     # vanilla 3
ROCKET_Y_MAXSPEED: Tuple[int, int] = (0x3B909, 0x3B912)     # vanilla 3 (shared w/ astronaut fall speed)
ROCKET_ACCEL_TABLE = 0x38866          # 8 bytes: 0x38866 (max) .. 0x3886E (unused/0)
ROCKET_ACCEL_VANILLA = 64             # vanilla max acceleration

# Weapon acceleration table (homing missile / warhead), 8 bytes starting here.
WARHEAD_ACCEL_TABLE = 0x3C3C2

# ---------------------------------------------------------------------------
# Fuel
# ---------------------------------------------------------------------------
FUEL_CONSUMPTION_THRUST = 0x386B7     # vanilla 2 (fuel used per press of A)
FUEL_CONSUMPTION_BOOST = 0x386AF      # vanilla 10 (double thruster)
START_FUEL = 0x7202                   # vanilla 0xE0 (x255 units)
FUEL_TANK_REFILL = 0x8589             # vanilla 0xE0
WALL_COLLISION_INVINCIBILITY = 0x11011  # vanilla 30 frames

# ---------------------------------------------------------------------------
# Gravity
# The game loads gravity with LDA #imm in two routines. Vanilla operand is
# 0xF8 (-8 as a signed value). The operand *is* the signed gravity value.
# ---------------------------------------------------------------------------
GRAVITY_OPERANDS: Tuple[int, ...] = (0x1040E, 0x107B4)
LDA_IMMEDIATE = 0xA9                  # 169: "LDA #imm"
GRAVITY_VANILLA = 0xF8

# ---------------------------------------------------------------------------
# Weapons (shop/usage costs, in crystals)
# ---------------------------------------------------------------------------
WEAPON_COST_HOMING_MISSILE = 0x4EBA   # homing missile
WEAPON_COST_SMARTBOMB = 0x4EBC
WEAPON_COST_TIMEBOMB = 0x4EBE
WEAPON_COST_WARHEAD = 0x4EBF          # multi warhead
WEAPON_COST_STARBULLET = 0x4EC1
WEAPON_COST_ANTIGRAVITY = 0x3ED7      # anti-gravity: cost per frame held
WARHEAD_LIFETIME = 0x4DC1             # frames a warhead stays on screen

# ---------------------------------------------------------------------------
# Palette (PPA upload table)
# ---------------------------------------------------------------------------
PALETTE_SCORE = (0x75E2, 0x753C)      # HUD score color
PALETTE_BARS = 0x75E3                 # HUD bars color
PALETTE_ROCKET_MAIN = (0x75D8, 0x75E1, 0x753B)  # rocket body + icon
PALETTE_ROCKET_SECONDARY = 0x75D7
PALETTE_TITLE_DOTS = 0x75AC           # title screen dots + jetpack fire

# ---------------------------------------------------------------------------
# Last level (escorting the golden warpship)
# ---------------------------------------------------------------------------
LASTLEVEL_ROCK_DAMAGE = 0x83F7        # vanilla 0x40
LASTLEVEL_OHKO_WALLS = (0x8403, 0x8404, 0x8405, 0x8406)

# ---------------------------------------------------------------------------
# Base (always-applied) code patches
# ---------------------------------------------------------------------------
# The pod/astronaut top-speed clamps are removed so speed randomization can
# exceed vanilla limits. NOP = 0xEA.
BASE_PATCH_DISABLE_MAX4: Dict[Tuple[int, int], int] = {
    (0x48D4, 0x48D6): 0xEA,           # pod speed clamp
    (0x4490, 0x4492): 0xEA,           # astronaut speed clamp
    (0x4C47, 0x4C6A): 0xEA,           # additional clamp routine
}
# New "vanilla" anchor speeds after the clamps are removed (see README).
BASE_PATCH_ANCHOR_SPEEDS: Dict[int, int] = {
    ASTRO_X_MAXSPEED[0]: 3,
    ASTRO_X_MAXSPEED[1]: 3,
    ASTRO_Y_UP_MAXSPEED[0]: 3,
    ASTRO_Y_UP_MAXSPEED[1]: 3,
}

# ---------------------------------------------------------------------------
# Mode patches
# ---------------------------------------------------------------------------
MODE_RECKLESS_DISABLE_OHKO: Dict[int, int] = dict.fromkeys(LASTLEVEL_OHKO_WALLS, 0xEA)
MODE_RECKLESS_DISABLE_FUELLOSS: Dict[int, int] = {
    0x11030: 0xEA, 0x11031: 0xEA, 0x11036: 0xEA, 0x11037: 0xEA,
}

MODE_LATERAL_SPRING_NOP: Dict[int, int] = {0x48A1 + i: 0xEA for i in range(9)}
# Gravity affecting X speed instead of Y (opcode surgery).
MODE_LATERAL_GRAVITY_X: Dict[int, int] = {
    0x388A6: 0x36,
    0x388BE: 0x86,
    0x388BF: 0xB8,
    0x388AD: 0xA1,
    0x388AE: 0xB8,
    0x388B2: 0x36,
    0x388B7: 0x36,
}

# Per-planet "mothership already fueled" flags (goldhunt mode).
MODE_GOLDHUNT_PLANET_FUEL: Tuple[int, ...] = (
    0x11A4A, 0x11E41, 0x11C93, 0x11A68, 0x11C2F, 0x11DC4, 0x11AD1,
    0x11CE8, 0x11EB9, 0x11D5B, 0x11F2C, 0x11B4E, 0x11BCB,
)
MODE_GOLDHUNT_FUEL_FLAG = 0x19

# Item slot offsets for planet fuel requirements (same table as planetad).
DISABLE_PLANET2_TIMED_ITEM: Dict[Tuple[int, int], int] = {(0x2A69, 0x2A8E): 0xEA}

# Shield fuel usage (two byte operands).
DISABLE_SHIELD_FUEL: Dict[int, int] = {0x49F0: 0x00, 0x49F1: 0x00}
