# docucloak/src/encoder.py
# Phase-1 MVP encoder: fixed MAGIC + zero-width payload appended to host text.
# No capacity checks, no CRC, no error handling.

import base64
from typing import Iterable

# Zero-width code points (text-only carriers)
ZWSP = "\u200B"  # bit 0
ZWNJ = "\u200C"  # bit 1
ZWJ  = "\u200D"  # 6-bit group separator (between Base64 chars)

# Fixed MAGIC sequence to mark the start of the invisible stream
# MAGIC = 200D 200B 200C 200D 200C 200B
MAGIC = ZWJ + ZWSP + ZWNJ + ZWJ + ZWNJ + ZWSP


def _to_base64_utf8(s: str) -> str:
    """UTF-8 → Base64 string (no newlines)."""
    return base64.b64encode(s.encode("utf-8")).decode("ascii")


def _sixbit_values(b64: str) -> Iterable[int]:
    """
    Map each Base64 character to its 6-bit integer (0..63).
    We accept standard Base64 alphabet with '=' padding. '=' is ignored.
    """
    # Standard Base64 index table
    table = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    for ch in b64:
        if ch == "=":
            # Padding carries no data; in Phase-1 we just ignore it.
            continue
        idx = table.find(ch)
        if idx == -1:
            # Phase-1: keep it simple—skip anything not in the table.
            continue
        yield idx


def _bits_msb_first(val: int, width: int = 6) -> Iterable[int]:
    """Yield 'width' bits MSB→LSB from integer val."""
    for k in range(width - 1, -1, -1):
        yield (val >> k) & 1


def _emit_zw_bits(bits: Iterable[int]) -> str:
    """Map 0→ZWSP, 1→ZWNJ."""
    return "".join(ZWSP if b == 0 else ZWNJ for b in bits)


def encode_secret(host_text: str, secret: str) -> str:
    """
    Encode `secret` into `host_text` by appending:
      MAGIC + (for each Base64 char: 6 zero-width bits + ZWJ separator).
    """
    b64 = _to_base64_utf8(secret)
    pieces = [host_text, MAGIC]
    for val in _sixbit_values(b64):
        pieces.append(_emit_zw_bits(_bits_msb_first(val, 6)))
        pieces.append(ZWJ)  # separator between 6-bit groups (Base64 chars)
    return "".join(pieces)


# --- Convenience CLI for quick use ---
def _read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write_file(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(
        description="docucloak Phase-1 encoder (MAGIC + zero-width payload)."
    )
    p.add_argument("-i", "--input", required=True, help="Host text file (UTF-8).")
    p.add_argument("-s", "--secret", required=True, help="Secret message to hide.")
    p.add_argument(
        "-o", "--output", required=True, help="Output cloaked text file (UTF-8)."
    )
    args = p.parse_args()

    host = _read_file(args.input)
    cloaked = encode_secret(host, args.secret)
    _write_file(args.output, cloaked)
    # Phase-1: no extra prints, no warnings—silent success by design.
