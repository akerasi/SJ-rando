"""Physics/palette/weapon randomizers.

Every function takes a mutable ROMImage plus a dedicated random.Random
instance (never the global `random` module) and returns a dict describing
what was chosen, for spoiler output and debugging.
"""

from __future__ import annotations

import random
from typing import Dict, List

from . import constants as C
from .rom import ROMImage


def nescolors() -> List[int]:
    """NES palette entries that are safe to use (skips blacks/transparents)."""
    colors = list(range(0x01, 0x0D))
    colors += list(range(0x11, 0x1D))
    colors += list(range(0x21, 0x2D))
    colors += list(range(0x31, 0x3D))
    return colors


def _secondary_color(index: int, colors: List[int], rng: random.Random) -> int:
    """Original getnewcolor algorithm: pick a hue-family neighbor, wrapped."""
    if index < 13:
        return rng.randint(-2, 2) + rng.randint(1, 2) * 12 + index % len(colors)
    return rng.randint(-2, 2) + 12 + index % len(colors)


def accel_distribution(rng: random.Random) -> List[int]:
    """Rocket acceleration curve shape: vanilla, reversed, or linearized."""
    delta_acceleration = [12, 12, 11, 10, 8, 6, 3, 2]
    options = (
        delta_acceleration,
        list(reversed(delta_acceleration)),
        [8] * 8,
    )
    chosen = rng.choice(options)
    prefix = []
    total = 0
    for delta in chosen:
        total += delta
        prefix.append(total)
    return prefix


def warhead_accel_distribution(rng: random.Random) -> List[int]:
    return rng.choice(([0, 20, 32], [0, 16, 32], [0, 12, 32]))


def astro_randomizer(rom: ROMImage, rng: random.Random) -> Dict[str, int]:
    """Randomize astronaut top speeds, friction/accel and jetpack power."""
    chosen: Dict[str, int] = {}

    x_max = rng.randint(3, 10)
    for offset in C.ASTRO_X_MAXSPEED:
        rom[offset] = x_max
    chosen["astro_x_maxspeed"] = x_max

    y_up_max = rng.randint(3, 8)  # 9-10 overshoot the screens
    for offset in C.ASTRO_Y_UP_MAXSPEED:
        rom[offset] = y_up_max
    chosen["astro_y_up_maxspeed"] = y_up_max

    # Acceleration minus friction must stay >= 12 for a playable feel.
    friction = rng.randint(0, 255 - 12)
    rom[C.ASTRO_X_FRICTION] = friction
    accel = rng.randint(friction + 12, 255)
    rom[C.ASTRO_X_ACCEL] = accel
    chosen["astro_x_friction"] = friction
    chosen["astro_x_accel"] = accel

    jetpack = rng.randint(22, 0xFF)
    for offset in C.ASTRO_Y_UP_ACCEL:
        rom[offset] = jetpack
    chosen["astro_jetpack_power"] = jetpack
    return chosen


def rocket_randomizer(rom: ROMImage, rng: random.Random) -> Dict[str, int]:
    """Randomize rocket top speed and its acceleration curve."""
    chosen: Dict[str, int] = {}

    speed = rng.randint(3, 8)  # 8 = fast but readable even on the worst pod
    for offset in C.ROCKET_X_MAXSPEED + C.ROCKET_Y_MAXSPEED:
        rom[offset] = speed
    chosen["rocket_maxspeed"] = speed

    # Minimum max-acceleration scales with speed so higher speed stays usable.
    max_accel = rng.randint(int(22 * speed - 46), 255)
    distribution = accel_distribution(rng)
    ratio = max_accel / C.ROCKET_ACCEL_VANILLA
    rom[C.ROCKET_ACCEL_TABLE] = max_accel
    for i in range(1, 8):  # 0x38867..0x3886D, table entry 0x3886E stays 0
        rom[C.ROCKET_ACCEL_TABLE + i] = min(int(distribution[-1 - i] * ratio), 255)
    # The second half of the table is the mirror (8-directional thrust).
    # Older versions left it vanilla, causing asymmetric acceleration;
    # mirror the new values so every direction gets the new curve.
    for j in range(1, 8):  # 0x3886F..0x38875 mirror of 0x3886D..0x38867
        rom[C.ROCKET_ACCEL_TABLE + 8 + j] = rom[C.ROCKET_ACCEL_TABLE + 8 - j]
    chosen["rocket_max_accel"] = max_accel
    chosen["rocket_accel_curve"] = ",".join(map(str, distribution))
    return chosen


def fuel_randomizer(rom: ROMImage, rng: random.Random) -> Dict[str, int]:
    """Randomize fuel consumption, capacity and collision invincibility."""
    chosen: Dict[str, int] = {}

    consumption = rng.randint(0, 254)  # 0 = free fuel
    rom[C.FUEL_CONSUMPTION_THRUST] = consumption
    boost = rng.randint(consumption, 255)  # boost never cheaper than thrust
    rom[C.FUEL_CONSUMPTION_BOOST] = boost
    chosen["fuel_consumption"] = consumption
    chosen["boost_consumption"] = boost

    start_fuel = rng.randint(1, 255)
    rom[C.START_FUEL] = start_fuel
    refill = rng.randint(start_fuel, 255)  # tanks refill >= one full bar
    rom[C.FUEL_TANK_REFILL] = refill
    chosen["start_fuel"] = start_fuel
    chosen["fuel_tank_refill"] = refill

    invincibility = rng.randint(1, 255)  # frames of grace after wall hits
    rom[C.WALL_COLLISION_INVINCIBILITY] = invincibility
    chosen["invincibility_frames"] = invincibility
    return chosen


def gravity_randomizer(rom: ROMImage, rng: random.Random) -> Dict[str, int]:
    """Randomize planet gravity (signed byte, vanilla -8).

    Kept deliberately mild: near-zero gravity makes navigation and
    item retrieval tedious, strong gravity makes caves un-floatable.
    """
    gravity = rng.randint(-16, 2)
    operand = gravity & 0xFF
    for offset in C.GRAVITY_OPERANDS:
        rom[offset - 1] = C.LDA_IMMEDIATE  # LDA #imm (vanilla already is)
        rom[offset] = operand
    return {"gravity": gravity}


def weapon_randomizer(rom: ROMImage, rng: random.Random) -> Dict[str, int]:
    """Randomize weapon crystal costs and warhead lifetime.

    Costs stay inside what planets actually award so seeds don't become
    softlocked against the shop.
    """
    chosen: Dict[str, int] = {}

    costs = {
        C.WEAPON_COST_HOMING_MISSILE: rng.randint(1, 24),
        C.WEAPON_COST_SMARTBOMB: rng.randint(1, 24),
        C.WEAPON_COST_TIMEBOMB: rng.randint(1, 24),
        C.WEAPON_COST_WARHEAD: rng.randint(1, 24),
        C.WEAPON_COST_STARBULLET: rng.randint(1, 24),
        C.WEAPON_COST_ANTIGRAVITY: rng.randint(1, 8),  # per-frame drain, keep cheap
    }
    for offset, value in costs.items():
        rom[offset] = value

    lifetime = rng.randint(30, 120)  # short enough not to lag, long enough to use
    rom[C.WARHEAD_LIFETIME] = lifetime

    distribution = warhead_accel_distribution(rng)
    rom[C.WARHEAD_ACCEL_TABLE] = 0
    rom[C.WARHEAD_ACCEL_TABLE + 2] = rng.randint(8, 64)
    rom[C.WARHEAD_ACCEL_TABLE + 1] = int(distribution[1] * (rom[C.WARHEAD_ACCEL_TABLE + 2] / distribution[2]))
    for i, src in ((3, 1), (4, 0), (5, 1), (6, 2), (7, 1)):
        rom[C.WARHEAD_ACCEL_TABLE + i] = rom[C.WARHEAD_ACCEL_TABLE + src]

    chosen["weapon_costs"] = ",".join(map(str, costs.values()))
    chosen["warhead_lifetime"] = lifetime
    return chosen


def palette_randomizer(rom: ROMImage, rng: random.Random) -> Dict[str, int]:
    """Randomize HUD and rocket colors, keeping rocket shades coherent."""
    chosen: Dict[str, int] = {}
    colors = nescolors()

    score = rng.choice(colors)
    for offset in C.PALETTE_SCORE:
        rom[offset] = score
    bars = rng.choice(colors)
    rom[C.PALETTE_BARS] = bars

    main = rng.choice(colors[:27])
    for offset in C.PALETTE_ROCKET_MAIN:
        rom[offset] = main
    secondary_index = colors.index(main)
    rom[C.PALETTE_ROCKET_SECONDARY] = colors[
        _secondary_color(secondary_index, colors, rng) % len(colors)
    ]

    rom[C.PALETTE_TITLE_DOTS] = rng.choice(colors)
    chosen["score_color"] = score
    chosen["bars_color"] = bars
    chosen["rocket_color"] = main
    return chosen
