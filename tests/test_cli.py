"""Regression tests for the CLI's flag -> Settings wiring."""
import pytest

from sj_rando.cli import build_parser, main, settings_from_args
from sj_rando.items import (
    PLANET2_MIDDLE_SECTION_OFFSETS,
    PLANET_OFFSETS,
    VANILLA_PLANET_ITEMS,
    booster,
)
from sj_rando.items import map as star_chart


def test_progression_logic_flag_is_wired():
    """--progression-logic must reach Settings (it was parsed but dropped)."""
    settings = settings_from_args(build_parser().parse_args(
        ["--items", "--progression-logic"]))
    assert settings.progression_logic is True
    assert settings.items is True
    assert settings.items_logic is True


def test_progression_logic_defaults_off():
    settings = settings_from_args(build_parser().parse_args(["--items"]))
    assert settings.progression_logic is False


def test_no_items_logic_flag_is_wired():
    settings = settings_from_args(build_parser().parse_args(
        ["--items", "--no-items-logic"]))
    assert settings.items_logic is False


def test_flags_string_includes_progression_logic():
    """The spoiler/output flag code must show 'L' when progression logic is on."""
    settings = settings_from_args(build_parser().parse_args(
        ["--items", "--progression-logic"]))
    assert settings.flags == "iL"


def _synthetic_vanilla_rom() -> bytes:
    data = bytearray(0x3C3E0)
    for planet, offsets in PLANET_OFFSETS.items():
        for offset, value in zip(offsets, VANILLA_PLANET_ITEMS[planet]):
            data[offset] = value
    return bytes(data)


def test_cli_progression_logic_anchors_end_to_end(tmp_path):
    """Running the CLI with --progression-logic keeps the star chart and
    booster on planet 2's surface (never in the optional middle section)."""
    rom_path = tmp_path / "vanilla.nes"
    rom_path.write_bytes(_synthetic_vanilla_rom())
    out_dir = tmp_path / "out"

    rc = main([
        "--rompath", str(rom_path),
        "--items", "--progression-logic",
        "--seed", "5", "--outdir", str(out_dir), "--skip-hash",
    ])
    assert rc == 0

    produced = list(out_dir.glob("*.nes"))
    assert len(produced) == 1
    rom = produced[0].read_bytes()

    middle = set(PLANET2_MIDDLE_SECTION_OFFSETS)
    surface = [o for o in PLANET_OFFSETS["2"] if o not in middle]
    surface_values = {rom[o] for o in surface}
    assert int(star_chart) in surface_values
    assert int(booster) in surface_values
    # neither anchor may sit in the middle section
    assert int(star_chart) not in {rom[o] for o in middle}
    assert int(booster) not in {rom[o] for o in middle}