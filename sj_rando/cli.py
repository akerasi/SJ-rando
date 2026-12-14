"""Command line interface for the standalone Solar Jetman randomizer."""

from __future__ import annotations

import argparse
import json
import os
import random
import secrets
import typing

from .options import MODES, Settings
from .patcher import __version__, randomize


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sj-rando",
        description=(
            "Solar Jetman: Hunt for the Golden Warpship (NES) randomizer. "
            "Original by Niamek, maintained by akerasi."
        ),
        epilog="Details about every flag and mode are in the README.",
    )
    parser.add_argument("--version", action="version", version=f"sj-rando {__version__}")

    randos = parser.add_argument_group("randomizers")
    randos.add_argument("-a", "--astro", action="store_true", dest="astro",
                        help="randomize the astronaut's physics")
    randos.add_argument("-r", "--rocket", action="store_true", dest="rocket",
                        help="randomize the pod's physics")
    randos.add_argument("-p", "--palette", action="store_true", dest="palette",
                        help="randomize colors")
    randos.add_argument("-i", "--items", action="store_true", dest="items",
                        help="shuffle planet items (completion guarantees on)")
    randos.add_argument("--no-items-logic", action="store_false", dest="items_logic",
                        default=True, help="skip the planet-2 item guarantees")
    randos.add_argument("--progression-logic", action="store_true", dest="progression_logic",
                        help="with -i: keep the shield on planet 1 and the star chart and "
                             "booster on planet 2's surface (middle section stays optional)")
    randos.add_argument("-f", "--fuel", action="store_true", dest="fuel",
                        help="randomize fuel economy")
    randos.add_argument("-w", "--weapons", action="store_true", dest="weapons",
                        help="randomize weapon costs")
    randos.add_argument("-g", "--gravity", action="store_true", dest="gravity",
                        help="randomize gravity")

    parser.add_argument("--mode", choices=MODES, default="normal",
                        help="game mode (default: normal)")
    parser.add_argument("--seed", type=int, default=None, metavar="N",
                        help="seed (default: cryptographic random)")
    parser.add_argument("--rompath", default="Vanilla.nes", metavar="PATH",
                        help="path to a vanilla Solar Jetman .nes (default: ./Vanilla.nes)")
    parser.add_argument("--outdir", default=".", metavar="DIR",
                        help="directory for the patched ROM")
    parser.add_argument("--spoiler", action="store_true",
                        help="write a .json spoiler next to the ROM")
    parser.add_argument("--skip-hash", action="store_true",
                        help="don't verify the ROM against known vanilla dumps")
    return parser


def settings_from_args(args: argparse.Namespace) -> Settings:
    """Build the randomizer Settings from parsed CLI arguments.

    Kept separate from ``main`` so the flag wiring is unit-testable (the
    progression-logic flag was once parsed but never passed through here).
    """
    return Settings(
        mode=args.mode,
        astro=args.astro, rocket=args.rocket, palette=args.palette,
        items=args.items, items_logic=args.items_logic,
        progression_logic=args.progression_logic,
        fuel=args.fuel, weapons=args.weapons, gravity=args.gravity,
    )


def main(argv: typing.Optional[typing.List[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    settings = settings_from_args(args)
    seed = args.seed if args.seed is not None else secrets.randbits(32)

    if not os.path.exists(args.rompath):
        print(f"Error: vanilla ROM not found at {args.rompath!r}\n"
              f"Supply your own copy of the game (see README).")
        return 1

    with open(args.rompath, "rb") as f:
        rom_bytes = f.read()

    result = randomize(rom_bytes, seed, settings, validate=not args.skip_hash)

    os.makedirs(args.outdir, exist_ok=True)
    out_path = os.path.join(
        args.outdir, f"Solar Jetman_{settings.flags}_{settings.mode}_{seed}.nes")
    with open(out_path, "wb") as f:
        f.write(result.rom_bytes)

    print(f"Wrote {out_path} (seed {seed}, mode {settings.mode}, "
          f"randomizers: {settings.flags})")

    if args.spoiler and result.placement is not None:
        spoiler_path = out_path[:-4] + ".json"
        with open(spoiler_path, "w") as f:
            json.dump({
                "seed": result.seed,
                "mode": settings.mode,
                "randomizers": settings.flags,
                "placement": {hex(k): int(v) for k, v in sorted(result.placement.items())},
            }, f, indent=2)
        print(f"Wrote {spoiler_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
