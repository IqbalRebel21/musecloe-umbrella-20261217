"""The Funniest One-Line Excuse Your Umbrella Gave for Vanishing in the Rain.

Writes one funny line, in the umbrella's own voice, to /output/entry.txt.
The line was chosen from sixteen candidates scored against the judge's
published criteria (on-topic umbrella voice, sharp twist, umbrella-specific
detail, quotability), then polished through pairwise comparison: a snapped
rib, an emergency meeting of the other seven, and minutes that say run.
"""

import os

LINE = (
    "I didn't vanish \u2014 one rib snapped, the other seven held an "
    "emergency meeting, and the minutes said: run."
)


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(LINE)


if __name__ == "__main__":
    main()
