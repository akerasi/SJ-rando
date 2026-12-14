import random
from collections import Counter

from sj_rando.items import (
    PLANET2_MIDDLE_SECTION_OFFSETS,
    PLANET_OFFSETS,
    VANILLA_PLANET_ITEMS,
    booster,
    gwarp,
    shield,
)
from sj_rando.items import map as star_chart
from sj_rando.logic import (
    PLANET2_PROGRESSION_LOGIC,
    PLANET2_REQUIRED,
    planet2_guarantees,
    shuffle_items,
)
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
    """Nothing the route needs ever lands in planet 2's optional middle section."""
    middle = PLANET2_MIDDLE_SECTION_OFFSETS
    for seed in range(200):
        image = rom()
        shuffle_items(image, random.Random(seed), logic=True)
        middle_values = [image[offset] for offset in middle]
        for value in PLANET2_REQUIRED:
            assert value not in middle_values, (seed, value)


def test_progression_logic_anchors_hold_over_many_seeds():
    middle = PLANET2_MIDDLE_SECTION_OFFSETS
    for seed in range(200):
        image = rom()
        shuffle_items(image, random.Random(seed), logic=True, progression_logic=True)
        # the shield stays on planet 1...
        assert shield in [image[offset] for offset in PLANET_OFFSETS["1"]], seed
        # ...and the star chart + booster wait on planet 2's surface
        surface = [image[offset] for offset in PLANET_OFFSETS["2"]
                   if offset not in middle]
        assert star_chart in surface, seed
        assert booster in surface, seed
        middle_values = [image[offset] for offset in middle]
        for value in PLANET2_REQUIRED | PLANET2_PROGRESSION_LOGIC:
            assert value not in middle_values, (seed, value)


def test_progression_logic_off_leaves_anchor_items_free():
    """Without progression logic the chart/booster may land in the middle."""
    middle = PLANET2_MIDDLE_SECTION_OFFSETS
    seen_in_middle = 0
    for seed in range(200):
        image = rom()
        shuffle_items(image, random.Random(seed), logic=True, progression_logic=False)
        middle_values = [image[offset] for offset in middle]
        for value in PLANET2_REQUIRED:
            assert value not in middle_values, (seed, value)
        seen_in_middle += any(v in middle_values for v in PLANET2_PROGRESSION_LOGIC)
    assert seen_in_middle, "progression-logic items should be free when the mode is off"


def test_gwarp_can_never_be_trapped_in_the_middle_section():
    """A golden warpship piece stuck in the middle would softlock the planet;
    the guarantee must swap it out even when the shuffle dumps everything
    required into the middle slots."""
    middle = PLANET2_MIDDLE_SECTION_OFFSETS
    image = rom()
    planet2 = PLANET_OFFSETS["2"]
    # hand-build the worst case: required values fill all five middle slots
    required = [gwarp, *PLANET2_REQUIRED]  # gwarp once + each required type
    for offset, value in zip(middle, required):
        image[offset] = value
    placement = {offset: int(image[offset]) for offset in planet2}
    planet2_guarantees(image, random.Random(7), placement)
    for offset in middle:
        assert image[offset] not in PLANET2_REQUIRED
        assert placement[offset] == int(image[offset])
