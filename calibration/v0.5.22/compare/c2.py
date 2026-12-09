"""C2: the re-run, counting regenerated files only (lock-spec, section 4).

The trusted host deletes every path of the inventory E from the author's scratch before the
command that writes it, runs each command in its own network-less container and records the
exit codes in ``commands.json``. Here a path counts as regenerated only if it exists after
its command; it is then compared with the published file of the reference tree.

The evidence holds locations (row, column and token indexes) and counts, never a value of a
data file.
"""

from __future__ import annotations

import csv
from pathlib import Path

from common import SPLIT_RE, InputError, read_csv_rows, read_json, read_text, scalar_equal

MAX_REPORTED = 20


def load_inventory(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_volatile(path: Path) -> dict[str, str]:
    with open(path, encoding="utf-8", newline="") as f:
        return {r["path"]: r["rule"] for r in csv.DictReader(f)}


class Tally:
    def __init__(self):
        self.compared = 0
        self.outside = 0
        self.first: list[list[int]] = []

    def add(self, equal: bool, location: list[int]):
        self.compared += 1
        if not equal:
            self.outside += 1
            if len(self.first) < MAX_REPORTED:
                self.first.append(location)


def compare_text(new: str, ref: str, t: Tally):
    a, b = new.splitlines(), ref.splitlines()
    if len(a) != len(b):
        t.add(False, [-1, len(a), len(b)])
    for i, (la, lb) in enumerate(zip(a, b, strict=False)):
        pa, pb = SPLIT_RE.split(la), SPLIT_RE.split(lb)
        if len(pa) != len(pb):
            t.add(False, [i, -1, 0])
            continue
        for j, (x, y) in enumerate(zip(pa, pb, strict=False)):
            t.add(scalar_equal(x, y) if j % 2 else x == y, [i, j, 0])


def compare_csv(new: list[list[str]], ref: list[list[str]], t: Tally):
    if len(new) != len(ref):
        t.add(False, [-1, len(new), len(ref)])
    if new[:1] != ref[:1]:
        t.add(False, [0, -1, 0])
    for i, (ra, rb) in enumerate(zip(new[1:], ref[1:], strict=False), start=1):
        if len(ra) != len(rb):
            t.add(False, [i, -1, 0])
            continue
        for j, (x, y) in enumerate(zip(ra, rb, strict=False)):
            t.add(scalar_equal(x, y), [i, j, 0])


def compare_json(new, ref, t: Tally, where: list[int]):
    if isinstance(ref, dict):
        if not isinstance(new, dict) or set(new) != set(ref):
            t.add(False, where + [-1])
            if not isinstance(new, dict):
                return
        for k, key in enumerate(sorted(ref)):
            if key in new:
                compare_json(new[key], ref[key], t, where + [k])
    elif isinstance(ref, list):
        if not isinstance(new, list) or len(new) != len(ref):
            t.add(False, where + [-1])
            if not isinstance(new, list):
                return
        for k, (x, y) in enumerate(zip(new, ref, strict=False)):
            compare_json(x, y, t, where + [k])
    elif isinstance(ref, bool) or ref is None or isinstance(ref, str):
        t.add(type(new) is type(ref) and new == ref, where)
    elif isinstance(ref, int) and isinstance(new, int) and not isinstance(new, bool):
        t.add(new == ref, where)
    elif (
        isinstance(ref, (int, float))
        and isinstance(new, (int, float))
        and not isinstance(new, bool)
    ):
        t.add(scalar_equal(repr(float(new)), repr(float(ref))), where)
    else:
        t.add(False, where)


def compare_file(path: str, parser: str, scratch: Path, reference: Path, t: Tally):
    new, ref = scratch / path, reference / path
    if parser == "csv":
        compare_csv(read_csv_rows(new), read_csv_rows(ref), t)
    elif parser == "json":
        compare_json(read_json(new), read_json(ref), t, [])
    elif parser == "text":
        compare_text(read_text(new), read_text(ref), t)
    else:
        raise InputError("bad_parser")


def run(inventory: Path, volatile: Path, commands: list, scratch: Path, reference: Path) -> dict:
    inv = load_inventory(inventory)
    vol = load_volatile(volatile)
    cmds = {int(c["index"]): c for c in commands}
    items = []
    for row in inv:
        path, idx = row["path"], int(row["command"])
        cmd = cmds.get(idx, {"skipped": True, "exit_code": None})
        item = {
            "path": path,
            "command": idx,
            "skipped": bool(cmd.get("skipped")),
            "exit_code": cmd.get("exit_code"),
        }
        present = (scratch / path).is_file() and not item["skipped"]
        item["regenerated"] = present
        if item["skipped"]:
            item["status"] = "not_run"
        elif not present:
            # rule 4: absent after its command; a failed unit only if that command exited 0
            item["status"] = "absent" if cmd.get("exit_code") == 0 else "absent_after_error"
        elif not (reference / path).is_file():
            item["status"] = "reference_missing"  # a published file missing: an artifact defect
        elif vol.get(path) == "whole":
            item["status"] = "pass"
            item["content"] = "excluded"
        else:
            t = Tally()
            try:
                compare_file(path, row["parser"], scratch, reference, t)
                item["status"] = "pass" if t.outside == 0 and t.compared > 0 else "fail"
            except InputError as exc:
                item["status"] = "fail"
                item["error_class"] = exc.args[0]
            item["compared"] = t.compared
            item["outside"] = t.outside
            item["locations"] = t.first
        items.append(item)
    return {"claim": "C2", "items": items}
