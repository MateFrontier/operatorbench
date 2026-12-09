#!/usr/bin/env python3
"""Check a SellerBench release: checksums, the generator's rebuild of the synthetic stores, and solution notes.

    python scripts/release_checks.py checksums            # every file matches SHA256SUMS, and every file is listed
    python scripts/release_checks.py regenerate           # rebuild the smallest dev store with generator/ and compare
    python scripts/release_checks.py regenerate --worlds 1019 1040
    python scripts/release_checks.py regenerate --all
    python scripts/release_checks.py notes                # every dev key matches its task's solution note

Each command lists every mismatch and exits with 1 if there is one. Maintainers rewrite SHA256SUMS with
`checksums --write` when they cut a release.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMS = "SHA256SUMS"
UNRELEASED_DIRS = {".git", "__pycache__", ".pytest_cache", "runs", ".venv", "venv", "regenerated", "dist",
                   ".mypy_cache", ".ruff_cache"}
UNRELEASED_FILES = {SUMS, ".DS_Store"}
KIT_TASK_FILES = {"task.json", "prompt_for_chat_apps.md"}  # written by the release build, not by the generator
# A store's packs as the generator writes them (_worlds/<store>/<pack>/), and each pack's zip in a release:
# "pack" (the order records) is dev/stores/<store>.zip; "pack_payments" (the same records plus the card processor's
# payouts, balance transactions and disputes) is dev/stores/<store>_payments.zip.
PACK_ZIP_SUFFIX = {"pack": "", "pack_payments": "_payments"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


# ---------------------------------------------------------------- checksums


def released_files(root: Path = ROOT) -> list:
    """Every file a release carries, as sorted POSIX paths: all files except SHA256SUMS, caches and local runs."""
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in UNRELEASED_DIRS)
        for name in filenames:
            if name in UNRELEASED_FILES or name.endswith(".pyc"):
                continue
            path = Path(dirpath) / name
            if path.is_symlink():
                raise ValueError(f"a release holds no symlinks: {path.relative_to(root)}")
            out.append(path.relative_to(root).as_posix())
    return sorted(out)


def write_sums(root: Path = ROOT) -> Path:
    path = root / SUMS
    path.write_text("".join(f"{sha256_file(root / rel)}  {rel}\n" for rel in released_files(root)))
    return path


def read_sums(root: Path = ROOT) -> dict:
    listed = {}
    for line in (root / SUMS).read_text().splitlines():
        match = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
        if not match:
            raise ValueError(f"{SUMS}: cannot read line {line[:80]!r}")
        listed[match.group(2)] = match.group(1)
    return listed


def check_sums(root: Path = ROOT) -> list:
    if not (root / SUMS).exists():
        return [f"{SUMS} is missing"]
    listed, problems = read_sums(root), []
    for rel, digest in sorted(listed.items()):
        path = root / rel
        if not path.is_file():
            problems.append(f"missing: {rel}")
        elif sha256_file(path) != digest:
            problems.append(f"changed: {rel}")
    problems += [f"not in {SUMS}: {rel}" for rel in released_files(root) if rel not in listed]
    return problems


# ---------------------------------------------------------------- regeneration


def load_tasks(root: Path = ROOT) -> list:
    path = root / "tasks.json"
    return json.loads(path.read_text()) if path.exists() else []


def load_preview_tasks(root: Path = ROOT) -> list:
    path = root / "preview" / "tasks.json"
    return json.loads(path.read_text()) if path.exists() else []


def dev_worlds(root: Path = ROOT) -> dict:
    """{seed: {store, store_zips, orders, tasks}} for the dev split in tasks.json."""
    worlds = {}
    for task in load_tasks(root):
        if task.get("split") == "dev" and task.get("world") is not None:
            world = worlds.setdefault(int(task["world"]), {"store": task["store"], "store_zips": [],
                                                           "orders": task.get("store_orders") or 0, "tasks": []})
            world["tasks"].append(task["id"])
            if task["store_zip"] not in world["store_zips"]:
                world["store_zips"].append(task["store_zip"])
    return worlds


def smallest_dev_world(root: Path = ROOT):
    worlds = dev_worlds(root)
    return min(worlds, key=lambda seed: (worlds[seed]["orders"], seed)) if worlds else None


def generate(worlds, out: Path, root: Path = ROOT, hashseed: str = "0", python: str = sys.executable) -> None:
    """Run the released generator for some dev seeds, as a fresh process with a fixed hash seed."""
    command = [python, "-B", str(root / "generator" / "build21.py"), "--split", "dev",
               "--worlds", ",".join(str(w) for w in worlds), "--out", str(out)]
    env = dict(os.environ, PYTHONHASHSEED=str(hashseed), PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run(command, capture_output=True, text=True, env=env)
    if done.returncode:
        raise RuntimeError(f"the generator failed:\n{done.stderr[-3000:]}")


def generated_digests(out: Path) -> dict:
    """The generator's output, keyed by where each file sits in a release.

    _worlds/<store>/pack/<file> is member <file> of dev/stores/<store>.zip, _worlds/<store>/pack_payments/<file> is
    member <file> of dev/stores/<store>_payments.zip, and <task>/<file> is dev/tasks/<task>/<file>.
    """
    digests = {}
    for dirpath, dirnames, filenames in os.walk(out):
        for name in filenames:
            path = Path(dirpath) / name
            if path.is_symlink():
                continue
            parts = path.relative_to(out).parts
            if parts[0] == "_worlds" and len(parts) >= 4 and parts[2] in PACK_ZIP_SUFFIX:
                key = f"dev/stores/{parts[1]}{PACK_ZIP_SUFFIX[parts[2]]}.zip:{'/'.join(parts[3:])}"
            else:
                key = "dev/tasks/" + "/".join(parts)
            digests[key] = sha256_file(path)
    return digests


def released_digests(root: Path, worlds) -> dict:
    """The release's files for some dev seeds, keyed like generated_digests."""
    known, digests = dev_worlds(root), {}
    for seed in worlds:
        world = known[seed]
        for store_zip in world["store_zips"]:
            with zipfile.ZipFile(root / store_zip) as archive:
                for member in archive.namelist():
                    if not member.endswith("/"):
                        digests[f"{store_zip}:{member}"] = sha256_bytes(archive.read(member))
        for task in world["tasks"]:
            folder = root / "dev" / "tasks" / task
            for dirpath, dirnames, filenames in os.walk(folder):
                for name in filenames:
                    rel = (Path(dirpath) / name).relative_to(folder).as_posix()
                    if rel not in KIT_TASK_FILES:
                        digests[f"dev/tasks/{task}/{rel}"] = sha256_file(Path(dirpath) / name)
    return digests


def compare_worlds(worlds, root: Path = ROOT) -> tuple:
    """Rebuild some dev seeds with the released generator.

    Returns (mismatches, what the release leaves out: tasks the generator makes that the release does not carry, and
    store packs that no released task uses).
    """
    with tempfile.TemporaryDirectory(prefix="operatorbench-regen-") as tmp:
        generate(worlds, Path(tmp), root)
        made = generated_digests(Path(tmp))
    released = released_digests(root, worlds)
    released_tasks = {key.split("/")[2] for key in released if key.startswith("dev/tasks/")}
    released_zips = {key.split(":", 1)[0] for key in released if key.startswith("dev/stores/")}
    problems, omitted = [], set()
    for key in sorted(set(made) | set(released)):
        if key not in released:
            task = key.split("/")[2] if key.startswith("dev/tasks/") else None
            store_zip = key.split(":", 1)[0] if key.startswith("dev/stores/") else None
            if task and task not in released_tasks:
                omitted.add(task)  # a task the generator makes and the release leaves out
            elif store_zip and store_zip not in released_zips:
                omitted.add(store_zip)  # a pack no released task uses
            else:
                problems.append(f"not in the release: {key}")
        elif key not in made:
            problems.append(f"not rebuilt by the generator: {key}")
        elif made[key] != released[key]:
            problems.append(f"differs: {key}")
    return problems, sorted(omitted)


# ---------------------------------------------------------------- solution notes

ANSWER_LINE = re.compile(r"^- `(?P<name>[^`]+)`: (?P<value>.*?)(?: \(also accepted: (?P<also>.*)\))?$")
READING_LINE = re.compile(r"^Also accepted, as a whole \(second defensible reading '(?P<name>[^']*)'\): (?P<pairs>.*)$")
READING_PAIR = re.compile(r"`(?P<name>[^`]+)` = (?P<value>.*?)(?=, `[^`]+` = |$)")


def note_answers(note: str) -> dict:
    """{field: (value text, also-accepted text or None)} from a SOLUTION.md's "## Answer" section."""
    answers, inside = {}, False
    for line in note.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Answer"
            continue
        match = ANSWER_LINE.match(line) if inside else None
        if match:
            if match["name"] in answers:
                raise ValueError(f"{match['name']} is listed twice in the note")
            answers[match["name"]] = (match["value"], match["also"])
    return answers


def note_readings(note: str) -> dict:
    """{reading name: {field: value text}} from a SOLUTION.md's "Also accepted, as a whole" lines (joint readings)."""
    readings, inside = {}, False
    for line in note.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Answer"
            continue
        match = READING_LINE.match(line) if inside else None
        if match:
            if match["name"] in readings:
                raise ValueError(f"reading {match['name']!r} is listed twice in the note")
            readings[match["name"]] = {m["name"]: m["value"] for m in READING_PAIR.finditer(match["pairs"])}
    return readings


def literal(text: str):
    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        return text


def same(text: str, value) -> bool:
    """The note writes values with str(); read them back either way."""
    return text == str(value) or literal(text) == value


def grader(root: Path = ROOT):
    spec = importlib.util.spec_from_file_location("operatorbench_grade", root / "harness" / "grade.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.grade


def check_note(key: dict, note: str, root: Path = ROOT) -> list:
    """Mismatches between a task's answer key and its solution note. The note's answer must also pass the grader."""
    try:
        answers = note_answers(note)
    except ValueError as error:
        return [str(error)]
    if not answers:
        return ["the note has no answer section"]
    problems, names = [], [field["name"] for field in key["fields"]]
    for field in key["fields"]:
        name = field["name"]
        if name not in answers:
            problems.append(f"{name}: in the key, not in the note")
            continue
        value, also = answers[name]
        if not same(value, field["truth"]):
            problems.append(f"{name}: the key says {field['truth']!r}, the note says {value}")
        key_also = field.get("also_accept") or []
        if (also is None and key_also) or (also is not None and not same(also, key_also)):
            problems.append(f"{name}: the key also accepts {key_also!r}, the note {also or 'nothing'}")
    problems += [f"{name}: in the note, not in the key" for name in answers if name not in names]
    try:
        noted = note_readings(note)
    except ValueError as error:
        return problems + [str(error)]
    listed = {r.get("name"): r.get("fields", {}) for r in key.get("readings") or []}
    for name in sorted(set(listed) | set(noted), key=str):
        if name not in noted:
            problems.append(f"reading {name!r}: in the key, not in the note")
        elif name not in listed:
            problems.append(f"reading {name!r}: in the note, not in the key")
        elif set(noted[name]) != set(listed[name]) or not all(same(noted[name][f], v) for f, v in listed[name].items()):
            problems.append(f"reading {name!r}: the key moves {listed[name]!r}, the note {noted[name]!r}")
    if not problems:
        grade = grader(root)
        answer = {name: literal(value) for name, (value, _) in answers.items()}
        graded = grade(key, answer)
        if not graded["passed"] or graded.get("reading"):
            problems.append(f"the note's answer fails the grader ({graded['right']}/{graded['of']} fields)")
        for name, moved in noted.items():
            graded = grade(key, {**answer, **{f: literal(v) for f, v in moved.items()}})
            if graded.get("reading") != name:
                problems.append(f"reading {name!r}: the note's reading does not pass as that reading")
    return problems


def check_notes(root: Path = ROOT) -> list:
    problems = []
    for task in load_tasks(root):
        if task.get("split") != "dev":
            continue
        folder = root / "dev" / "tasks" / task["id"]
        key, note = folder / "key" / "answer_key.json", folder / "SOLUTION.md"
        if not key.is_file() or not note.is_file():
            problems.append(f"{task['id']}: no {'key' if not key.is_file() else 'SOLUTION.md'}")
            continue
        problems += [f"{task['id']}: {p}" for p in check_note(json.loads(key.read_text()), note.read_text(), root)]
    return problems


# ---------------------------------------------------------------- command line


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=ROOT, help="the release folder (default: this repository)")
    commands = parser.add_subparsers(dest="command", required=True)
    sums = commands.add_parser("checksums", help="check SHA256SUMS")
    sums.add_argument("--write", action="store_true", help="rewrite SHA256SUMS (maintainers only)")
    regen = commands.add_parser("regenerate", help="rebuild dev stores with the generator and compare")
    which = regen.add_mutually_exclusive_group()
    which.add_argument("--worlds", type=int, nargs="+", help="dev seeds to rebuild (default: the smallest store)")
    which.add_argument("--all", action="store_true", help="rebuild every dev store")
    commands.add_parser("notes", help="check every dev key against its solution note")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.command == "checksums":
        if args.write:
            print(f"wrote {write_sums(root)}")
            return 0
        problems = check_sums(root)
        done = f"{len(read_sums(root)):,} files match {SUMS}" if not problems else ""
    elif args.command == "regenerate":
        worlds = sorted(dev_worlds(root)) if args.all else args.worlds or [smallest_dev_world(root)]
        if worlds == [None]:
            print("no dev split in this folder", file=sys.stderr)
            return 1
        problems, omitted = compare_worlds(worlds, root)
        if omitted:
            print(f"the generator also makes {len(omitted)} tasks or packs this release leaves out: {', '.join(omitted)}")
        done = f"dev seeds {', '.join(map(str, worlds))}: every released file rebuilt byte for byte" if not problems else ""
    else:
        problems = check_notes(root)
        done = f"{sum(t.get('split') == 'dev' for t in load_tasks(root)):,} dev keys match their solution notes" if not problems else ""
    for problem in problems:
        print(problem)
    print(done or f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
