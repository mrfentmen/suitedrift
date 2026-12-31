"""Suggest Python tests by tracing static imports without importing project code."""
import ast
from collections import defaultdict, deque
from pathlib import Path
import tokenize


def _imports(tree, package):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name
        elif isinstance(node, ast.ImportFrom):
            parts = package.split(".") if package else []
            if node.level:
                if node.level > len(parts):
                    raise ValueError("unresolved relative import")
                base = parts[:len(parts) + 1 - node.level]
            else:
                base = []
            if node.module:
                base.append(node.module)
            for alias in node.names:
                yield ".".join(base + ([] if alias.name == "*" else [alias.name]))


def _dynamic(tree):
    names = {"__import__", "import_module", "exec", "eval", "run_module", "run_path"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            names.update(a.asname for a in node.names if a.name in names and a.asname)
    return any(
        isinstance(node, ast.Call)
        and getattr(node.func, "id", getattr(node.func, "attr", None)) in names
        for node in ast.walk(tree)
    )


def recommend(files, changed):
    """Return shortest static import paths and conservative fallback reasons."""
    current = set(files)
    targets = set(changed)
    reasons = set()
    modules = defaultdict(set)
    packages = {}
    tests = set()
    graph = defaultdict(set)
    # Infer import roots from common project layouts without running project setup.
    roots = {()}
    for path in current:
        if not path.endswith(".py"):
            continue
        dirs = path.split("/")[:-1]
        for i, part in enumerate(dirs):
            if part in {"backend", "src"}:
                roots.add(tuple(dirs[:i + 1]))
            if part in {"test", "tests"}:
                roots.add(tuple(dirs[:i]))
    for path in sorted(current):
        if not path.endswith(".py"):
            continue
        parts = path[:-3].split("/")
        name = parts[-1]
        if name.startswith("test_") or name.endswith("_test"):
            tests.add(path)
        if name == "__init__":
            parts.pop()
        # Keep fully qualified names as well as aliases from each package root.
        for i in range(len(parts)):
            if tuple(parts[:i]) in roots:
                modules[".".join(parts[i:])].add(path)
        packages[path] = ".".join(parts if name == "__init__" else parts[:-1])

    for path, package in packages.items():
        source = Path(path)
        if source.is_absolute() or source.drive or ".." in source.parts or source.is_symlink():
            reasons.add(f"Unsupported path: {path}")
            continue
        try:
            with tokenize.open(path) as stream:
                tree = ast.parse(stream.read(), filename=path)
            if _dynamic(tree):
                reasons.add(f"Dynamic import or execution: {path}")
            for module in _imports(tree, package):
                parts = module.split(".")
                for i in range(1, len(parts) + 1):
                    prefix = ".".join(parts[:i])
                    candidates = modules.get(prefix, ())
                    if len(candidates) > 1:
                        reasons.add(f"Ambiguous Python import: {prefix} in {path}")
                    graph[path].update(candidates)
        except (SyntaxError, ValueError, OSError, RecursionError, LookupError):
            reasons.add(f"Cannot analyze Python source: {path}")

    for path in targets:
        if path not in current:
            reasons.add(f"Deleted file: {path}")
        elif not path.endswith(".py"):
            reasons.add(f"Non-Python change: {path}")
        elif Path(path).name == "conftest.py":
            reasons.add(f"Shared pytest configuration: {path}")

    selected = {}
    matched = set()
    for test in sorted(tests):
        queue = deque([test])
        parent = {test: None}
        while queue:
            node = queue.popleft()
            if node in targets:
                matched.add(node)
                if test not in selected:
                    chain = []
                    cursor = node
                    while cursor is not None:
                        chain.append(cursor)
                        cursor = parent[cursor]
                    selected[test] = chain[::-1]
            for dependency in sorted(graph[node]):
                if dependency not in parent:
                    parent[dependency] = node
                    queue.append(dependency)
    for path in (targets & current) - matched:
        if path.endswith(".py"):
            reasons.add(f"No matching test: {path}")
    return {"tests": selected, "full_suite": bool(reasons), "reasons": sorted(reasons)}
