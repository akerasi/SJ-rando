"""Item placement for the standalone randomizer.

The Archipelago world does its own (fully logical) placement and only uses
the patcher to write the resulting values into the ROM. This module is for
standalone sj-rando runs: it shuffles each planet's items and then applies
the completion guarantees.
"""

from __future__ import annotations

import random
from typing import Dict, List

from .items import (
    PLANET2_MIDDLE_SECTION_OFFSETS,
    PLANET_OFFSETS,
    VANILLA_PLANET_ITEMS,
    ItemValue,
    lvl2warp,
    warp,
)
from .rom import ROMImage


def shuffle_planet_items(rom: ROMImage, rng: random.Random) -> Dict[int, int]:
    """Shuffle every planet's item values among its own slots.

    Returns the final offset -> value placement for all slots.
    """
    placement: Dict[int, int] = {}
    for planet, offsets in PLANET_OFFSETS.items():
        values: List[ItemValue] = list(VANILLA_PLANET_ITEMS[planet])
        rng.shuffle(values)
        for offset, value in zip(offsets, values):
            rom[offset] = value
            placement[offset] = int(value)
    return placement


def planet2_guarantees(rom: ROMImage, rng: random.Random, placement: Dict[int, int]) -> None:
    """Keep planet 2 completable after shuffling.

    The middle section of planet 2 can only be reached through the special
    planet-2 warp (and you need a plain warp piece inside to ferry the
    golden warpship piece back out), so:
      * the lvl2warp item itself must never land in the middle section;
      * at least one plain warp piece must land in the middle section.
    """
    middle = PLANET2_MIDDLE_SECTION_OFFSETS
    notmiddle = [o for o in PLANET_OFFSETS["2"] if o not in middle]

    def swap(a: int, b: int) -> None:
        rom[a], rom[b] = rom[b], rom[a]
        placement[a], placement[b] = placement[b], placement[a]

    for offset in middle:
        if rom[offset] == lvl2warp:
            swap(offset, rng.choice(notmiddle))

    if warp not in [rom[offset] for offset in middle]:
        shuffled_middle = list(middle)
        shuffled_notmiddle = list(notmiddle)
        rng.shuffle(shuffled_middle)
        rng.shuffle(shuffled_notmiddle)
        warp_outside = [o for o in shuffled_notmiddle if rom[o] == warp]
        if not warp_outside:
            return  # every warp already sits in the middle section: fine
        partner = shuffled_middle[1] if rom[shuffled_middle[0]] == lvl2warp else shuffled_middle[0]
        swap(partner, warp_outside[0])


def shuffle_items(rom: ROMImage, rng: random.Random, logic: bool = True) -> Dict[int, int]:
    """Full standalone item shuffle. `logic` controls completion guarantees."""
    placement = shuffle_planet_items(rom, rng)
    if logic:
        planet2_guarantees(rom, rng, placement)
    return placement
