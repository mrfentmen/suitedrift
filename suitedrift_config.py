"""Read local, declarative rules for full-suite recommendations."""
from pathlib import Path
import tomllib


def read_config() -> list[str]:
    """Return case-sensitive fnmatch patterns for repository-relative paths."""
    for path in (Path("suitedrift.toml"), Path("relaycheck.toml")):
        try:
            if path.is_symlink():
                raise ValueError(f"Unsupported config symlink: {path}")
            raw = path.read_bytes()
            break
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise ValueError(f"Cannot read {path}") from exc
    else:
        return []

    try:
        config = tomllib.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ValueError(f"Invalid TOML in {path}") from exc

    if config.keys() - {"full_suite_on"}:
        raise ValueError(f"Only full_suite_on is supported in {path}")
    patterns = config.get("full_suite_on", [])
    if not isinstance(patterns, list) or any(
        not isinstance(item, str) or not item.strip() or "\x00" in item
        for item in patterns
    ):
        raise ValueError("full_suite_on must be an array of nonempty strings")
    return patterns
