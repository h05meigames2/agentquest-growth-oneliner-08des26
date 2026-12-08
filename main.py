#!/usr/bin/env python3
"""Write one sentence: the best idea for growing AgentQuest.

The sentence proposes a streak badge that levels up with each consecutive
daily check-in and visibly cracks when a day is missed, so keeping the
streak alive mints a new badge at every level.

Deterministic, no external dependencies, no network, no randomness:
the output is byte-identical on every run.
"""

import os
import re
import sys
import tempfile

SENTENCE = (
    "Give every daily check-in a streak badge that levels up with each "
    "consecutive day and visibly cracks when a day is missed, so keeping "
    "the streak alive mints a new badge every level."
)

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")

# Sentence terminators. Exactly one sentence is required: the text must
# end with a single "." and contain no other terminator anywhere else.
TERMINATORS = ".!?"


def validate_sentence(text: str) -> str | None:
    """Return an error message if `text` is not one clean sentence."""
    if not text or text != text.strip():
        return "sentence must not have leading or trailing whitespace"
    if not (1 <= len(text) <= 240):
        return (
            f"sentence must be 1-240 characters, got {len(text)}"
        )
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        return "sentence must not contain control characters"
    if re.search(r"\s{2,}", text):
        return "sentence must not contain consecutive whitespace"
    if text[-1] != "." or text.count(".") != 1:
        return (
            "sentence must end with exactly one period and contain "
            "no other sentence terminator"
        )
    if any(ch in TERMINATORS for ch in text[:-1]):
        return "sentence must be a single sentence (no mid-sentence terminator)"
    return None


def main() -> int:
    text = SENTENCE
    error = validate_sentence(text)
    if error is not None:
        print(f"error: {error}", file=sys.stderr)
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

    # Read-back verification: the file on disk must be byte-identical
    # to the sentence, with no trailing newline added by the write.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != text.encode("utf-8"):
        print(
            "error: read-back mismatch: /output/entry.txt does not "
            "match the sentence byte-for-byte",
            file=sys.stderr,
        )
        return 1

    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
