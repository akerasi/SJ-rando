"""sj_rando - a randomizer for Solar Jetman: Hunt for the Golden Warpship (NES).

Library entry points (used by the CLI and by the Archipelago world):

    load_rom(path)                 -> ROMImage (validated)
    randomize(rom_bytes, seed, Settings) -> Result
    Patcher(ROMImage, rng)         -> step-by-step control for AP placement

The original randomizer by Niamek; current maintenance by akerasi.
"""

from .items import ItemValue
from .options import MODES, Result, Settings
from .patcher import Patcher, __version__, randomize
from .rom import ROMImage, ROMValidationError, load_rom, md5

__all__ = [
    "ItemValue",
    "MODES",
    "Patcher",
    "ROMImage",
    "ROMValidationError",
    "Result",
    "Settings",
    "__version__",
    "load_rom",
    "main",
    "md5",
    "randomize",
]


def main():
    from .cli import main as cli_main
    raise SystemExit(cli_main())
