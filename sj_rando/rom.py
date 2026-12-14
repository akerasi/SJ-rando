"""Low-level ROM image handling: validation, byte access, patch application."""

from __future__ import annotations

import hashlib
from typing import Dict, Iterable, Mapping, Optional, Tuple

from . import constants


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


class ROMValidationError(Exception):
    """Raised when the input ROM is not a recognized vanilla Solar Jetman dump."""


class ROMImage:
    """A mutable Solar Jetman ROM image addressed by file offset."""

    def __init__(self, data: bytes) -> None:
        if len(data) < constants.MIN_ROM_SIZE:
            raise ROMValidationError(
                f"ROM is {len(data)} bytes, too small to contain all patched "
                f"offsets (need >= {constants.MIN_ROM_SIZE})"
            )
        self.data = bytearray(data)

    # -- byte access ------------------------------------------------------
    def __getitem__(self, offset: int) -> int:
        return self.data[offset]

    def __setitem__(self, offset: int, value: int) -> None:
        self.data[offset] = value & 0xFF

    def set_range(self, start: int, end: int, value: int) -> None:
        """Fill the inclusive range [start, end] with one byte value."""
        for i in range(start, end + 1):
            self[i] = value

    def apply(self, patches: Mapping[int, int]) -> None:
        for offset, value in patches.items():
            self[offset] = value

    def apply_ranges(self, patches: Mapping[Tuple[int, int], int]) -> None:
        for (start, end), value in patches.items():
            self.set_range(start, end, value)

    def copy(self) -> "ROMImage":
        clone = ROMImage(bytes(self.data))
        return clone

    # -- output ------------------------------------------------------------
    def bytes(self) -> bytes:
        return bytes(self.data)

    def md5(self) -> str:
        return md5(self.bytes())


def load_rom(path: str, validate: bool = True) -> ROMImage:
    """Read a .nes file and (optionally) verify it against known vanilla dumps."""
    with open(path, "rb") as f:
        data = f.read()
    if validate:
        verify_vanilla(data)
    return ROMImage(data)


def verify_vanilla(data: bytes, known_hashes: Optional[Iterable[str]] = None) -> None:
    """Check the ROM's MD5 against KNOWN_ROM_HASHES.

    When no hashes are registered yet (see constants.py), only the minimum
    size check from ROMImage applies and a warning-worthy state is silently
    accepted; callers that want strictness should register hashes.
    """
    accepted = list(known_hashes) if known_hashes is not None else list(constants.KNOWN_ROM_HASHES.values())
    if not accepted:
        return
    digest = md5(data)
    if digest not in accepted:
        raise ROMValidationError(
            f"ROM md5 {digest} does not match any known vanilla dump "
            f"(known: {accepted}). Use --skip-hash to patch it anyway."
        )
