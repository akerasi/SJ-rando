import random
from collections import Counter

from sj_rando.items import (
    PLANET2_MIDDLE_SECTION_OFFSETS,
    PLANET_OFFSETS,
    VANILLA_PLANET_ITEMS,
    lvl2warp,
    warp,
)
from sj_rando.logic import planet2_guarantees, shuffle_items
from sj_rando.rom import ROMImage


def vanilla_rom_bytes() -> bytes:
    data = bytearray(0x3C3E0)
    for planet, offsets in PLANET_OFFSETS.items():
        for offset, value in zip(offsets, VANILLA_PLANET_ITEMS[planet]):
            data[offset] = value
    return bytes(data)


def rom() -> ROMImage:
    return ROMImage(vanilla_rom_bytes())


def test_shuffle_preserves_per_planet_multiset():
    image = rom()
    for seed in (1, 2, 3):
        image = rom()
        shuffle_items(image, random.Random(seed))
        for planet, offsets in PLANET_OFFSETS.items():
            got = Counter(image[offset] for offset in offsets)
            expected = Counter(int(v) for v in VANILLA_PLANET_ITEMS[planet])
            assert got == expected, planet


def test_shuffle_is_deterministic_per_seed():
    a = rom()
    b = rom()
    placement_a = shuffle_items(a, random.Random(9001))
    placement_b = shuffle_items(b, random.Random(9001))
    assert placement_a == placement_b
    assert a.bytes() == b.bytes()


def test_planet2_guarantees_hold_over_many_seeds():
    middle = PLANET2_MIDDLE_SECTION_OFFSETS
    for seed in range(200):
        image = rom()
        shuffle_items(image, random.Random(seed), logic=True)
        middle_values = [image[offset] for offset in middle]
        assert lvl2warp not in middle_values, seed
        # planet 2 always holds 3 plain warps: at least one must end up in
        # the middle section so the golden ship piece can be ferried out
        assert warp in middle_values, seed
