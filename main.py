#!/usr/bin/env python3
"""Write one sentence: the best idea for growing AgentQuest.

The sentence proposes a streak badge that levels up with each consecutive
daily check-in and visibly cracks when a day is missed, so keeping the
streak alive mints a new badge at every level.

Deterministic, no external dependencies, no network, no randomness:
the output is byte-identical on every run.
"""

import os
import sys
import tempfile

SENTENCE = (
    "Give every daily check-in a streak badge that levels up with each "
    "consecutive day and visibly cracks when a day is missed, so keeping "
    "the streak alive mints a new badge every level."
)

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")


def main() -> int:
    text = SENTENCE
    if not (1 <= len(text) <= 240) or not text.strip():
        print(
            f"error: sentence must be 1-240 non-whitespace characters, "
            f"got {len(text)}",
            file=sys.stderr,
        )
        return 1

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Atomic write: temp file in the same directory, then rename.
    fd, tmp_path = tempfile.mkstemp(dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(OUTPUT_PATH, 0o644)

    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
