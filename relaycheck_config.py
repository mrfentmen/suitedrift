"""Read local, declarative rules for full-suite recommendations."""
from pathlib import Path
import tomllib


def read_config() -> list[str]:
    """Return case-sensitive fnmatch patterns for repository-relative paths."""
    path = Path("relaycheck.toml")
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return []
    except OSError as exc:
        raise ValueError("Cannot read relaycheck.toml") from exc

    try:
        config = tomllib.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ValueError("Invalid TOML in relaycheck.toml") from exc

    if config.keys() - {"full_suite_on"}:
        raise ValueError("Only full_suite_on is supported in relaycheck.toml")
    patterns = config.get("full_suite_on", [])
    if not isinstance(patterns, list) or any(
        not isinstance(item, str) or not item.strip() or "\x00" in item
        for item in patterns
    ):
        raise ValueError("full_suite_on must be an array of nonempty strings")
    return patterns
