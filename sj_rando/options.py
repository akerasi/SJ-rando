"""Randomizer settings shared by the CLI, tests, and the Archipelago world."""

from __future__ import annotations

import dataclasses
from typing import Optional

MODES = ("normal", "reckless", "goldhunt", "lateral")


@dataclasses.dataclass
class Settings:
    """Which randomizers and modes to apply.

    Mirrors the CLI flags; the Archipelago world builds one of these from
    per-game options.
    """

    mode: str = "normal"

    astro: bool = False
    rocket: bool = False
    palette: bool = False
    items: bool = False           # shuffle items in standalone mode
    fuel: bool = False
    weapons: bool = False
    gravity: bool = False

    # Item randomizer sub-option: physics/logic sanity checks.
    items_logic: bool = True
    # Item randomizer sub-option (needs items_logic): keep the route-critical
    # items on the beaten path - the shield on planet 1, the star chart and
    # booster on planet 2's surface (never in its optional middle section).
    progression_logic: bool = False
    # Applied to every ROM: opens up speed clamps, tone down last-level rocks.
    apply_base_patches: bool = True

    def __post_init__(self) -> None:
        if self.mode not in MODES:
            raise ValueError(f"unknown mode {self.mode!r}, expected one of {MODES}")
        if self.progression_logic and not self.items_logic:
            raise ValueError(
                "progression_logic requires items_logic: the planet-2 surface "
                "guarantees are what keep the star chart and booster reachable, "
                "so anchoring them without those guarantees would be meaningless"
            )

    @property
    def flags(self) -> str:
        """Short letter code identifying enabled randomizers (spoiler filename)."""
        letters = {
            "a": self.astro,
            "r": self.rocket,
            "p": self.palette,
            "i": self.items,
            "f": self.fuel,
            "w": self.weapons,
            "g": self.gravity,
            "L": self.progression_logic,
        }
        return "".join(letter for letter, on in letters.items() if on) or "n"


@dataclasses.dataclass
class Result:
    """What a randomization run produced."""

    rom_name: str
    rom_bytes: bytes
    seed: int
    settings: Settings
    # offset -> item value for every item slot actually written
    placement: Optional[dict] = None
