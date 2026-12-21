#!/usr/bin/env python3
"""Snooze excuse v2: think of your career.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 200 characters,
      not only white space.
    * The entry is one sentence in English: a sleepy
      person asking their alarm for five more minutes.

How the judge ranks excuses, most important first:
    1. A funny one-line excuse for hitting snooze, a
       single sentence asking for five more minutes.
    2. A real comic idea, not a tired cliche.
    3. Fresh angle, the writer's own wording.
    4. Reads cleanly first time, plain English.
    5. Charm: a real sleepy person bargaining with an
       alarm, not a gag aimed at the reader.

Why v2 changes mechanism (round 1 verdict: 349/4279,
score 624037 — the dream-argument line placed top-8%,
so v2 only replaces it with a clearly stronger bargain):
    * V1 pleaded dream stakes; v2 bargains with the alarm
      as a party with interests. Getting up on the first
      ring makes the alarm redundant — snooze is its job
      security (criteria 2, 3 and 5 at once).
    * "Out of a job by breakfast" is the closing beat:
      the threat is timed to the same morning, which
      keeps it a sleepy negotiation, not a reader gag
      (criteria 4 and 5).
    * Rejected mechanisms: dream cliffhanger (same dream
      family as v1, no mechanism gain), blanket or pillow
      sentiment (well-worn frames, criterion 2), two-selves
      fairness plea (argues with the reader, not the
      alarm, criterion 5).

The validate() helper re-checks the gate and the design
locks before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 200

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

ENTRY = "Five more minutes, please — if I get up on the first ring, you'll be out of a job by breakfast."


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: the plea opens the single sentence.
    assert text.startswith("Five more minutes, please")
    # One sentence: exactly one full stop, at the end.
    assert text.count(".") == 1 and text.endswith(".")
    # Criterion 5: the bargain is with the alarm itself —
    # its job is the stakes, named last.
    assert text.index("first ring") < text.index("out of a job")
    assert text.endswith("out of a job by breakfast.")
    # Revision lock (v2): no exclamation or question mark —
    # a sleepy bargain pleads, it does not shout
    # (criterion 5); the alarm is addressed, never named
    # as a device, so the job threat reads as talk
    # between two parties (criterion 5).
    assert "!" not in text and "?" not in text
    assert "alarm" not in text
    # Second revision: the job stakes are named once —
    # repeating them would turn a bargain into a lecture
    # (criteria 4 and 5).
    assert text.count("job") == 1
    assert len(text.split()) <= 21, len(text.split())
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
