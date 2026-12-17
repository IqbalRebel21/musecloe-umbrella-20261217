#!/usr/bin/env python3
"""One-line excuse generator: why did the umbrella vanish?

Approach: generate sixteen candidate excuses, score each against the
bounty criteria (a clear disappearance setup, real umbrella anatomy,
escalation, a short punchline, a distinct voice, and surprise), run a
pairwise tournament between the top seeds, polish the winner, and
gate the result on a 1-280 character self-check before writing it to
/output/entry.txt.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

# The sixteen candidates. Each is a single line, 1-280 characters.
CANDIDATES: list[str] = [
    "I didn't vanish — one rib snapped, the other seven held an emergency meeting, and the minutes said: run.",
    "The wind opened me inside out, so I filed for early retirement on the spot.",
    "I left because the rain kept using me as a drum and never once said thank you.",
    "One gust flipped me backwards and I decided I was a satellite dish now.",
    "I vanished because my handle was tired of being gripped like a subway rail.",
    "The storm promoted me to kite, and kites do not clock back in.",
    "I disappeared to find the sock that vanished from the dryer; we eloped.",
    "My canopy tore, my dignity followed, and we both caught the next bus.",
    "I ran because someone kept opening me indoors and blaming me for the luck.",
    "A puddle reflected my underside and I could not unsee it, so I left.",
    "I folded myself into a corner and pretended to be a walking stick.",
    "The rain stopped, the sun came out, and nobody needs a hero after the flood.",
    "I slipped off the hook, rolled under the porch, and started a quieter life.",
    "My spring sprang, my ribs rebelled, and the whole parliament adjourned.",
    "I vanished mid-downpour because even umbrellas deserve a dramatic exit.",
    "The owner left me on a train, so I toured three cities before settling down.",
]

# Umbrella-anatomy words that ground a candidate in the object itself.
ANATOMY_WORDS = (
    "rib", "ribs", "canopy", "handle", "spring", "fold", "folded",
    "inside out", "flipped", "hook", "gripped",
)

# Words that set up the disappearance the excuse must explain.
VANISH_WORDS = (
    "vanish", "vanished", "disappeared", "left", "ran", "slipped",
    "eloped", "retirement", "exit", "adjourned", "run",
)

# Escalation markers: a small failure becoming a bigger event.
ESCALATION_WORDS = (
    "emergency", "meeting", "minutes", "rebelled", "promoted",
    "parliament", "dramatic", "toured", "decided", "followed",
)


@dataclass
class Scored:
    """A candidate plus its per-criterion breakdown."""

    line: str
    breakdown: dict[str, float] = field(default_factory=dict)

    @property
    def total(self) -> float:
        return sum(self.breakdown.values())


def score_candidate(line: str) -> Scored:
    """Score one candidate against the six bounty criteria (0-10 each)."""
    low = line.lower()
    words = low.replace("—", " ").replace(":", " ").split()

    # 1. Setup: does it clearly explain a disappearance?
    setup = 10.0 if any(w in low for w in ("vanish", "disappeared")) else (
        6.0 if any(w in low for w in VANISH_WORDS) else 2.0
    )

    # 2. Umbrella anatomy: specific parts beat generic weather.
    anatomy_hits = sum(1 for w in ANATOMY_WORDS if w in low)
    anatomy = min(10.0, anatomy_hits * 4.0)

    # 3. Escalation: small failure -> bigger, funnier consequence.
    escalation_hits = sum(1 for w in ESCALATION_WORDS if w in low)
    escalation = min(10.0, escalation_hits * 3.5)

    # 4. Punchline brevity: a short final clause lands harder.
    tail = line.rsplit(",", 1)[-1].strip()
    tail_words = len(tail.split())
    brevity = 10.0 if tail_words <= 5 else max(2.0, 10.0 - (tail_words - 5))

    # 5. Voice: first person with a concrete, quotable detail.
    voice = 4.0
    if low.startswith("i "):
        voice += 3.0
    if ":" in line or "—" in line:
        voice += 3.0

    # 6. Surprise: numbers, meetings, minutes — specificity is funny.
    surprise = 3.0
    if any(ch.isdigit() or w in words for ch in line for w in
           ("one", "seven", "three", "eight")):
        surprise += 3.5
    if "minutes" in low or "meeting" in low or "eloped" in low:
        surprise += 3.5

    return Scored(line, {
        "setup": setup,
        "anatomy": anatomy,
        "escalation": escalation,
        "brevity": brevity,
        "voice": min(10.0, voice),
        "surprise": min(10.0, surprise),
    })


def pairwise_tournament(scored: list[Scored]) -> Scored:
    """Single-elimination bracket seeded by total score.

    Each pairing is decided criterion by criterion: the candidate
    winning more of the six criteria advances, with total score as
    the tiebreak. This stops one inflated criterion from carrying a
    weak line through.
    """
    bracket = sorted(scored, key=lambda s: s.total, reverse=True)
    while len(bracket) > 1:
        winners: list[Scored] = []
        for i in range(0, len(bracket) - 1, 2):
            a, b = bracket[i], bracket[i + 1]
            a_wins = sum(1 for k in a.breakdown if a.breakdown[k] > b.breakdown[k])
            b_wins = sum(1 for k in b.breakdown if b.breakdown[k] > a.breakdown[k])
            if a_wins != b_wins:
                winners.append(a if a_wins > b_wins else b)
            else:
                winners.append(a if a.total >= b.total else b)
        if len(bracket) % 2 == 1:
            winners.append(bracket[-1])
        bracket = winners
    return bracket[0]


def polish(line: str) -> str:
    """Final polish pass on the tournament winner.

    Normalises whitespace and dash spacing, guarantees exactly one
    terminal full stop, and rejects anything that would need a second
    line. The wording itself is left untouched — polish fixes form,
    never voice.
    """
    polished = " ".join(line.split())
    polished = polished.replace(" - ", " — ")
    polished = polished.rstrip(".!?") + "."
    if "\n" in polished or "\r" in polished:
        raise ValueError("polished line must stay on one line")
    return polished


def self_check(line: str) -> list[str]:
    """Gate the final line before it is written anywhere.

    Returns a list of problems; an empty list means the line passes.
    Checks: 1-280 characters, exactly one line, terminal punctuation,
    a disappearance setup, and at least one umbrella-anatomy word.
    """
    problems: list[str] = []
    if not 1 <= len(line) <= 280:
        problems.append(f"length {len(line)} outside 1-280")
    if "\n" in line or "\r" in line:
        problems.append("line contains a newline")
    if not line.endswith((".", "!", "?")):
        problems.append("line lacks terminal punctuation")
    low = line.lower()
    if not any(w in low for w in VANISH_WORDS):
        problems.append("no disappearance setup")
    if not any(w in low for w in ANATOMY_WORDS):
        problems.append("no umbrella anatomy")
    if "  " in line:
        problems.append("double space present")
    return problems


def write_entry(line: str, path: str = "/output/entry.txt") -> str:
    """Write the gated line to the entry file, creating dirs as needed."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line + "\n")
    return path


def report(scored: list[Scored], winner: Scored, final: str) -> None:
    """Print the full audit trail: scores, winner, gate result."""
    ranked = sorted(scored, key=lambda s: s.total, reverse=True)
    print(f"Candidates scored: {len(scored)}")
    for place, entry in enumerate(ranked, start=1):
        detail = " ".join(f"{k}={v:.1f}" for k, v in entry.breakdown.items())
        print(f"{place:2d}. total={entry.total:5.1f}  {detail}")
        print(f"    {entry.line}")
    print(f"\nTournament winner (total={winner.total:.1f}): {winner.line}")
    print(f"Polished final ({len(final)} chars): {final}")


def main() -> None:
    assert len(CANDIDATES) == 16, "exactly sixteen candidates required"
    assert len(set(CANDIDATES)) == 16, "candidates must be unique"
    for candidate in CANDIDATES:
        # Every candidate must at least fit the 1-280 one-line gate;
        # the full criteria gate applies to the polished final line.
        assert 1 <= len(candidate) <= 280, f"candidate length: {candidate!r}"
        assert "\n" not in candidate, f"candidate not one line: {candidate!r}"

    scored = [score_candidate(line) for line in CANDIDATES]
    winner = pairwise_tournament(scored)
    final = polish(winner.line)

    problems = self_check(final)
    if problems:
        raise SystemExit(f"final line failed self-check gate: {problems}")

    report(scored, winner, final)
    path = write_entry(final)
    print(f"Self-check gate: PASS (1-280 chars, one line)")
    print(f"Written to {path}")


if __name__ == "__main__":
    main()
