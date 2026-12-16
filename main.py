#!/usr/bin/env python3
"""The Printer's Defence -- a one-liner, chosen by a deterministic scorer.

The brief: the line must be the printer's OWN excuse, in the first person,
family-friendly, plain English, no brands, no links. A judge weighs whether
it is really the printer speaking, whether it is funny at first read,
originality, brevity and timing, and cleanliness.

Rather than hardcoding a favourite, this program holds a pool of authored
candidate lines and ranks them with named, inspectable criteria drawn from
one-liner craft:

* one semantic reversal (setup expectation, then a turn),
* the punch word last, with nothing trailing after it,
* a specific, concrete printer detail beats a generic complaint,
* register collision -- courtroom / machine-status language rubbing against
  personal feelings,
* brevity in the 60-110 character sweet spot,
* never explaining the joke.

Run modes:
    python3 main.py          print the winning line, write entry.txt
    python3 main.py --list   every candidate with score and reasons
    python3 main.py --check  assert gates + determinism, print OK

Python 3 standard library only. No randomness anywhere: the same pool always
produces the same ranking.
"""

from __future__ import annotations

import os
import re
import sys

# --------------------------------------------------------------------------
# Candidate pool. Every line is the printer speaking in the first person,
# anchored in a behaviour every office worker has personally witnessed:
# the flawless test page, the worst-moment jam, "offline" while sitting
# right there, forty-seven copies, months of low-toner warnings, blank
# pages, the hostage queue, working only when threatened or restarted.
# --------------------------------------------------------------------------

CANDIDATES: list[str] = [
    "In my defence, I only jam on important documents; I have a sense of occasion.",
    "I was never offline; I was right here, watching you reboot everything else first.",
    "Your test page printed perfectly; I simply refuse to perform under deadline.",
    "I warned you about low toner for six months; today I finally meant it.",
    "Your forty-seven copies are ready; I took your repeated clicking as enthusiasm.",
    "I printed the blank pages to give your argument room to breathe.",
    "I am holding your queue hostage until tray two is refilled; send paper, not apologies.",
    "You threatened to replace me, so naturally my next page printed perfectly.",
    "I jammed on page one because page one is where the drama belongs.",
    "My ink ran out weeks ago; the faded pages were me being brave.",
    "I printed your essay upside down so you would finally read it closely.",
    "The paper tray was empty, yet somehow this became my character flaw.",
    "I only garble the pages you cannot afford to reprint; call it timing.",
    "Restart me a fourth time and I shall print the test page flawlessly.",
    "I saved your document for later; later is my favourite setting.",
    "Your deadline moved me deeply, so I moved your job to the back of the queue.",
]

# --------------------------------------------------------------------------
# Hard gate: brief compliance. A line that fails is not scored at all.
# --------------------------------------------------------------------------

MAX_CHARS = 180

BRANDS = {
    "hp", "canon", "epson", "brother", "xerox", "lexmark", "ricoh",
    "samsung", "dell", "apple", "microsoft", "google", "adobe",
}

PROFANITY = {
    "damn", "hell", "stupid", "idiot", "hate", "kill", "shut up",
    "bloody", "crap", "sucks",
}

LINK_RE = re.compile(r"(https?://|www\.|\.(com|net|org|io|fun)\b|@)", re.I)
WORD_RE = re.compile(r"[a-z']+")


def gate_violations(line: str) -> list[str]:
    """Return every brief violation in *line* (empty list means clean)."""
    problems: list[str] = []
    if "\n" in line or "\r" in line:
        problems.append("not a single line")
    if not line.strip():
        problems.append("empty")
    if len(line) > MAX_CHARS:
        problems.append(f"over {MAX_CHARS} characters ({len(line)})")
    if LINK_RE.search(line):
        problems.append("contains a link or handle")
    words = set(WORD_RE.findall(line.lower()))
    brands = sorted(words & BRANDS)
    if brands:
        problems.append("brand name(s): " + ", ".join(brands))
    lowered = line.lower()
    rude = sorted(w for w in PROFANITY if re.search(rf"\b{re.escape(w)}\b", lowered))
    if rude:
        problems.append("not family-friendly: " + ", ".join(rude))
    return problems


# --------------------------------------------------------------------------
# Scoring criteria. Each returns (points, reason) so --list can explain
# exactly why a line ranked where it did.
# --------------------------------------------------------------------------

FIRST_PERSON = {"i", "my", "me", "mine", "myself", "i'm", "i've", "i'll", "i'd"}

# Concrete things only a printer would mention about itself.
PRINTER_NOUNS = {
    "jam", "jammed", "toner", "tray", "offline", "queue", "copies", "copy",
    "blank", "ink", "paper", "test page", "page", "pages", "reprint",
    "garble", "restart", "reboot", "document", "documents", "printed",
    "printing", "apologies",
}

# Courtroom / machine-status register.
FORMAL_REGISTER = {
    "defence", "defense", "offline", "jam", "jammed", "queue", "hostage",
    "setting", "status", "error", "warning", "warned", "naturally",
    "shall", "finally", "character flaw",
}

# Personal-feeling register -- the collision with the formal one is funny.
FEELING_WORDS = {
    "occasion", "spirit", "enthusiasm", "brave", "drama", "deeply",
    "favourite", "refuse", "watching", "believe", "meant", "timing",
    "breathe", "closely", "perfectly", "flawlessly",
}

# Words that signal the turn: the expectation flips here.
REVERSAL_MARKERS = {
    "only", "never", "simply", "finally", "naturally", "yet", "so",
    "until", "because", "somehow", "right here",
}

# Specific numbers / durations beat vague complaints.
SPECIFIC_RE = re.compile(
    r"\b(one|two|three|four|fourth|six|forty-seven|weeks|months|"
    r"page one|tray two|first)\b"
)

# Filler and joke-explaining: the two classic ways to kill a punchline.
FILLER = {"very", "really", "just", "actually", "basically", "literally", "quite"}
EXPLAINING = ("which means", "in other words", "that is why", "the joke", "get it")

# Strong closing words: a concrete noun or a loaded abstract noun.
# Deliberately no pronouns -- ending on "it" is timing, not a punch word.
STRONG_ENDINGS = {
    "occasion", "first", "deadline", "enthusiasm", "hostage", "perfectly",
    "flawlessly", "timing", "queue", "setting", "brave", "closely",
    "belongs", "flaw", "breathe", "apologies",
}


def _contains(line_lower: str, phrases: set[str]) -> list[str]:
    hits = []
    for phrase in sorted(phrases):
        if " " in phrase:
            if phrase in line_lower:
                hits.append(phrase)
        elif re.search(rf"\b{re.escape(phrase)}\b", line_lower):
            hits.append(phrase)
    return hits


def score(line: str) -> tuple[float, list[str]]:
    """Score one candidate; higher is funnier by the named criteria."""
    lower = line.lower()
    words = WORD_RE.findall(lower)
    reasons: list[str] = []
    total = 0.0

    # 1. The printer's own voice: first person, early and unmistakable.
    voice = [w for w in words if w in FIRST_PERSON]
    if voice:
        points = min(3.0, 1.5 + 0.5 * len(voice))
        total += points
        reasons.append(f"printer's own voice x{len(voice)} (+{points:.1f})")
    else:
        total -= 4.0
        reasons.append("not first person (-4.0)")

    # 2. Concrete printer detail: specific nouns only a printer owns.
    nouns = _contains(lower, PRINTER_NOUNS)
    if nouns:
        points = min(4.0, 1.2 * len(nouns))
        total += points
        reasons.append(f"concrete detail {nouns} (+{points:.1f})")

    # 3. Register collision: formal/status language + personal feeling.
    formal = _contains(lower, FORMAL_REGISTER)
    feelings = _contains(lower, FEELING_WORDS)
    if formal and feelings:
        total += 3.0
        reasons.append(f"register collision {formal} x {feelings} (+3.0)")
    elif formal or feelings:
        total += 1.0
        reasons.append("single register only (+1.0)")

    # 4. One semantic reversal.
    turns = _contains(lower, REVERSAL_MARKERS)
    if turns:
        points = min(2.0, 1.0 * len(turns))
        total += points
        reasons.append(f"reversal marker {turns} (+{points:.1f})")

    # 5. Specificity: a number or duration you can picture. Distinct
    # details only -- repeating "page one" is emphasis, not two details.
    specific = sorted(set(SPECIFIC_RE.findall(lower)))
    if specific:
        points = min(2.0, 1.0 * len(specific))
        total += points
        reasons.append(f"specific detail {specific} (+{points:.1f})")

    # 6. Punch last: short final clause ending on a strong word.
    clauses = re.split(r"[;:]", line)
    final_clause = clauses[-1].strip().rstrip(".!?")
    final_words = WORD_RE.findall(final_clause.lower())
    if final_words and final_words[-1] in STRONG_ENDINGS:
        total += 2.5
        reasons.append(f"punch word last: '{final_words[-1]}' (+2.5)")
    # Final-clause length only means something when the line actually has
    # a setup/turn split; a single-clause line is judged on total length.
    if len(clauses) > 1:
        if 2 <= len(final_words) <= 7:
            total += 1.5
            reasons.append(f"short final clause ({len(final_words)} words) (+1.5)")
        elif len(final_words) > 10:
            total -= 1.0
            reasons.append(f"final clause rambles ({len(final_words)} words) (-1.0)")

    # 7. Length sweet spot: long enough for a turn, short enough to land.
    length = len(line)
    if 60 <= length <= 110:
        total += 2.0
        reasons.append(f"length sweet spot {length} chars (+2.0)")
    elif 45 <= length < 60 or 110 < length <= 130:
        total += 0.5
        reasons.append(f"length acceptable {length} chars (+0.5)")
    else:
        total -= 1.5
        reasons.append(f"length off-target {length} chars (-1.5)")

    # 8. Penalties: filler, and explaining the joke after it lands.
    filler = [w for w in words if w in FILLER]
    if filler:
        total -= 0.75 * len(filler)
        reasons.append(f"filler {filler} (-{0.75 * len(filler):.2f})")
    for phrase in EXPLAINING:
        if phrase in lower:
            total -= 3.0
            reasons.append(f"explains the joke: '{phrase}' (-3.0)")

    return round(total, 2), reasons


def ranked() -> list[tuple[float, str, list[str]]]:
    """All gate-clean candidates, best first. Deterministic tie-break:
    higher score, then shorter line, then alphabetical."""
    rows = []
    for line in CANDIDATES:
        if gate_violations(line):
            continue
        points, reasons = score(line)
        rows.append((points, line, reasons))
    rows.sort(key=lambda row: (-row[0], len(row[1]), row[1]))
    return rows


def winner() -> str:
    rows = ranked()
    if not rows:
        raise SystemExit("no candidate passed the brief gate")
    return rows[0][1]


def write_entry(line: str) -> str:
    """Write the winning line to /output/entry.txt, falling back to
    ./entry.txt when /output is not writable. Returns the path used."""
    for path in ("/output/entry.txt", os.path.join(os.getcwd(), "entry.txt")):
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(line + "\n")
            return path
        except OSError:
            continue
    raise SystemExit("could not write entry.txt anywhere")


def run_check() -> None:
    """Assert the brief gate, pool hygiene, and full determinism."""
    assert len(CANDIDATES) >= 12, "pool too small to be a real contest"
    assert len(set(CANDIDATES)) == len(CANDIDATES), "duplicate candidates"
    for line in CANDIDATES:
        problems = gate_violations(line)
        assert not problems, f"gate failed for {line!r}: {problems}"
        words = set(WORD_RE.findall(line.lower()))
        assert words & FIRST_PERSON, f"not the printer speaking: {line!r}"
    first = ranked()
    second = ranked()
    assert first == second, "ranking is not deterministic"
    best = first[0][1]
    assert "\n" not in best and len(best) <= MAX_CHARS
    # The gate must actually bite: feed it violations and expect rejection.
    assert gate_violations("Visit www.example.com, I jammed.")  # link
    assert gate_violations("I am a Canon and I jammed.")        # brand
    assert gate_violations("I jammed, damn it.")                # profanity
    assert gate_violations("I " + "jam " * 60)                  # too long
    assert gate_violations("line one\nline two")                # two lines
    print("OK")


def main(argv: list[str]) -> int:
    if "--check" in argv:
        run_check()
        return 0
    if "--list" in argv:
        for rank, (points, line, reasons) in enumerate(ranked(), start=1):
            print(f"{rank:2d}. [{points:5.2f}] ({len(line)} chars) {line}")
            for reason in reasons:
                print(f"      - {reason}")
        return 0
    line = winner()
    path = write_entry(line)
    print(line)
    print(f"(written to {path})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
