"""Cold brew concentrate recipe entry for make.fun.

Writes one short, repeatable home cold-brew formula to a text file.
The entry is deliberately dense: exact weights, a grind cue anyone
can judge by eye, a fixed steep time, a dilution ratio, and the one
habit that keeps the concentrate sweet instead of bitter.
"""

import os
import stat
import sys

# The entry text. Keep it between 1 and 180 UTF-8 characters.
# Ratio notes: 100 g coffee to 1000 g water is a 1:10 concentrate,
# strong enough to dilute 1:1 and still taste full over ice.
ENTRY = (
    "100g coarse coffee (like sea salt) + 1000g filtered cold water "
    "in jar; stir, cover, steep 14h room temp; filter slowly, never "
    "squeeze grounds (bitterness!); dilute 1:1 over ice."
)

MIN_CHARS = 1
MAX_CHARS = 180
DEFAULT_PATH = "/output/entry.txt"


def validate(text):
    """Check that text is a legal entry: 1-180 UTF-8 characters.

    Raises ValueError with a plain explanation when it is not.
    Returns the character count when the text is valid.
    """
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    # Round-trip through UTF-8 so unencodable text fails here,
    # before anything is written to disk.
    encoded = text.encode("utf-8")
    decoded = encoded.decode("utf-8")
    count = len(decoded)
    if count < MIN_CHARS:
        raise ValueError("entry is empty; need at least 1 character")
    if count > MAX_CHARS:
        raise ValueError(
            "entry is %d characters; limit is %d" % (count, MAX_CHARS)
        )
    return count


def write_entry(path):
    """Validate ENTRY and write it to path, then read it back.

    Creates parent directories as needed, sets mode 0644, and
    verifies the file on disk matches the entry exactly.
    Returns the character count written.
    """
    count = validate(ENTRY)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY)
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != ENTRY:
        raise ValueError("read-back mismatch for %s" % path)
    return count


def main(argv):
    """Entry point: optional argv[1] is the output path."""
    if len(argv) > 2:
        print("usage: python3 main.py [output-path]", file=sys.stderr)
        return 2
    path = argv[1] if len(argv) > 1 else DEFAULT_PATH
    try:
        count = write_entry(path)
    except (OSError, ValueError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (count, path))
    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
