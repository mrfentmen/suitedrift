#!/usr/bin/env python3
"""Produce advisory GitHub Actions outputs without running checkout scripts."""
import os
from pathlib import Path
import re
import subprocess
import sys

# The action directory is trusted. The working directory contains untrusted files.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import suitedrift


def git_paths(*args):
    raw = subprocess.check_output(
        ["git", *args], stderr=subprocess.DEVNULL, timeout=60
    )
    return [os.fsdecode(path) for path in raw.split(b"\0") if path]


def safe_file(name):
    path = Path(name)
    if path.is_absolute() or path.drive or ".." in path.parts:
        return False
    return (not path.is_symlink() and not any(p.is_symlink() for p in path.parents)
            and path.is_file() and path.resolve().is_relative_to(Path.cwd().resolve()))


def inline(value):
    # Render controls and non-ASCII direction overrides visibly. Escape code
    # delimiters and raw HTML so a filename cannot close its own inline span.
    text = str(value)[:200].encode("unicode_escape").decode("ascii")
    for char in (chr(96), "<", ">", "&", "|"):
        text = text.replace(char, f"\\x{ord(char):02x}")
    return chr(96) + " " + text[:240] + " " + chr(96)


def summarize(changed, result):
    tests = result["tests"]
    decision = "Run the full suite" if result["full_suite"] else "Review suggested tests"
    lines = ["## SuiteDrift", "", f"**{decision}**", "",
             f"Changed files: {len(changed)}  |  Suggested tests: {len(tests)}"]
    for title, items in (("Reasons", result["reasons"]), ("Suggested tests", sorted(tests)),
                         ("Changed files", changed)):
        if items:
            lines.extend(["", f"### {title}", ""])
            lines.extend("- " + inline(item) for item in items[:20])
            if len(items) > 20:
                lines.append(f"- {len(items) - 20} more")
    return "\n".join(lines) + "\n"


def main():
    base = os.getenv("SUITEDRIFT_BASE", "")
    changed = []
    result = {"full_suite": True, "tests": {}, "reasons": ["Missing or invalid base SHA."]}
    if re.fullmatch("[0-9a-fA-F]{40}", base):
        try:
            changed = git_paths("diff", "--no-renames", "--no-ext-diff", "--no-textconv",
                                "-z", "--name-only", base, "HEAD", "--")
            files = git_paths("ls-files", "-z")
            configs = (Path("suitedrift.toml"), Path("relaycheck.toml"))
            if (any(not safe_file(path) for path in files)
                    or any(p.is_symlink() or (p.exists() and not p.is_file()) for p in configs)):
                result["reasons"] = ["Symlink or unsupported file in checkout."]
            else:
                result = suitedrift.recommend(files, changed)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            result["reasons"] = ["Base unavailable or analysis incomplete."]
    output = (f"full_suite={str(result['full_suite']).lower()}\n"
              f"changed_count={len(changed)}\ntest_count={len(result['tests'])}\n")
    summary = summarize(changed, result)
    for name, content in (("GITHUB_OUTPUT", output), ("GITHUB_STEP_SUMMARY", summary)):
        if os.getenv(name):
            with open(os.environ[name], "a", encoding="utf-8") as stream:
                stream.write(content)
        else:
            print(content, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
