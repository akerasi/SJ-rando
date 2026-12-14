"""Shared fixtures: a synthetic ROM image with vanilla item tables in place."""

import random

import pytest

from sj_rando import constants
from sj_rando.items import PLANET_OFFSETS, VANILLA_PLANET_ITEMS
from sj_rando.rom import ROMImage


@pytest.fixture
def vanilla_rom() -> ROMImage:
    """A fake ROM: correct size, arbitrary physics bytes, real item table."""
    data = bytearray(constants.MIN_ROM_SIZE)
    rng = random.Random(0x51EED)
    for i in range(0x1000):  # header + low code area filler
        data[i] = rng.randrange(256)
    for planet, offsets in PLANET_OFFSETS.items():
        for offset, value in zip(offsets, VANILLA_PLANET_ITEMS[planet]):
            data[offset] = value
    return ROMImage(bytes(data))
