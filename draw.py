#!/usr/bin/env python3
"""Draw text on the GitHub contribution graph for a past year using backdated commits.

Usage:
  python3 draw.py            # print preview only
  python3 draw.py --commit   # create the backdated commits in this repo
"""
import datetime as dt
import os
import subprocess
import sys

TEXT = "PRADIP DHAKAL"
YEAR = 1998
TOP_ROW = 1          # 0=Sun, 1=Mon ... letters use rows Mon..Fri
COMMITS_PER_PIXEL = 1

FONT = {  # 3x5
    "P": ["###", "#.#", "###", "#..", "#.."],
    "R": ["###", "#.#", "##.", "#.#", "#.#"],
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "K": ["#.#", "##.", "#..", "##.", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    " ": [".", ".", ".", ".", "."],  # 1 col + 2 letter gaps = 3-wide word gap
}


def render(text):
    rows = [""] * 5
    for i, ch in enumerate(text):
        glyph = FONT[ch]
        for r in range(5):
            rows[r] += ("." if i else "") + glyph[r]
    return rows


def main():
    jan1 = dt.date(YEAR, 1, 1)
    start = jan1 - dt.timedelta(days=(jan1.weekday() + 1) % 7)  # Sunday on/before Jan 1
    dec31 = dt.date(YEAR, 12, 31)
    ncols = (dec31 - start).days // 7 + 1

    def date_at(col, row):
        return start + dt.timedelta(days=col * 7 + row)

    # columns where every text row falls inside YEAR
    usable = [c for c in range(ncols)
              if all(date_at(c, r).year == YEAR for r in range(TOP_ROW, TOP_ROW + 5))]
    bitmap = render(TEXT)
    width = len(bitmap[0])
    if width > len(usable):
        sys.exit(f"Text is {width} cols wide, only {len(usable)} usable")
    left = usable[0] + (len(usable) - width) // 2

    pixels = []
    for r, line in enumerate(bitmap):
        for c, ch in enumerate(line):
            if ch == "#":
                pixels.append(date_at(left + c, TOP_ROW + r))
    pixels.sort()

    # preview, GitHub layout (Sun top row)
    print(f"{YEAR}: {ncols} week columns, text {width} cols at col {left}, {len(pixels)} pixels\n")
    pset = set(pixels)
    for row in range(7):
        line = ""
        for col in range(ncols):
            d = date_at(col, row)
            line += " " if d.year != YEAR else ("█" if d in pset else "·")
        print("SMTWTFS"[row], line)

    if "--commit" not in sys.argv:
        return
    env = dict(os.environ)
    for d in pixels:
        for n in range(COMMITS_PER_PIXEL):
            stamp = f"{d.isoformat()}T12:00:00+0000"
            with open("pixels.txt", "a") as f:
                f.write(f"{stamp} {n}\n")
            env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = stamp
            subprocess.run(["git", "add", "pixels.txt"], check=True)
            subprocess.run(["git", "commit", "-q", "-m", f"pixel {d}"], check=True, env=env)
    print(f"\nCreated {len(pixels) * COMMITS_PER_PIXEL} commits")


if __name__ == "__main__":
    main()
