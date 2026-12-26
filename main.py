#!/usr/bin/env python3
"""Write one clean excuse for dozing off in a meeting.

The gag is built from a specific, recognisable meeting detail rather than a
generic "I was tired" apology: a supposedly quick sync reaches slide 47,
repeats slide 12, and the speaker's brain treats "sync" as an instruction
to match the earlier slide and power down.  That gives the line a setup a
worker could plausibly blurt out, followed by the offline/power-saving
twist, all inside the 160-character gate.
"""

import os
import sys
from pathlib import Path

MAX_CHARS = 160

# Apostrophes are typographic in the final line; the checks below therefore
# look for plain substrings that survive either apostrophe style.
LINE = (
    "Sorry—I nodded off at slide 47 of the ‘quick sync’. "
    "My brain heard ‘sync,’ matched it to slide 12, "
    "and went offline to save power."
)

REQUIRED_FRAGMENTS = ("nodded off", "slide 47", "quick sync", "offline")
FORBIDDEN_FRAGMENTS = ("\n", "\r", "\t", "  ")


def validate(line: str) -> None:
    """Fail loudly instead of emitting an entry the gate would reject."""
    if not line.strip():
        raise ValueError("entry is blank")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, gate allows {MAX_CHARS}")
    for fragment in REQUIRED_FRAGMENTS:
        if fragment not in line:
            raise ValueError(f"entry lost its setup fragment: {fragment!r}")
    for fragment in FORBIDDEN_FRAGMENTS:
        if fragment in line:
            raise ValueError(f"entry contains forbidden fragment: {fragment!r}")
    if line != line.strip():
        raise ValueError("entry has leading or trailing whitespace")
    # Blurt test: the excuse must survive being said in one breath the
    # moment its speaker wakes up, so it stays two short sentences with
    # the apology first and no subordinate-clause maze before the twist.
    sentences = [part for part in line.split(". ") if part.strip()]
    if len(sentences) != 2:
        raise ValueError("excuse must land in exactly two sentences")
    if not sentences[0].startswith("Sorry"):
        raise ValueError("excuse must open with the apology")
    if len(line) > MAX_CHARS - 20:
        raise ValueError("excuse is crowding the gate; trim it for pace")


def output_candidates() -> list[Path]:
    """Preferred destination first, then a local fallback for test runs."""
    candidates: list[Path] = []
    override = os.environ.get("OUTPUT_PATH")
    if override:
        candidates.append(Path(override))
    candidates.append(Path("/output/entry.txt"))
    candidates.append(Path.cwd() / "entry.txt")
    # De-duplicate while keeping the priority order intact.
    seen: set[Path] = set()
    unique: list[Path] = []
    for candidate in candidates:
        if candidate not in seen:
            seen.add(candidate)
            unique.append(candidate)
    return unique


def write_entry(line: str) -> Path:
    """Write the line, falling back only when a destination is unwritable."""
    last_error: OSError | None = None
    for destination in output_candidates():
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(line + "\n", encoding="utf-8")
            return destination
        except OSError as error:  # e.g. /output absent outside the harness
            last_error = error
            continue
    raise RuntimeError(f"could not write entry anywhere: {last_error}")


def main() -> int:
    validate(LINE)
    destination = write_entry(LINE)
    print(f"wrote {len(LINE)} chars to {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
