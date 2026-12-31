"""Local test handoff for a single Git worktree."""
import argparse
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


def write_json(record, data):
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


def parse_args(args):
    parser = argparse.ArgumentParser(prog="relaycheck", allow_abbrev=False)
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("run", "check", "history"):
        sub = actions.add_parser(name, allow_abbrev=False)
        sub.add_argument("--suite", default="default")
        if name == "run":
            sub.add_argument("command", nargs=argparse.REMAINDER)
        else:
            sub.add_argument("--json", action="store_true")
    options = parser.parse_args(args)
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", options.suite):
        parser.error("Invalid suite name. Use 1-48 ASCII letters, digits, _ or -.")
    if options.action == "run":
        if options.command[:1] == ["--"]:
            options.command.pop(0)
        if not options.command:
            parser.error("run requires a command")
    return options


def read_history(path):
    try:
        entries = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    if not isinstance(entries, list):
        raise ValueError("Invalid history")
    for entry in entries[:20]:
        if (
            not isinstance(entry, dict)
            or set(entry) != {"status", "command", "recorded_at", "exit_code"}
            or entry["status"] not in ("PASS", "FAIL", "CHANGED")
            or type(entry["exit_code"]) is not int
            or not isinstance(entry["command"], str)
            or Path(entry["command"]).name != entry["command"]
            or not isinstance(entry["recorded_at"], str)
        ):
            raise ValueError("Invalid history entry")
        datetime.strptime(entry["recorded_at"], "%Y-%m-%dT%H:%M:%SZ")
    return entries[:20]


def show_history(path, options):
    entries = read_history(path)
    if options.json:
        print(json.dumps({"suite": options.suite, "history": entries}))
    else:
        print(f"Suite {options.suite}: {len(entries)} recent runs")
        for item in entries:
            print("{recorded_at}  {status:7}  {exit_code}  {command!a}".format(**item))
    return 0


def main(args):
    options = parse_args(args)
    checking = options.action == "check"
    try:
        os.chdir(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\r\n")))
        directory = os.fsdecode(git("rev-parse", "--absolute-git-dir").rstrip(b"\r\n"))
        suffix = "" if options.suite == "default" else "-" + options.suite.encode("ascii").hex()
        record = Path(directory) / f"relaycheck{suffix}.json"
        history = record.with_suffix(".history.json")
        with (Path(directory) / "relaycheck.lock").open("a+b") as lock:
            try:
                acquire_lock(lock)
            except OSError as error:
                print(f"RelayCheck busy or lock unavailable: {error}", file=sys.stderr)
                if checking:
                    return report("UNKNOWN", [], {}, options.json)
                return 2
            if options.action == "history":
                return show_history(history, options)
            if options.action == "run":
                return run_command(record, history, options.command)
            data = load_record(record)
            old, new = data["files"], snapshot()
            changed = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
            return report("STALE" if changed else "MATCH", changed, data, options.json)
    except (ValueError, OSError, subprocess.CalledProcessError, RecursionError) as error:
        if not checking:
            raise
        print(f"Cannot verify: {error}", file=sys.stderr)
        return report("UNKNOWN", [], {}, options.json)


def run_command(record, history, command):
    record.unlink(missing_ok=True)
    before = snapshot()
    code = subprocess.run(command).returncode
    outcome = "FAIL" if code else "PASS"
    if not code and snapshot() != before:
        print("Files changed during run. No result saved.")
        outcome, code = "CHANGED", 1
    metadata = {
        "command": Path(command[0]).name,
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    entry = dict(metadata, status=outcome, exit_code=code)
    try:
        write_json(history, [entry, *read_history(history)[:19]])
    except (ValueError, OSError, RecursionError) as error:
        print(f"Could not update history: {error}", file=sys.stderr)
    if outcome == "PASS":
        write_json(record, dict(metadata, version=1, files=before))
    return code


def cli():
    try:
        return main(sys.argv[1:])
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"Cannot verify: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(cli())
