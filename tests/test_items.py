from collections import Counter

import pytest

from sj_rando import constants
from sj_rando.items import (
    PLANET_OFFSETS,
    VANILLA_GWARP_OFFSETS,
    VANILLA_PLANET_ITEMS,
    all_item_offsets,
    gwarp,
)
from sj_rando.rom import ROMImage, ROMValidationError


def test_planet_tables_are_consistent():
    for planet, offsets in PLANET_OFFSETS.items():
        assert len(offsets) == len(VANILLA_PLANET_ITEMS[planet]), planet
        assert len(set(offsets)) == len(offsets), f"duplicate offsets on {planet}"
    assert len(all_item_offsets()) == len(set(all_item_offsets()))


def test_one_gwarp_per_planet():
    for planet, values in VANILLA_PLANET_ITEMS.items():
        assert values.count(gwarp) == 1, planet
    assert len(VANILLA_GWARP_OFFSETS) == 13


def test_min_rom_size_covers_every_offset():
    assert constants.MIN_ROM_SIZE > max(all_item_offsets())
    for offset in all_item_offsets():
        assert offset < constants.MIN_ROM_SIZE


def test_romimage_rejects_small_input():
    with pytest.raises(ROMValidationError):
        ROMImage(b"\x00" * 1024)


def test_romimage_byte_roundtrip():
    rom = ROMImage(bytes(constants.MIN_ROM_SIZE))
    rom[0x10] = 0xAB
    assert rom[0x10] == 0xAB
    rom[0x10] = 0x1AB  # masked to a byte
    assert rom[0x10] == 0xAB
