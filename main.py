#!/usr/bin/env python3
"""Entry for make.fun's "Bitcoin Prediction Price Tomorrow".

Writes one short Bitcoin price forecast -- a specific price in US
dollars for the close of 6 December 2026 (the day after entries close
on 5 December 2026), plus two sentences of reasoning -- to
$MAKEFUN_OUTPUT_DIR/entry.txt (default ./output), validating the
output gate first: UTF-8 text, 1-280 characters, not only white space,
a single line, no control characters, no leading or trailing white
space, no U+2028/U+2029 line separators, no U+0085 next-line
character, no zero-width characters, no byte order mark.
Deterministic: Python standard library only, no network, no
randomness, no clock. The written file is read back and verified byte
for byte against the validated line. The call itself is also checked
against its derivation: the 38.2% Fibonacci retracement of the flush
from the 24h high to the 24h low, rounded to the nearest $100, must
equal the price the line states.
"""

import os
import sys

# Market inputs fetched from CoinGecko on 3 Dec 2026 ~20:11 UTC:
# 24h high $59,592, 24h low $50,923, price at fetch $51,572.
HIGH_24H = 59592
LOW_24H = 50923
RETRACEMENT = 0.382
PRICE = 54200

LINE = (
    "Bitcoin closes 6 December at $54,200. "
    "The 13.6% flush from $59,592 to $50,923 on $100B volume stopped "
    "at the $50,000 level, and the bounce retraces 38.2% of that drop "
    "to $54,200. Wrong if a daily close breaks $50,000 \u2014 then "
    "$47,000 follows."
)

MIN_CHARS = 1
MAX_CHARS = 280


def validate(text):
    """Raise ValueError unless text passes the bounty output gate."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    # The stated price must equal the derivation: the 38.2% retracement
    # of the flush, rounded to the nearest $100.
    derived = round((LOW_24H + RETRACEMENT * (HIGH_24H - LOW_24H)) / 100) * 100
    if derived != PRICE:
        raise ValueError(
            "derived price $%d does not match stated price $%d"
            % (derived, PRICE)
        )
    if "$%s" % format(PRICE, ",") not in text:
        raise ValueError("entry must state the derived price $%s" % format(PRICE, ","))
    if text.startswith("\ufeff"):
        raise ValueError("entry must not start with a byte order mark")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(text))
        )
    if not text.strip():
        raise ValueError("entry must not be only white space")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing white space")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if "\u2028" in text or "\u2029" in text:
        raise ValueError("entry must not contain U+2028 or U+2029")
    if "\u0085" in text:
        raise ValueError("entry must not contain U+0085 (next line)")
    for ch in text:
        if ch in "\u200b\u200c\u200d":
            raise ValueError("entry must not contain zero-width characters")
    for ch in text:
        if ord(ch) < 0x20 or ord(ch) == 0x7F:
            raise ValueError("entry must not contain control characters")


def main():
    validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.getcwd(), "output"
    )
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    with open(path, "rb") as fh:
        back = fh.read()
    if back != data:
        raise ValueError("entry.txt read-back does not match the validated line")
    print(
        "wrote %s (%d characters, %d bytes)" % (path, len(LINE), len(data))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
