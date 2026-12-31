"""Local test handoff for a single Git worktree."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile


def git(*args):
    return subprocess.check_output(["git", *args])


def snapshot():
    files = {}
    paths = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    for raw in paths.split(b"\0"):
        if not raw:
            continue
        path = Path(os.fsdecode(raw))
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(mode):
            raise ValueError("Unsupported link, special file or nested repository")
        with path.open("rb") as stream:
            files[path.as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
    return files


def save_record(record, files, executable):
    data = {
        "version": 1,
        "files": files,
        "command": Path(executable).name,
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    temp = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=record.parent, delete=False
    )
    try:
        with temp:
            json.dump(data, temp)
        os.replace(temp.name, record)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def load_record(record):
    data = json.loads(record.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != {"version", "files", "command", "recorded_at"}:
        raise ValueError("Invalid record format")
    files, command, stamp = data["files"], data["command"], data["recorded_at"]
    if (
        type(data["version"]) is not int or data["version"] != 1
        or not isinstance(files, dict)
        or not isinstance(command, str) or not command or command != Path(command).name
        or not isinstance(stamp, str)
        or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", stamp)
    ):
        raise ValueError("Invalid record metadata")
    datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
    for key, digest in files.items():
        if not key or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("Invalid file fingerprint")
    return data


def report(status, changed, data, as_json):
    if as_json:
        print(json.dumps({
            "status": status,
            "changed": changed,
            "recorded_at": data.get("recorded_at"),
            "command": data.get("command"),
        }))
    elif status == "UNKNOWN":
        print("UNKNOWN: run tests first")
    elif changed:
        print("STALE " + json.dumps(changed))
    else:
        print("MATCH: last successful run")
    return {"MATCH": 0, "STALE": 1, "UNKNOWN": 2}[status]


def acquire_lock(stream):
    """Lock the same inode until close. Never unlink the lock file."""
    if os.name == "nt":
        import msvcrt
        stream.seek(0)
        msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def main(args):
    checking = args in (["check"], ["check", "--json"])
    if not checking and (args[:1] != ["run"] or len(args) < 2):
        raise ValueError("Usage: relaycheck.py run COMMAND [ARGS...] | check [--json]")
    try:
        os.chdir(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\r\n")))
        directory = os.fsdecode(git("rev-parse", "--absolute-git-dir").rstrip(b"\r\n"))
        record = Path(directory) / "relaycheck.json"
        with (Path(directory) / "relaycheck.lock").open("a+b") as lock:
            try:
                acquire_lock(lock)
            except OSError as error:
                print(f"RelayCheck busy or lock unavailable: {error}", file=sys.stderr)
                if checking:
                    return report("UNKNOWN", [], {}, "--json" in args)
                return 2
            if not checking:
                return run_command(record, args)
            data = load_record(record)
            old, new = data["files"], snapshot()
            changed = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
            return report("STALE" if changed else "MATCH", changed, data, "--json" in args)
    except (ValueError, OSError, subprocess.CalledProcessError, RecursionError) as error:
        if not checking:
            raise
        print(f"Cannot verify: {error}", file=sys.stderr)
        return report("UNKNOWN", [], {}, "--json" in args)


def run_command(record, args):
    record.unlink(missing_ok=True)
    before = snapshot()
    status = subprocess.run(args[1:]).returncode
    if status:
        return status
    if snapshot() != before:
        print("Files changed during run. No result saved.")
        return 1
    save_record(record, before, args[1])
    return 0


def cli():
    try:
        return main(sys.argv[1:])
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"Cannot verify: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(cli())
