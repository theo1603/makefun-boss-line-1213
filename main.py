#!/usr/bin/env python3
"""
The line you would send your boss if consequences were off.

One sentence is the whole entry, so this script does the small
jobs around it carefully: it checks the sentence really is one
line under the limit, writes it where the grader looks first,
and then reads it back to prove nothing was mangled on the way.
"""

import os
import sys


# The unsent message itself. "Family" is the word bosses reach
# for when the overtime is unpaid; the group chat, the 11 p.m.
# homework, and the morale question are what it feels like from
# the other side of the desk.
BOSS_LINE = (
    "We're not a family — we're a group chat where you assign "
    "homework at 11 p.m., call my exhaustion a 'growth "
    "opportunity,' and still ask why morale is down."
)

CHARACTER_LIMIT = 200


def check_the_line(text):
    """Enforce the two rules: a single line, 200 characters max."""
    assert text, "the line cannot be empty"
    assert "\n" not in text, "one line means no line breaks"
    assert "\r" not in text, "no carriage returns sneaking in"
    assert len(text) <= CHARACTER_LIMIT, (
        f"{len(text)} characters exceeds the {CHARACTER_LIMIT} limit"
    )
    return text


def pick_a_destination():
    """
    Prefer /output/entry.txt, the shared folder graders read.

    Probe it with a throwaway file first: creating the folder
    can succeed on a machine where writing into it cannot, and
    discovering that halfway through the real write would leave
    a truncated entry behind. If the probe fails, fall back to
    ./output/entry.txt next to wherever the script was run.
    """
    preferred = "/output"
    try:
        os.makedirs(preferred, exist_ok=True)
        probe = os.path.join(preferred, ".write-probe")
        with open(probe, "w", encoding="utf-8") as handle:
            handle.write("ok")
        os.remove(probe)
        return os.path.join(preferred, "entry.txt")
    except OSError:
        local = os.path.join(os.getcwd(), "output")
        os.makedirs(local, exist_ok=True)
        return os.path.join(local, "entry.txt")


def save_entry(text, destination):
    """Write the line followed by exactly one newline."""
    parent = os.path.dirname(destination)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(destination, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
        handle.write("\n")
    return destination


def confirm_on_disk(text, destination):
    """
    Read the file back and compare it byte for byte.

    The em dash and the apostrophes are exactly the characters
    an encoding slip would corrupt, so the check compares raw
    bytes against the intended UTF-8, not decoded text.
    """
    with open(destination, "rb") as handle:
        written = handle.read()
    expected = (text + "\n").encode("utf-8")
    assert written == expected, "what landed on disk is not the line"
    return len(written)


def main():
    line = check_the_line(BOSS_LINE.strip())
    where = save_entry(line, pick_a_destination())
    confirm_on_disk(line, where)

    print(line)
    print(f"({len(line)} characters, written to {where})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
