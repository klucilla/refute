"""C3: the selection, read from the regenerated summaries (lock-spec, section 5).

Six units: ``systems``, ``members`` and the counts of systems of 4, 5, 6 and 7 stars. Both
summaries are paths of E written by the search command, so they are read from the host's copy
taken when that command exited (``regen``, as in C2), never from the scratch. A file that is
absent, unreadable or lacks a key after the search command exited 0 makes the units it holds
completed failed units (lock-spec, section 5). After a non-zero exit, those units are not
completed and the attribution decides. Only a summary the host recorded ``regular`` at the search
command's exit is read; any other state is never read from ``regen``.
"""

from __future__ import annotations

from pathlib import Path

from common import HOST_FAILURES, InputError, read_json, under

S9 = "selection/out/s9_summary.json"
S4 = "selection/out/s4_summary.json"
EXPECTED = {
    "systems": 244,
    "members": 501,
    "bodies_4": 209,
    "bodies_5": 33,
    "bodies_6": 1,
    "bodies_7": 1,
}
BODY_KEYS = {"bodies_4": "4", "bodies_5": "5", "bodies_6": "6", "bodies_7": "7"}


def _read(regen: Path, rel: str, state):
    if state != "regular":
        return None, state if isinstance(state, str) and state else "absent"
    try:
        return read_json(under(regen, rel)), None
    except InputError as exc:
        return None, exc.args[0]


def run(regen: Path, search_exit_code, search_skipped: bool, outputs: dict | None = None) -> dict:
    """``outputs``: the host's states of the search command's paths. A summary is read only
    when its state is ``regular``; a Refute-side failure (``HOST_FAILURES``) leaves the units it
    holds ``not_run``."""
    units = []
    if search_skipped:
        return {"claim": "C3", "units": [{"unit": u, "status": "not_run"} for u in EXPECTED]}
    host_failed = {
        rel: (outputs or {}).get(rel)
        for rel in (S9, S4)
        if (outputs or {}).get(rel) in HOST_FAILURES
    }
    states = outputs or {}
    s9, e9 = _read(regen, S9, states.get(S9))
    s4, e4 = _read(regen, S4, states.get(S4))
    by_bodies, e_b = None, e4
    if s4 is not None:
        try:
            by_bodies = s4["elbadry/dedup"]["by_bodies"]
            if not isinstance(by_bodies, dict):
                by_bodies, e_b = None, "bad_type"
        except (KeyError, TypeError):
            e_b = "missing_key"
    for unit, expected in EXPECTED.items():
        if unit in BODY_KEYS:
            if by_bodies is None:
                value, err = None, e_b
            else:
                extra = set(by_bodies) - set(BODY_KEYS.values())
                value = by_bodies.get(BODY_KEYS[unit])
                if value is None:
                    err = "missing_key"  # as a missing systems or members key
                else:
                    err = "extra_keys" if extra else None
        else:
            if s9 is None:
                value, err = None, e9
            else:
                value = s9.get(unit) if isinstance(s9, dict) else None
                err = None if value is not None else "missing_key"
        item = {"unit": unit}
        source = S4 if unit in BODY_KEYS else S9
        if source in host_failed:
            item["status"] = "not_run"
            item["error_class"] = host_failed[source]
        elif err is not None and search_exit_code != 0:
            item["status"] = "absent_after_error"
        elif err is not None:
            item["status"] = "fail"
            item["error_class"] = err
        else:
            ok = isinstance(value, int) and not isinstance(value, bool) and value == expected
            item["status"] = "pass" if ok else "fail"
            item["value"] = (
                value if isinstance(value, int) and not isinstance(value, bool) else None
            )
        units.append(item)
    return {"claim": "C3", "units": units}
