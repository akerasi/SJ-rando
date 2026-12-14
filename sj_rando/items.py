"""Item values and the per-planet item slot tables.

Each planet lays out its items as a fixed list of ROM offsets (PLANET_OFFSETS)
filled with fixed vanilla item values (VANILLA_PLANET_ITEMS, same order). The
item randomizer shuffles the values within a planet; the Archipelago world
replaces the values with AP-placed items instead.
"""

from enum import IntEnum
from typing import Dict, List


class ItemValue(IntEnum):
    LIFE = 0x01                     # extra life
    CRASH = 0x02                    # "pod crash" penalty item
    SHIELD = 0x03
    BOOSTER = 0x04
    POINTS = 0x05
    MAP = 0x06
    POINTS2 = 0x09                  # bigger points award
    FUEL = 0x0A                     # small fuel pickup
    FUEL_TANK = 0x0B                # big fuel refill
    RADIO = 0x0C                    # radio (reveals map info)
    CRYSTAL = 0x0F                  # currency (small)
    CRYSTAL2 = 0x10                 # currency (large)
    WARP = 0x11                     # warp piece (mothership repair)
    GWARP = 0x12                    # golden warpship piece (one per planet)
    GOLDEN_SHIP = 0x13              # the assembled golden warpship
    LVL2WARP = 0x1A                 # planet 2 special warp (middle section)
    MINIGAME = 0x1B

    # Unused/uncertain values: 0x07, 0x08 render garbled sprites; 0x18 appears
    # to be part of a fuel range. Do not place these in slots.


# Convenience aliases kept for readability at call sites.
life = ItemValue.LIFE
crash = ItemValue.CRASH
shield = ItemValue.SHIELD
booster = ItemValue.BOOSTER
points = ItemValue.POINTS
points2 = ItemValue.POINTS2
map = ItemValue.MAP
fuel = ItemValue.FUEL
fueltank = ItemValue.FUEL_TANK
radio = ItemValue.RADIO
crystal = ItemValue.CRYSTAL
crystal2 = ItemValue.CRYSTAL2
warp = ItemValue.WARP
gwarp = ItemValue.GWARP
goldenship = ItemValue.GOLDEN_SHIP
lvl2warp = ItemValue.LVL2WARP
minigame = ItemValue.MINIGAME

# Item slot ROM offsets, keyed by planet number (as string, 1-13).
PLANET_OFFSETS: Dict[str, List[int]] = {
    "1": [0x11A4F, 0x11A54, 0x11A59, 0x11A5E, 0x11A63],

    "2": [0x11E46, 0x11E4B, 0x11E50, 0x11E55, 0x11E5A,
          0x11E5F, 0x11E64, 0x11E69, 0x11E6E, 0x11E73,
          0x11E78, 0x11E7D, 0x11E82, 0x11E87, 0x11E8C,
          0x11E91, 0x11E96, 0x11E9B, 0x11EAA, 0x11EAF,
          0x11EB4],

    "3": [0x11C98, 0x11C9D, 0x11CA2, 0x11CA7, 0x11CAC,
          0x11CB1, 0x11CB6, 0x11CBB, 0x11CC0, 0x11CC5,
          0x11CCA, 0x11CCF, 0x11CD4, 0x11CD9, 0x11CDE,
          0x11CE3],

    "4": [0x11A6D, 0x11A72, 0x11A77, 0x11A7C, 0x11A81,
          0x11A86, 0x11A8B, 0x11A90, 0x11A95, 0x11A9A,
          0x11A9F, 0x11AA4, 0x11AA9, 0x11AAE, 0x11AB3,
          0x11AB8, 0x11ABD, 0x11AC2, 0x11AC7, 0x11ACC],

    "5": [0x11C34, 0x11C39, 0x11C3E, 0x11C43, 0x11C48,
          0x11C4D, 0x11C52, 0x11C57, 0x11C5C, 0x11C61,
          0x11C66, 0x11C6B, 0x11C70, 0x11C75, 0x11C7A,
          0x11C7F, 0x11C84, 0x11C89, 0x11C8E],

    "6": [0x11DC9, 0x11DCE, 0x11DD3, 0x11DD8, 0x11DDD,
          0x11DE2, 0x11DE7, 0x11DEC, 0x11DF1, 0x11DF6,
          0x11DFB, 0x11E00, 0x11E05, 0x11E0A, 0x11E0F,
          0x11E14, 0x11E19, 0x11E1E, 0x11E23, 0x11E28,
          0x11E2D, 0x11E32, 0x11E37, 0x11E3C],

    "7": [0x11AD6, 0x11ADB, 0x11AE0, 0x11AE5, 0x11AEA,
          0x11AEF, 0x11AF4, 0x11AF9, 0x11AFE, 0x11B03,
          0x11B08, 0x11B0D, 0x11B12, 0x11B17, 0x11B1C,
          0x11B21, 0x11B26, 0x11B2B, 0x11B30, 0x11B35,
          0x11B3A, 0x11B3F, 0x11B44, 0x11B49],

    "8": [0x11CED, 0x11CF2, 0x11CF7, 0x11CFC, 0x11D01,
          0x11D06, 0x11D0B, 0x11D10, 0x11D15, 0x11D1A,
          0x11D1F, 0x11D24, 0x11D29, 0x11D2E, 0x11D33,
          0x11D38, 0x11D3D, 0x11D42, 0x11D47, 0x11D4C,
          0x11D51, 0x11D56],

    "9": [0x11EBE, 0x11EC3, 0x11EC8, 0x11ECD, 0x11ED2,
          0x11ED7, 0x11EDC, 0x11EE1, 0x11EE6, 0x11EEB,
          0x11EF0, 0x11EF5, 0x11EFA, 0x11EFF, 0x11F04,
          0x11F09, 0x11F0E, 0x11F13, 0x11F18, 0x11F1D,
          0x11F22, 0x11F27],

    "10": [0x11D60, 0x11D65, 0x11D6A, 0x11D6F, 0x11D74,
           0x11D79, 0x11D7E, 0x11D83, 0x11D88, 0x11D8D,
           0x11D92, 0x11D97, 0x11D9C, 0x11DA1, 0x11DA6,
           0x11DAB, 0x11DB0, 0x11DB5, 0x11DBA, 0x11DBF],

    "11": [0x11F31, 0x11F36, 0x11F3B, 0x11F40, 0x11F45,
           0x11F4A, 0x11F4F, 0x11F54, 0x11F59, 0x11F5E,
           0x11F63, 0x11F68, 0x11F6D, 0x11F72, 0x11F77,
           0x11F7C, 0x11F81, 0x11F86, 0x11F8B, 0x11F90,
           0x11F95, 0x11F9A, 0x11F9F],

    "12": [0x11B53, 0x11B58, 0x11B5D, 0x11B62, 0x11B67,
           0x11B6C, 0x11B71, 0x11B76, 0x11B7B, 0x11B80,
           0x11B85, 0x11B8A, 0x11B8F, 0x11B94, 0x11B99,
           0x11B9E, 0x11BA3, 0x11BA8, 0x11BAD, 0x11BB2,
           0x11BB7, 0x11BBC, 0x11BC1, 0x11BC6],

    "13": [0x11BD0, 0x11BD5, 0x11BDA, 0x11BDF, 0x11BE4,
           0x11BE9, 0x11BEE, 0x11BF3, 0x11BF8, 0x11BFD,
           0x11C02, 0x11C07, 0x11C0C, 0x11C11, 0x11C16,
           0x11C1B, 0x11C20, 0x11C25, 0x11C2A],
}

# Vanilla contents of every slot (order matches PLANET_OFFSETS).
VANILLA_PLANET_ITEMS: Dict[str, List[ItemValue]] = {
    "1": [minigame,    shield,     crystal2,   fuel,       gwarp],

    "2": [lvl2warp,    gwarp,      booster,    map,        fuel,
          crystal,     fuel,       points2,    crystal,    fuel,
          radio,       points2,    fuel,       warp,       points2,
          fueltank,    warp,       warp,       life,       life,
          life],

    "3": [gwarp,       fuel,       crystal,    fuel,       fuel,
          crystal2,    fuel,       points,     points2,    radio,
          points2,     warp,       fueltank,   warp,       life,
          life],

    "4": [gwarp,       fuel,       crystal2,   fuel,       fuel,
          crystal,     points2,    radio,      points,     points,
          fueltank,    fueltank,   points2,    fueltank,   warp,
          warp,        warp,       life,       life,       life],

    "5": [gwarp,       minigame,   crystal2,   fuel,       crystal,
          fuel,        fuel,       fuel,       points2,    points2,
          radio,       radio,      fueltank,   warp,       warp,
          fueltank,    fueltank,   life,       life],

    "6": [gwarp,       crystal,    crystal2,   fuel,       crystal2,
          crystal2,    fuel,       fuel,       crystal2,   fuel,
          points2,     points2,    radio,      radio,      radio,
          radio,       fueltank,   warp,       warp,       warp,
          warp,        life,       life,       life],

    "7": [gwarp,       crystal2,   crystal2,   fuel,       crystal2,
          fuel,        crystal2,   fuel,       crystal2,   fuel,
          crystal,     warp,       warp,       points2,    points2,
          radio,       radio,      fueltank,   fueltank,   warp,
          life,        fueltank,   life,       life],

    "8": [minigame,    gwarp,      crystal2,   crystal2,   fuel,
          crystal,     fuel,       fuel,       fuel,       crystal2,
          radio,       points2,    radio,      radio,      warp,
          warp,        fueltank,   warp,       fueltank,   fueltank,
          life,        life],

    "9": [gwarp,       minigame,   fuel,       crystal2,   fuel,
          crystal2,    fuel,       crystal2,   fuel,       fuel,
          crystal,     points2,    points2,    radio,      points2,
          warp,        fueltank,   fueltank,   warp,       warp,
          fueltank,    life],

    "10": [gwarp,       crystal2,   crystal,    fuel,       fuel,
           crystal2,    fuel,       fuel,       crystal2,   fuel,
           crystal2,    points2,    points2,    radio,      points2,
           life,        warp,       fueltank,   life,       warp],

    "11": [gwarp,       crystal2,   crystal2,   fuel,       fuel,
           crystal,     crystal2,   fuel,       crystal2,   fuel,
           crystal2,    points2,    points2,    radio,      points2,
           radio,       warp,       fueltank,   warp,       warp,
           fueltank,    fueltank,   life],

    "12": [gwarp,       crystal2,   crystal2,   fuel,       crystal2,
           crystal2,    fuel,       crystal,    fuel,       fuel,
           crystal2,    points2,    points2,    radio,      points2,
           points2,     warp,       warp,       fueltank,   warp,
           warp,        fueltank,   life,       life],

    "13": [gwarp,       crystal2,   fuel,       crystal,    crystal2,
           fuel,        fuel,       crystal2,   fuel,       points2,
           points2,     radio,      radio,      fueltank,   warp,
           warp,        warp,       life,       life],
}

# Planet 2's middle section can only be reached through the special
# planet-2 warp; these offsets are the slots in that middle section.
PLANET2_MIDDLE_SECTION_OFFSETS: List[int] = [0x11E69, 0x11E6E, 0x11E78, 0x11E8C, 0x11E96]

# Golden warpship piece locations in the vanilla layout (one per planet),
# kept for reference/spoiler diffs.
VANILLA_GWARP_OFFSETS: Dict[str, int] = {
    planet: PLANET_OFFSETS[planet][VANILLA_PLANET_ITEMS[planet].index(gwarp)]
    for planet in VANILLA_PLANET_ITEMS
}


def all_item_offsets() -> List[int]:
    """Every item slot offset, in planet order."""
    offsets: List[int] = []
    for planet in sorted(PLANET_OFFSETS, key=int):
        offsets.extend(PLANET_OFFSETS[planet])
    return offsets


def all_vanilla_item_values() -> List[ItemValue]:
    values: List[ItemValue] = []
    for planet in sorted(VANILLA_PLANET_ITEMS, key=int):
        values.extend(VANILLA_PLANET_ITEMS[planet])
    return values


# Legacy aliases (pre-refactor module names), kept so old scripts keep working.
planetad = PLANET_OFFSETS
planetitems = {p: [int(v) for v in vals] for p, vals in VANILLA_PLANET_ITEMS.items()}
items_offsets_all = all_item_offsets


def items_values_all():  # legacy alias
    return [int(v) for v in all_vanilla_item_values()]
