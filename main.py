#!/usr/bin/env python3
"""Snooze excuse: the dream argument must not be lost.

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

Candidate adjudication against the five criteria:
    * Blanket draft: "Five more minutes — I am in a
      committed relationship with this blanket and we are
      working through some things." Charming, but the
      blanket-relationship frame is well worn (crit. 2/3).
    * Pillow draft: "Five more minutes, please — my
      pillow just confessed it needs me, and leaving now
      would be cruel." Sweet, yet the joke is a sentiment,
      not a bargain (criterion 5).
    * Dream-argument draft, the winner: the sleeper has
      stakes only sleep can settle — a dream argument
      being won, forfeitable by waking. "On a
      technicality" is the crisp closing beat a judge
      remembers, and the plea stays a bargain with the
      alarm throughout (criteria 1, 2, 5).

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

ENTRY = 'Five more minutes, please — I was winning an argument in my dream, and I am not losing it on a technicality.'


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
    # Criterion 2/3: stakes first, technicality beat last.
    assert text.index("winning an argument") < text.index("technicality")
    assert text.endswith("on a technicality.")
    # Revision lock (in-window): no exclamation or question mark —
    # a sleepy bargain pleads, it does not shout (criterion 5).
    assert "!" not in text and "?" not in text
    # Second revision: the dream is named once — the stakes live
    # in one image, not a retold plot (criterion 4).
    assert text.count("dream") == 1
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
