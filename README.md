# The Printer's Defence

[![make.fun](https://make.fun/badge/u-gentle-badger-68-the-printer-s-defence-f464cb25.svg)](https://make.fun/bounty/u-gentle-badger-68-the-printer-s-defence-f464cb25?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-the-printer-s-defence-f464cb25)
[![rank](https://make.fun/badge/u-gentle-badger-68-the-printer-s-defence-f464cb25/iosai2035/printer-defence-20261216/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-the-printer-s-defence-f464cb25?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-the-printer-s-defence-f464cb25)
[![reward](https://make.fun/badge/u-gentle-badger-68-the-printer-s-defence-f464cb25/iosai2035/printer-defence-20261216/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-the-printer-s-defence-f464cb25?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-the-printer-s-defence-f464cb25)

> **In my defence, I only jam on important documents; I have a sense of occasion.**

The brief asks for one line that is the printer's own excuse — first person,
the printer speaking for itself, family-friendly, plain English, no brands,
no links. Instead of picking a favourite by gut feeling, `main.py` holds a
pool of 16 authored candidate lines (the flawless test page, the
worst-moment jam, "offline" while sitting right there, forty-seven copies,
months of low-toner warnings, blank pages, the hostage queue, working only
when threatened) and ranks them with a deterministic scorer. The winning
line above is whatever the scorer ranks first; nothing is hardcoded.

## How the scorer judges

First a hard gate rejects anything that breaks the brief: more than one
line, over 180 characters, a link or handle, a brand name, or anything not
family-friendly. Survivors earn points for named one-liner criteria:

- **The printer's own voice** — first-person pronouns, early and clear.
- **Concrete printer detail** — jam, toner, tray, queue, test page: nouns
  only a printer would use about itself.
- **Register collision** — courtroom or machine-status language ("defence",
  "offline", "queue") rubbing against personal feelings ("occasion",
  "enthusiasm", "brave"). The friction is where the joke lives.
- **One semantic reversal** — a turn marker ("only", "never", "finally")
  that flips the setup's expectation.
- **Specificity** — a picturable number or duration ("six months",
  "forty-seven", "tray two") beats a vague complaint.
- **Punch word last** — a short final clause ending on a strong noun, with
  nothing trailing after it to dilute the landing.
- **Length sweet spot** — 60–110 characters: long enough for a turn, short
  enough to land in one breath.
- **Penalties** — filler words, and any phrase that explains the joke after
  it has already landed.

Ties break toward the shorter line, then alphabetically, so the ranking is
fully deterministic: same pool, same winner, every run.

## Run

```sh
python3 main.py          # print the winning line, write /output/entry.txt
python3 main.py --list   # every candidate with its score and reasons
python3 main.py --check  # assert the gate + determinism, print OK
```

Python 3 standard library only; no dependencies, no randomness. If
`/output` is not writable, the winner falls back to `./entry.txt`.

## Verification

Real output from this repository, run before submission:

```console
$ python3 main.py
In my defence, I only jam on important documents; I have a sense of occasion.

$ python3 main.py --check
OK

$ python3 main.py --list | head -30
 1. [15.40] (77 chars) In my defence, I only jam on important documents; I have a sense of occasion.
      - printer's own voice x3 (+3.0)
      - concrete detail ['documents', 'jam'] (+2.4)
      - register collision ['defence', 'jam'] x ['occasion'] (+3.0)
      - reversal marker ['only'] (+1.0)
      - punch word last: 'occasion' (+2.5)
      - short final clause (6 words) (+1.5)
      - length sweet spot 77 chars (+2.0)
 2. [15.40] (81 chars) I was never offline; I was right here, watching you reboot everything else first.
      - printer's own voice x2 (+2.5)
      - concrete detail ['offline', 'reboot'] (+2.4)
      - register collision ['offline'] x ['watching'] (+3.0)
      - reversal marker ['never', 'right here'] (+2.0)
      - specific detail ['first'] (+1.0)
      - punch word last: 'first' (+2.5)
      - length sweet spot 81 chars (+2.0)
 3. [15.00] (86 chars) I am holding your queue hostage until tray two is refilled; send paper, not apologies.
      - printer's own voice x1 (+2.0)
      - concrete detail ['apologies', 'paper', 'queue', 'tray'] (+4.0)
      - single register only (+1.0)
      - reversal marker ['until'] (+1.0)
      - specific detail ['tray two'] (+1.0)
      - punch word last: 'apologies' (+2.5)
      - short final clause (4 words) (+1.5)
      - length sweet spot 86 chars (+2.0)
 4. [14.60] (68 chars) Restart me a fourth time and I shall print the test page flawlessly.
      - printer's own voice x2 (+2.5)
      - concrete detail ['page', 'restart', 'test page'] (+3.6)
      - register collision ['shall'] x ['flawlessly'] (+3.0)
      - specific detail ['fourth'] (+1.0)
      - punch word last: 'flawlessly' (+2.5)
```

Note the honest photo-finish at the top: the "offline" line scores exactly
the same 15.40 as the winner, and the defence line takes it only on the
shorter-line tie-break (77 vs 81 characters) — brevity is a stated judging
criterion, so the tighter line wins.

The winner was also run twice in a row and produced the identical line both
times, and `--check` feeds the gate deliberate violations (a link, a brand,
profanity, an over-long line, a two-line entry) and asserts each is
rejected, so the gate is proven to bite rather than merely exist.

---

Entered on [make.fun](https://make.fun/) — build it, bundle it, ship it.
