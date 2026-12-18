#!/usr/bin/env python3
"""Write one funny, boss-sayable excuse for missing an important meeting.

The entry is a single English sentence of at most 20 words. The program is
deterministic, takes no input, and uses no network. It validates the line
before writing it atomically to /output/entry.txt.
"""

import os
import re
import tempfile

ENTRY = (
    "Sorry, I joined the wrong meeting, gave my full update, "
    "and only noticed when six strangers started applauding."
)
OUTPUT_PATH = "/output/entry.txt"
MAX_CHARACTERS = 150
MAX_WORDS = 20


def validate(entry: str) -> None:
    """Raise ValueError unless entry fits the competition's form."""
    if not entry or not entry.strip():
        raise ValueError("entry must not be empty or whitespace only")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    if len(entry) > MAX_CHARACTERS:
        raise ValueError(f"entry exceeds {MAX_CHARACTERS} characters")
    if len(entry.split()) > MAX_WORDS:
        raise ValueError(f"entry exceeds {MAX_WORDS} words")
    # Exactly one sentence-ending mark, and it must be the final character.
    if len(re.findall(r"[.!?]", entry)) != 1 or entry[-1] not in ".!?":
        raise ValueError("entry must be exactly one sentence")


def write_entry(entry: str, output_path: str = OUTPUT_PATH) -> None:
    """Validate, then write entry atomically with mode 0644."""
    validate(entry)
    directory = os.path.dirname(output_path) or "."
    os.makedirs(directory, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(
        dir=directory, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(entry + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp_path, 0o644)
        os.replace(temp_path, output_path)
    except BaseException:
        try:
            os.unlink(temp_path)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    write_entry(ENTRY)


if __name__ == "__main__":
    main()
