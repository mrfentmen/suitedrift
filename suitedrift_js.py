"""Conservative local JS/TS test suggestions. Never execute the source."""
from collections import defaultdict, deque
from pathlib import Path, PurePosixPath
import posixpath
import re


EXTENSIONS = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts")
TOKEN = re.compile(
    r"""(?P<space>\s+|//[^\n]*|/\*[\s\S]*?\*/)"""
    r"""|(?P<string>"(?:\\[\s\S]|[^"\\\r\n])*"|'(?:\\[\s\S]|[^'\\\r\n])*')"""
    r"""|(?P<template>`(?:\\[\s\S]|[^`\\])*`)"""
    r"""|(?P<word>[\w$]+)|(?P<other>.)"""
)


def _dependencies(source, warnings):
    tokens = []
    for match in TOKEN.finditer(source):
        value = match.group()
        if match.lastgroup == "space":
            continue
        if value in ("'", '"', "`") or source.startswith("/*", match.start()):
            warnings.add("Unterminated literal or comment")
            break
        if match.lastgroup == "template" and "${" in value:
            warnings.add("Unsupported template interpolation")
        tokens.append(value)
    tokens.extend(["", "", "", ""])
    for i, token in enumerate(tokens[:-4]):
        following = tokens[i + 1]
        if token in ("require", "import") and following == "(":
            if token == "import" or tokens[i + 3] != ")":
                warnings.add("Dynamic import")
                continue
            literal = tokens[i + 2]
        elif token == "import" and following.startswith(("'", '"')):
            literal = following
        elif token == "from" and following.startswith(("'", '"')):
            literal = following
        elif token == "require" or token in ("eval", "createRequire"):
            warnings.add("Dynamic module loading")
            continue
        elif token == "import" and following == ".":
            warnings.add("Unsupported import.meta")
            continue
        else:
            continue
        if not literal.startswith(("'", '"')) or "\\" in literal:
            warnings.add("Dynamic or escaped module path")
            continue
        yield literal[1:-1]


def _resolve(path, spec, current):
    if not spec.startswith(("./", "../")):
        if spec.startswith("node:"):
            return set()
        raise ValueError("Unresolved package or alias")
    base = posixpath.normpath(posixpath.join(posixpath.dirname(path), spec))
    if base == ".." or base.startswith("../"):
        raise ValueError("Import outside project")
    candidates = {base}
    if base.endswith(".js"):
        candidates.update(base[:-3] + ext for ext in (".ts", ".tsx", ".jsx"))
    for emitted, original in ((".mjs", ".mts"), (".cjs", ".cts"), (".jsx", ".tsx")):
        if base.endswith(emitted):
            candidates.add(base[:-len(emitted)] + original)
    for ext in EXTENSIONS:
        candidates.update((base + ext, base + "/index" + ext))
    found = {p for p in candidates if p in current and p.endswith(EXTENSIONS)}
    if not found:
        raise ValueError("Unresolved relative import")
    return found


def recommend(files, changed):
    """Trace imports from changed files back to tests, retaining shortest paths."""
    root = Path.cwd().resolve()
    current, targets = set(files), set(changed)
    reasons, tests = set(), set()
    reverse = defaultdict(set)
    for path in sorted(current):
        if not path.endswith(EXTENSIONS):
            continue
        p = PurePosixPath(path)
        if p.stem.endswith((".test", ".spec")) or "__tests__" in p.parts:
            tests.add(path)
        try:
            source = Path(path)
            if (source.is_absolute() or source.drive or ".." in source.parts
                    or not source.resolve().is_relative_to(root) or source.is_symlink()):
                raise ValueError("Unsupported path")
            warnings = set()
            for spec in _dependencies(source.read_text(encoding="utf-8-sig"), warnings):
                try:
                    for dep in _resolve(path, spec, current):
                        reverse[dep].add(path)
                except ValueError as error:
                    reasons.add(f"{error}: {path}")
            reasons.update(f"{warning}: {path}" for warning in warnings)
        except (OSError, ValueError) as error:
            reasons.add(f"{error}: {path}")

    selected = {}
    for target in sorted(targets):
        if target not in current:
            reasons.add(f"Deleted file: {target}")
            continue
        if not target.endswith(EXTENSIONS):
            reasons.add(f"Unsupported change: {target}")
            continue
        queue = deque([target])
        successor = {target: None}
        matched = False
        while queue:
            node = queue.popleft()
            if node in tests:
                matched = True
                chain = []
                cursor = node
                while cursor is not None:
                    chain.append(cursor)
                    cursor = successor[cursor]
                if node not in selected or len(chain) < len(selected[node]):
                    selected[node] = chain
            for importer in sorted(reverse[node]):
                if importer not in successor:
                    successor[importer] = node
                    queue.append(importer)
        if not matched:
            reasons.add(f"No matching test: {target}")
    return {"tests": dict(sorted(selected.items())), "full_suite": bool(reasons),
            "reasons": sorted(reasons)}
