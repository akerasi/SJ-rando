# Solar Jetman Randomizer

```
This is a randomizer for the NES game "Solar Jetman: Hunt for the Golden Warpship."

You will need a version of the game. I cannot help you on this.

Current version: 0.2.0
Originally written by Niamek, current maintainer is akerasi

Discord channel: https://discord.gg/HNDEnvz
```

# Usage for end users:

Get Python 3.9 or newer. Install with `pip install sj-rando`, then run it like
any other executable:

```
sj-rando --help
```

This won't work without an original ROM. Supply yours with `--rompath`
(default: `Vanilla.nes` in the current directory). Example:

```
sj-rando --rompath Vanilla.nes --seed 450 --mode goldhunt -a -r -i
```

As of 0.2.0 the randomizer is also a Python library (see "Library use" below),
which is how the Archipelago world for Solar Jetman drives it.

# Files in the source tree:

- `sj_rando/main` entry point → `sj_rando/cli.py` (the command line)
- `sj_rando/patcher.py` — orchestrates base patches, randomizers, modes and
  item placement; the single entry point used by CLI and Archipelago
- `sj_rando/randomizers.py` — physics/palette/fuel/weapon/gravity randomizers
- `sj_rando/logic.py` — standalone item shuffling + planet 2 completion guarantees
- `sj_rando/items.py` — item values and every per-planet item slot offset
- `sj_rando/constants.py` — every ROM offset, grouped and documented
- `sj_rando/rom.py` — ROM image loading, hashing/validation, byte patching
- `sj_rando/options.py` — `Settings`/`Result` dataclasses
- `sj_rando/infos.py` — dev notes: RAM map and offset discoveries (unused at
  runtime, but it is the basis for the future Archipelago client)
- `assembly.txt` — dev notes only, safe to delete
- `tests/` — pytest suite (`python -m pytest` from the repo root)

# What's new in 0.2.0 (the modernization):

- **Library + CLI split**: the randomizer can be embedded (Archipelago world),
  with a stable `randomize(rom_bytes, seed, Settings)` API.
- **Reproducible seeds**: every randomizer now uses its own `random.Random`
  instance; previously item shuffling ignored the seed entirely.
- **Bug fixes**:
  - astronaut acceleration guarantee (`accel >= friction + 12`) actually holds
    (old code read a wrong ROM offset as the lower bound);
  - the rocket acceleration mirror table (`0x3886F–0x38875`) is now randomized
    along with the primary half — fixes asymmetric thrust in 8 directions;
  - planet 2 guarantee no longer crashes when all warp pieces shuffle into
    the middle section.
- **Fuel, weapon and gravity randomizers re-enabled** (`-f`, `-w`, `-g`).
  Weapon costs are bounded so shops stay affordable.
- ROM verification against known vanilla MD5s (register yours in
  `sj_rando/constants.py:KNOWN_ROM_HASHES`; `--skip-hash` to bypass).
- `--spoiler` writes a JSON with the full item placement.

# Modes:

```
-> normal  : no major changes
-> reckless: removes OHKO collisions and collision fuel loss in the last
             level; highlight of the rocket randomizer
-> goldhunt: mothership fuel starts full on every planet; every fuel pickup
             becomes a full fuel tank; ideal for quick golden-ship hunting
-> lateral : spring/bounce effect removed and gravity applied to X speed
             instead of Y (fly the caves sideways)
```

# Detailed descriptions of the randomizers:

```
-> Astro randomizer: X maxspeed, Y up maxspeed, jetpack acceleration, X friction/acceleration
    -> X max speed: [3..10] (vanilla 7; effective vanilla behavior ~3.56)
       NOTE: shares formula with the last level when <= 5; the new "vanilla"
       anchor for the last level after base patches is 3.
    -> Y up max speed: [3..8] (vanilla 3)
    -> X friction: [0..243]; X acceleration >= friction + 12, max 255 (vanilla friction 2)
    -> Jetpack power (Y up acceleration): [22..255] (vanilla 32)

-> Rocket randomizer: X&Y maxspeed, acceleration
    -> Max speed [3..8], applied to X and Y together (vanilla 3)
       NOTE: astronaut fall speed shares this value.
    -> Acceleration curve: vanilla / reversed / linearized, then rescaled
       against a randomized max (vanilla 64); minimum scales with speed:
       3=>20, 4=>42, 5=>64, 6=>86, 7=>108, 8=>130
    -> Both halves of the 8-direction table are written (fix in 0.2.0)

-> Palette randomizer: HUD, rocket and title colors, with a hue-family
   secondary color so the rocket still reads as one object

-> Fuel randomizer: thruster/boost consumption (0 = free fuel), starting fuel,
   fuel tank refill, wall-collision invincibility frames

-> Weapon randomizer: crystal costs for all six weapons + warhead lifetime
   (bounded so seeds stay completable)

-> Gravity randomizer: signed gravity [-16..+2] (vanilla -8)

-> Item randomizer: shuffles each planet's items among its own slots.
   Guarantees (all modes): the planet 2 timed warp is disabled, and planet
   2's hidden middle section is strictly optional - the golden warpship
   piece, the special warp itself and every fuel pickup stay on the planet's
   surface, so the planet can always be cleared without going in.
   --progression-logic additionally anchors the route-critical items: the
   shield on planet 1, and the star chart and booster on planet 2's surface.
   NOTE: there is no in-planet physics logic yet; "logic" means the
   guarantees above. Archipelago-style full logic lives in the AP world.
```

# ROM modifications (base patches, always applied):

To open up randomization, the top-speed clamps were removed. As a side effect
the last level is altered, so a new "vanilla" max speed was set there and for
the astronaut:

```
Astronaut max speed: X 7 -> 3 anchor, Y 3 -> 3
Last level X max speed: 5 -> 3
Last level rock damage: 64 -> 32 (more leverage given the new controls)
```

# Library use (for the Archipelago world and other tools):

```python
import random
from sj_rando import ROMImage, Settings, Patcher
from sj_rando.items import all_item_offsets

rom = ROMImage(open("Vanilla.nes", "rb").read())
patcher = Patcher(rom, random.Random(seed))
patcher.apply_base_patches()
patcher.apply_option_randomizers(Settings(rocket=True, mode="goldhunt"))
patcher.apply_item_placement({offset: value for offset, value in placement.items()})
patcher.apply_mode("goldhunt")
open("out.nes", "wb").write(patcher.rom_bytes())
```

# Future features:

- Archipelago world (in development: placement logic, BizHawk client)
- In-planet physics logic for the standalone item randomizer
- Entrance/planet ordering randomizer

# ACKNOWLEDGEMENTS:

```
steve_hacks : answering my multiples questions and being patient.
MeleeWizard : suggesting this game, testings, answering lots of questions.
TheMotherBrains86 : speedrunning this game, big interest in the randomizer,
                    running it for Randomania superweek.
FATRATKNIGHT : his lua script gave me useful infos to start:
               http://tasvideos.org/userfiles/info/12531497925152203
Randomania discord channel : useful place to learn about randomizers.
Randomizers communities : this randomizer is inspired by other randomizers' structure.
sbm : helping in understanding upcodes
Niamek : his initial versions
```
