"""Check that every file in results is complete. Run it before you add new measurements."""

from __future__ import annotations

import hashlib
import math
from pathlib import Path
import sys


RESULTS = Path(__file__).resolve().parents[1] / "results"
HEADER = "# Hz S RI R 50.0"
START_HZ, STOP_HZ = 10_000_000, 2_000_000_000


def measurement_problems(path: Path) -> list[str]:
    """Return what is wrong with one .s1p file."""
    header, rows = "", []
    for line in path.read_text(encoding="ascii", errors="replace").splitlines():
        text = line.split("!")[0].split()
        if text and text[0].startswith("#"):
            header = " ".join(text)
        elif text:
            rows.append(text)
    try:
        table = [[float(value) for value in row] for row in rows]
    except ValueError:
        return ["a row has something that is not a number"]
    if not table:
        return ["there are no measured points"]

    problems = []
    if header != HEADER:
        problems.append(f"the line above the numbers is {header!r}, not {HEADER!r}")
    if any(len(row) != 3 or not all(map(math.isfinite, row)) for row in table):
        problems.append("every row needs three numbers: frequency, real part, imaginary part")
    frequencies = [row[0] for row in table]
    if any(later <= earlier for earlier, later in zip(frequencies, frequencies[1:])):
        problems.append("the frequencies do not increase from row to row")
    if round(frequencies[0]) != START_HZ or round(frequencies[-1]) != STOP_HZ:
        problems.append("it does not cover 10 MHz to 2 GHz")
    return problems


def plot_problems(path: Path) -> list[str]:
    """Return what is wrong with one picture."""
    data = path.read_bytes()
    png = data.startswith(b"\x89PNG\r\n\x1a\n") and data[-8:-4] == b"IEND"
    jpeg = data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9")
    good = png if path.suffix == ".png" else jpeg
    return [] if good else ["the picture is damaged or not complete"]


def main() -> int:
    """Check all files and print the problems."""
    checks = {
        "touchstone-files": (".s1p", measurement_problems),
        "s11-plots": (".png", plot_problems),
        "smith-charts": (".jpg", plot_problems),
    }
    problems, seen, counts = [], {}, dict.fromkeys(checks, 0)
    for path in sorted(p for p in RESULTS.rglob("*") if p.is_file()):
        name = path.relative_to(RESULTS)
        suffix, check = checks.get(name.parent.as_posix(), ("", None))
        if check is None or path.suffix != suffix:
            problems.append(f"{name}: this file does not belong in this folder")
            continue
        counts[name.parent.as_posix()] += 1
        problems += [f"{name}: {problem}" for problem in check(path)]
        same = seen.setdefault(hashlib.sha256(path.read_bytes()).hexdigest(), name)
        if same != name:
            problems.append(f"{name}: this is the same file as {same}")

    print("\n".join(problems) or "Everything in results is complete:")
    if not problems:
        print(", ".join(f"{count} files in {folder}" for folder, count in counts.items()))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
