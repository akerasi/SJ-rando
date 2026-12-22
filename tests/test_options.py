"""Tests for Settings validation."""
import pytest

from sj_rando.options import Settings


def test_progression_logic_requires_items_logic():
    """Anchoring the route items is meaningless without the planet-2 surface
    guarantees, so the contradictory combination must fail loudly instead of
    being silently ignored."""
    with pytest.raises(ValueError, match="items_logic"):
        Settings(items=True, items_logic=False, progression_logic=True)


def test_progression_logic_with_items_logic_is_valid():
    settings = Settings(items=True, items_logic=True, progression_logic=True)
    assert settings.progression_logic is True


def test_items_logic_off_without_progression_logic_is_valid():
    settings = Settings(items=True, items_logic=False, progression_logic=False)
    assert settings.items_logic is False
    assert settings.progression_logic is False


def test_mode_validation_still_works():
    with pytest.raises(ValueError, match="unknown mode"):
        Settings(mode="bogus")