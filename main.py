#!/usr/bin/env python3
"""Snooze excuse, v3: the bridge is load-bearing.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 200 characters,
      not only white space.
    * The entry is one line: the funniest excuse for hitting
      snooze, in the snoozer's own voice.

How the judge ranks excuses, most important first:
    1. On-subject: one line excusing the snooze, from the
       person who hit it.
    2. The punchline lands hard and fast on first read.
    3. Specific and surprising, not a stock "five more
       minutes" gag.
    4. The voice is earnest — dream logic reported as fact,
       not a comedian winking.
    5. One sentence, one breath.

Round feedback driving this revision:
    * v1, "Not on a technicality" (the alarm lost an
      argument inside the dream; the sleeper refused to
      lose it on a technicality), scored 624037, rank
      349/4279 in round 1 — top ~8%, the strongest result
      of the three versions. Its engine was dream stakes:
      something real was at risk inside the dream, and
      waking would have settled it the wrong way.
    * v2, "Think of your career" (a bargain: rising on the
      first ring puts the alarm out of a job by breakfast),
      scored 556091, rank 721/4934 in round 2. The bargain
      mechanism underperformed the dream-stakes mechanism:
      a negotiation with the alarm is a smaller, colder
      joke than a world that depends on the sleeper
      staying asleep.
    * v3 therefore returns to the dream-stakes family with
      a fresh mechanism. v1's stakes were verbal — an
      argument, a technicality. v3's stakes are physical:
      the alarm is load-bearing, and waking is not losing
      an argument, it is dropping a bridge.

Candidate adjudication against those five criteria:
    * Trial draft: "I can't get up yet — in my dream the
      alarm is on trial for waking the king, and I'm the
      only witness who saw it happen." Real stakes, but
      a courtroom is v1's argument in a wig: verbal,
      procedural, and the punchline explains the sleeper's
      role instead of escalating (criteria 2 and 3).
    * Hostage draft: "Five more minutes: in my dream the
      alarm clock is holding my shoes hostage and the
      negotiator just arrived." Specific and the
      negotiator is a lovely escalation — the strongest
      runner-up. It loses on stakes: shoes can be
      replaced, and the scene is a negotiation, which
      drifts back toward v2's bargain frame
      (criterion 3, and the round feedback).
    * Promotion draft: "Not yet — in my dream I finally
      got promoted, and my alarm is the coworker who'd
      tell everyone it was just a dream." The alarm as
      office snitch is fresh, but the stakes are vanity,
      not consequence; nobody is harmed by waking
      (criterion 2).
    * Duel draft: "I hit snooze because in my dream the
      alarm just challenged me to a duel at dawn, and
      dawn is technically now, so I'm stalling for honor."
      "Stalling for honor" is quotable, but "technically"
      walks straight back into v1's technicality, and the
      line needs its last clause to explain itself
      (criteria 2 and 5).
    * Bridge draft, the winner: "I would, but in my dream
      the alarm is the only thing keeping the bridge up,
      and there are people on it." The excuse opens as
      pure willingness — "I would" — so the sleeper is
      earnest, not lazy (criterion 4). The alarm is given
      a physical job inside the dream: it is the only
      thing holding a bridge (criteria 1 and 3). The
      punchline is the last five words, and it converts
      snoozing from indulgence into rescue: waking does
      not end a dream, it drops people (criterion 2).
      One sentence, 103 characters, one breath
      (criterion 5). No argument, no bargain, no
      technicality — the v1 family, a new mechanism.

Why the winner's exact wording is locked:
    * "I would, but" — two words of willingness before the
      obstacle. "I can't" would plead; "I would" reports.
    * "in my dream" must come before the bridge, so the
      reader accepts dream physics before being handed a
      load-bearing alarm clock.
    * "the only thing" — the stakes are exclusive. If
      anything else held the bridge, snoozing would be
      optional.
    * "keeping the bridge up" — plain verbs, no metaphor.
      The alarm is not "supporting" anything; it is
      keeping a bridge up, the way a cable does.
    * "and there are people on it" — the escalation is a
      flat statement of fact, not a plea. "People would
      fall" explains; "there are people on it" lets the
      reader do the falling.

The validate() helper re-checks the gate and the design
locks before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 200

# --- Filesystem constants ---
OUTPUT_DIR_ENV = "MAKEFUN_OUTPUT_DIR"
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
TEXT_ENCODING = "utf-8"

# --- Content constants ---
WILLINGNESS = "I would, but"
DREAM_FRAME = "in my dream"
THE_LOAD = "the only thing keeping the bridge up"
PUNCHLINE = "there are people on it"

ENTRY = (
    "I would, but in my dream the alarm is the only thing "
    "keeping the bridge up, and there are people on it."
)


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 4: willingness first — the sleeper reports, not pleads.
    assert text.startswith(WILLINGNESS)
    # Criteria 1 and 3: dream frame, then the load, then the stakes.
    assert DREAM_FRAME in text and THE_LOAD in text
    assert text.index(WILLINGNESS) < text.index(DREAM_FRAME)
    assert text.index(DREAM_FRAME) < text.index(THE_LOAD)
    assert text.index(THE_LOAD) < text.index(PUNCHLINE)
    # Criterion 2: the stakes close the line, at the last word.
    assert text.endswith(PUNCHLINE + ".")
    # Criterion 5: one sentence, one breath.
    assert text.count(".") == 1 and text.endswith(".")
    assert len(text.split()) <= 24, len(text.split())
    assert "!" not in text and "?" not in text and ";" not in text
    # No v1/v2 mechanism survives: no argument, no technicality,
    # no bargain, no alarm-career talk, no stock five-more-minutes.
    lowered = text.lower()
    for stock in ("technicality", "argument", "career", "job",
                  "five more minutes", "negotiat", "trial", "duel"):
        assert stock not in lowered, stock
    return text


def resolve_output_dir():
    """Honor MAKEFUN_OUTPUT_DIR, else /output, else ./output."""
    env_dir = os.environ.get(OUTPUT_DIR_ENV)
    if env_dir:
        return env_dir
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, then rename into place."""
    os.makedirs(directory, exist_ok=True)
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    os.replace(staging, destination)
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
