"""Item placement for the standalone randomizer.

The Archipelago world does its own (fully logical) placement and only uses
the patcher to write the resulting values into the ROM. This module is for
standalone sj-rando runs: it shuffles each planet's items and then applies
the completion guarantees.
"""

from __future__ import annotations

import random
from typing import Dict, Set

from .items import (
    PLANET2_MIDDLE_SECTION_OFFSETS,
    PLANET_OFFSETS,
    VANILLA_PLANET_ITEMS,
    ItemValue,
    booster,
    fuel,
    fueltank,
    gwarp,
    lvl2warp,
)
from .items import map as star_chart
from .rom import ROMImage

# The middle section of planet 2 is optional bonus content: whatever the
# route through the planet needs must stay on the surface, so the middle
# never has to be entered to clear the planet. (The shuffle keeps items on
# their own planet, so the guarantees below only move values out of the five
# middle-section slots.)
PLANET2_REQUIRED: Set[ItemValue] = {gwarp, lvl2warp, fuel, fueltank}

# With progression logic on, the star chart and the booster count as route
# items on planet 2 as well: they wait on the surface, before anyone commits
# to the middle section.
PLANET2_PROGRESSION_LOGIC: Set[ItemValue] = {star_chart, booster}


def shuffle_planet_items(rom: ROMImage, rng: random.Random) -> Dict[int, int]:
    """Shuffle every planet's item values among its own slots.

    Returns the final offset -> value placement for all slots.
    """
    placement: Dict[int, int] = {}
    for planet, offsets in PLANET_OFFSETS.items():
        values = list(VANILLA_PLANET_ITEMS[planet])
        rng.shuffle(values)
        for offset, value in zip(offsets, values):
            rom[offset] = value
            placement[offset] = int(value)
    return placement


def _keep_on_surface(rom: ROMImage, rng: random.Random, placement: Dict[int, int],
                     values: Set[ItemValue], also_keep_off: Set[ItemValue] = frozenset()) -> None:
    """Swap every middle-section slot holding one of `values` with a surface
    slot that holds neither `values` nor `also_keep_off` (so a later swap-in
    can never undo an earlier guarantee). Planet 2 has 16 surface slots,
    enough for any mix."""
    middle = PLANET2_MIDDLE_SECTION_OFFSETS
    notmiddle = [o for o in PLANET_OFFSETS["2"] if o not in middle]
    for offset in middle:
        if rom[offset] in values:
            partners = [o for o in notmiddle
                        if rom[o] not in values and rom[o] not in also_keep_off]
            if not partners:
                raise RuntimeError("planet 2's surface has no room for the anchored items")
            partner = rng.choice(partners)
            rom[offset], rom[partner] = rom[partner], rom[offset]
            placement[offset], placement[partner] = placement[partner], placement[offset]


def planet2_guarantees(rom: ROMImage, rng: random.Random, placement: Dict[int, int]) -> None:
    """Keep planet 2's optional middle section free of required items.

    The middle section is only reachable through the special planet-2 warp
    and is never required: the planet's golden warpship piece, the special
    warp itself, and all of its fuel for the mothership stay on the surface,
    so the planet is always completable without going in.
    """
    _keep_on_surface(rom, rng, placement, PLANET2_REQUIRED)


def progression_logic_guarantees(rom: ROMImage, rng: random.Random, placement: Dict[int, int]) -> None:
    """Progression-logic anchors, all on the beaten path:

    * the shield belongs to planet 1 (the per-planet shuffle already keeps
      the game's only shield there);
    * the star chart and the booster sit on planet 2's surface, ready for
      whatever the middle section asks of you.
    """
    _keep_on_surface(rom, rng, placement, PLANET2_PROGRESSION_LOGIC,
                     also_keep_off=PLANET2_REQUIRED)


def shuffle_items(rom: ROMImage, rng: random.Random, logic: bool = True,
                  progression_logic: bool = False) -> Dict[int, int]:
    """Full standalone item shuffle.

    `logic` controls the planet-2 completion guarantees; `progression_logic`
    additionally anchors the shield, star chart and booster (needs `logic`).
    """
    placement = shuffle_planet_items(rom, rng)
    if logic:
        planet2_guarantees(rom, rng, placement)
        if progression_logic:
            progression_logic_guarantees(rom, rng, placement)
    return placement
