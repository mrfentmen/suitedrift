"""Summarize one private RESULT line per participant from stdin."""
import json
from statistics import median
import sys


def summarize(lines):
    rows = []
    for index, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            if not line.startswith("RESULT "):
                raise ValueError
            row = json.loads(line[7:])
            if (not isinstance(row, dict) or set(row) != {"seconds", "commands", "correct", "reuse"}
                    or any(type(row[k]) is not int or not 0 <= row[k] <= 1000000 for k in ("seconds", "commands"))
                    or any(type(row[k]) is not bool for k in ("correct", "reuse"))):
                raise ValueError
        except (ValueError, RecursionError):
            raise ValueError(f"Invalid RESULT on line {index}") from None
        rows.append(row)
    solved = [row for row in rows if row["correct"]]
    return dict(completed=len(rows), correct=len(solved), would_reuse=sum(r["reuse"] for r in rows),
                median_seconds_correct=median(r["seconds"] for r in solved) if solved else None,
                median_commands=median(r["commands"] for r in rows) if rows else None)


if __name__ == "__main__":
    try:
        print(json.dumps(summarize(sys.stdin), indent=2))
    except ValueError as error:
        sys.exit(str(error))
