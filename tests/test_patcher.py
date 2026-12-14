import random

from sj_rando import constants as C
from sj_rando.items import ItemValue, all_item_offsets
from sj_rando.options import Settings
from sj_rando.patcher import Patcher, randomize


def settings_all(**over):
    base = dict(astro=True, rocket=True, palette=True, items=True,
                fuel=True, weapons=True, gravity=True)
    base.update(over)
    return Settings(**base)


def test_determinism_same_seed(vanilla_rom):
    a = randomize(vanilla_rom.bytes(), 1234, settings_all(), validate=False)
    b = randomize(vanilla_rom.bytes(), 1234, settings_all(), validate=False)
    assert a.rom_bytes == b.rom_bytes


def test_different_seeds_differ(vanilla_rom):
    a = randomize(vanilla_rom.bytes(), 1, settings_all(), validate=False)
    b = randomize(vanilla_rom.bytes(), 2, settings_all(), validate=False)
    assert a.rom_bytes != b.rom_bytes


def test_base_patches_applied(vanilla_rom):
    result = randomize(vanilla_rom.bytes(), 42, Settings(), validate=False)
    image = vanilla_rom.copy()
    image.apply_ranges(C.BASE_PATCH_DISABLE_MAX4)
    image.apply(C.BASE_PATCH_ANCHOR_SPEEDS)
    image[C.LASTLEVEL_ROCK_DAMAGE] = 0x20
    assert result.rom_bytes == image.bytes()


def test_astro_accel_gap_regression(vanilla_rom):
    """Old bug: lower bound read ROM[0x4497+12] instead of friction + 12."""
    rom = vanilla_rom.copy()
    for seed in range(100):
        rom = vanilla_rom.copy()
        chosen = {}
        for _ in range(1):
            from sj_rando.randomizers import astro_randomizer
            chosen = astro_randomizer(rom, random.Random(seed))
        assert chosen["astro_x_accel"] >= chosen["astro_x_friction"] + 12


def test_rocket_accel_table_mirrored(vanilla_rom):
    rom = vanilla_rom.copy()
    from sj_rando.randomizers import rocket_randomizer
    for seed in range(20):
        rom = vanilla_rom.copy()
        rocket_randomizer(rom, random.Random(seed))
        t = C.ROCKET_ACCEL_TABLE
        for j in range(1, 8):
            assert rom[t + 8 + j] == rom[t + 8 - j], (seed, j)


def test_item_placement_written_and_garbage_free(vanilla_rom):
    result = randomize(vanilla_rom.bytes(), 7, settings_all(items=True), validate=False)
    assert result.placement is not None
    assert set(result.placement) == set(all_item_offsets())
    for offset, value in result.placement.items():
        assert result.rom_bytes[offset] == value


def test_goldhunt_converts_fuel(vanilla_rom):
    result = randomize(vanilla_rom.bytes(), 11,
                       settings_all(mode="goldhunt"), validate=False)
    rom_data = result.rom_bytes
    for offset in all_item_offsets():
        assert rom_data[offset] != int(ItemValue.FUEL)
    for offset in C.MODE_GOLDHUNT_PLANET_FUEL:
        assert rom_data[offset] == C.MODE_GOLDHUNT_FUEL_FLAG


def test_explicit_placement_for_ap_style(vanilla_rom):
    """The AP world path: caller-supplied placement dict, no shuffling."""
    rom = vanilla_rom.copy()
    patcher = Patcher(rom, random.Random(5))
    patcher.apply_base_patches()
    placement = {offset: int(ItemValue.CRYSTAL2) for offset in all_item_offsets()}
    patcher.apply_item_placement(placement)
    for offset in all_item_offsets():
        assert rom[offset] == int(ItemValue.CRYSTAL2)
    for start, end in C.DISABLE_PLANET2_TIMED_ITEM:
        assert rom[start] == 0xEA
