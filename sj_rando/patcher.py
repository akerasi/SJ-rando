"""The Patcher: single entry point for turning a vanilla ROM into a seeded one.

Shared by the standalone CLI and the Archipelago world. The AP world drives
`apply_base_patches` / `apply_option_randomizers` / `apply_mode` /
`apply_item_placement` itself; the CLI uses the `randomize()` convenience
wrapper.
"""

from __future__ import annotations

import random
from typing import Dict, Mapping, Optional

from . import constants as C
from . import randomizers
from .items import ItemValue, all_item_offsets
from .logic import shuffle_items
from .options import Result, Settings
from .rom import ROMImage, verify_vanilla

__version__ = "0.2.0"


class Patcher:
    def __init__(self, rom: ROMImage, rng: random.Random) -> None:
        self.rom = rom
        self.rng = rng

    # -- always-applied engine changes -------------------------------------
    def apply_base_patches(self) -> None:
        """Remove the top-speed clamps (so physics rando can exceed vanilla)
        and soften the last level's rock damage. See README for rationale."""
        self.rom.apply_ranges(C.BASE_PATCH_DISABLE_MAX4)
        self.rom.apply(C.BASE_PATCH_ANCHOR_SPEEDS)
        self.rom[C.LASTLEVEL_ROCK_DAMAGE] = 0x20  # vanilla 0x40

    # -- optional physics/cosmetic randomizers ------------------------------
    def apply_option_randomizers(self, settings: Settings) -> Dict[str, Dict[str, int]]:
        """Run every enabled randomizer except items; returns chosen values
        per randomizer for spoiler output."""
        chosen: Dict[str, Dict[str, int]] = {}
        if settings.palette:
            chosen["palette"] = randomizers.palette_randomizer(self.rom, self.rng)
        if settings.astro:
            chosen["astro"] = randomizers.astro_randomizer(self.rom, self.rng)
        if settings.rocket:
            chosen["rocket"] = randomizers.rocket_randomizer(self.rom, self.rng)
        if settings.fuel:
            chosen["fuel"] = randomizers.fuel_randomizer(self.rom, self.rng)
        if settings.gravity:
            chosen["gravity"] = randomizers.gravity_randomizer(self.rom, self.rng)
        if settings.weapons:
            chosen["weapons"] = randomizers.weapon_randomizer(self.rom, self.rng)
        return chosen

    # -- modes ---------------------------------------------------------------
    def apply_mode(self, mode: str) -> None:
        if mode == "normal":
            return
        if mode == "reckless":
            self.rom.apply(C.MODE_RECKLESS_DISABLE_OHKO)
            self.rom.apply(C.MODE_RECKLESS_DISABLE_FUELLOSS)
        elif mode == "lateral":
            self.rom.apply(C.MODE_LATERAL_SPRING_NOP)
            self.rom.apply(C.MODE_LATERAL_GRAVITY_X)
        elif mode == "goldhunt":
            self._apply_goldhunt()
        else:
            raise ValueError(f"unknown mode {mode!r}")

    def _apply_goldhunt(self) -> None:
        # Mothership fuel already full on every planet.
        self.rom.apply({offset: C.MODE_GOLDHUNT_FUEL_FLAG for offset in C.MODE_GOLDHUNT_PLANET_FUEL})

    # -- item placement ------------------------------------------------------
    def apply_item_placement(self, placement: Mapping[int, int]) -> None:
        """Write final item values to slots and disable the planet 2 timed
        item (its timer is meaningless once items are shuffled)."""
        self.rom.apply_ranges(C.DISABLE_PLANET2_TIMED_ITEM)
        for offset, value in placement.items():
            self.rom[offset] = value

    def convert_fuel_to_fueltanks(self, placement: Optional[Dict[int, int]] = None) -> None:
        """Goldhunt: every plain fuel pickup becomes a full fuel tank."""
        for offset in all_item_offsets():
            if self.rom[offset] == ItemValue.FUEL:
                self.rom[offset] = ItemValue.FUEL_TANK
                if placement is not None and offset in placement:
                    placement[offset] = int(ItemValue.FUEL_TANK)

    def rom_bytes(self) -> bytes:
        return self.rom.bytes()


def randomize(rom_bytes: bytes, seed: int, settings: Settings,
              validate: bool = True) -> Result:
    """Standalone one-shot randomization (what the CLI calls)."""
    if validate:
        verify_vanilla(rom_bytes)
    rom = ROMImage(rom_bytes)
    rng = random.Random(seed)
    patcher = Patcher(rom, rng)

    if settings.apply_base_patches:
        patcher.apply_base_patches()

    placement = None
    if settings.items:
        placement = shuffle_items(rom, rng, logic=settings.items_logic,
                                  progression_logic=settings.progression_logic)
        patcher.apply_item_placement(placement)

    patcher.apply_option_randomizers(settings)
    patcher.apply_mode(settings.mode)
    if settings.mode == "goldhunt":
        patcher.convert_fuel_to_fueltanks(placement)

    rom_name = f"Solar Jetman {settings.flags}-{settings.mode}-{seed}"
    return Result(
        rom_name=rom_name,
        rom_bytes=patcher.rom_bytes(),
        seed=seed,
        settings=settings,
        placement=placement,
    )
