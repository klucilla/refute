"""Prove that the freeze review's texts were applied literally to the two rules, and nothing else.

    apply_check.py <out.json>

The review's answer (``answer.md``, its SHA-256 checked) and the two rules at the reviewed commit
``fd470aff`` (read with ``git show``) are compared with the working files. Texts are normalized
(a blockquote marker and its space removed at each line start, ``**`` removed, every whitespace
run collapsed to one space), so that rewrapping does not count as a change. Each reviewer text is
cut from the normalized answer between literal anchors; the script then applies the declared
replacements to the normalized base and requires the result to equal the normalized working file.
The only words added that are not the reviewer's are listed in ``CONNECTORS``. Writes the result
exclusively; exits 1 if any check fails. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
ANSWER_SHA = "0388b016b795358b286c600163582bd4734f317c1d93d1dbe3781990445d5e57"
BASE = "fd470affae7af429d30afbcaa186e191df3f93a3"
SPEC = "docs/plans/v0.5.17-gates-spec.md"
POOL = "docs/plans/v0.5.17-pool-rule.md"
CONNECTORS = ["Further limits: "]

# reviewer texts: (name, start anchor, end anchor) in the normalized answer
REVIEWER = [
    ("item1", "The thresholds are certified only under v0.5.17's declared synthetic model (§§1–4), "
     "for G = 100,", "before its lock."),
    ("item2", "A row is lost when it is not assessed", "R-b stays unresolved."),
    ("item3", "Fix the literal seed, the product lookup", "cannot change it."),
    ("item4", "If the evidence cannot place the release on the required side of both boundaries, "
     "eligibility remains unresolved: the sector", "leaves the check unmet."),
    ("seed", "The seed is the SHA-256 of the lock commit's lowercase hex ID.", None),
    ("limits_a", "the a range is assumed and not measured", "(61 of 2,000)."),
    ("limits_plateau", "On the plateau, c_N is the largest ideal null count", "class samples."),
    ("limits_redraw", "c_N differs by one count between G = 60", "redraw of the derivation."),
    ("limits_f1", "The current F1 would fail these gates on panel R's recorded rates.", None),
    ("limits_c5", "That is expected (F1 correction 5 is planned), but correction 5",
     "thresholds known."),
    ("limits_pool", "Only the prospective pool protects the confirmation;", "should cite this."),
]  # fmt: skip


def norm(text: str) -> str:
    lines = [re.sub(r"^\s*>\s?", "", line) for line in text.splitlines()]
    return re.sub(r"\s+", " ", " ".join(lines).replace("**", "")).strip()


def cut(text: str, start: str, end: str | None) -> str:
    i = text.find(start)
    if i < 0:
        raise SystemExit(f"anchor not found: {start[:50]}")
    if end is None:
        return start
    j = text.find(end, i + len(start))
    if j < 0:
        raise SystemExit(f"end anchor not found: {end}")
    return text[i : j + len(end)]


def git_show(path: str) -> str:
    out = subprocess.run(["git", "show", f"{BASE}:{path}"], cwd=ROOT, capture_output=True,
                         check=True).stdout  # fmt: skip
    return out.decode("utf-8")


def main() -> int:
    out = Path(sys.argv[1])
    answer_b = (HERE / "answer.md").read_bytes()
    checks = {"answer_sha256_ok": hashlib.sha256(answer_b).hexdigest() == ANSWER_SHA}
    ans = norm(answer_b.decode("utf-8"))
    rev = {name: cut(ans, s, e) for name, s, e in REVIEWER}
    base = {p: norm(git_show(p)) for p in (SPEC, POOL)}
    new = {p: norm((ROOT / p).read_text(encoding="utf-8")) for p in (SPEC, POOL)}
    spec_old_null = cut(base[SPEC], "Null gate: pass iff at most c_N = 17", "R-b stays unresolved.")
    spec_old_cert = cut(base[SPEC], "The thresholds are certified only under v0.5.17's declared",
                        "before its lock.")  # fmt: skip
    spec_anchor = "Nothing here is a verdict on F1 or on any star."
    pool_old_g = cut(base[POOL], "Fix the literal seed, G, product lookup", "in the lock.")
    pool_old_unres = cut(base[POOL], "If the evidence cannot place the release",
                         "leaves the check unmet.")  # fmt: skip
    limits = " ".join(rev[k] for k in ("limits_a", "limits_plateau", "limits_redraw", "limits_f1",
                                       "limits_c5", "limits_pool"))  # fmt: skip
    expected_spec = (
        base[SPEC]
        .replace(spec_old_null, rev["item2"], 1)
        .replace(spec_old_cert, rev["item1"], 1)
        .replace(spec_anchor, CONNECTORS[0] + limits + " " + spec_anchor, 1)
    )
    expected_pool = (
        base[POOL]
        .replace(pool_old_g, rev["item3"] + " " + rev["seed"], 1)
        .replace(pool_old_unres, rev["item4"], 1)
    )
    checks.update({
        "reviewer_texts_present": {k: (v in new[SPEC] or v in new[POOL]) for k, v in rev.items()},
        "spec_equals_base_with_replacements": new[SPEC] == expected_spec,
        "pool_equals_base_with_replacements": new[POOL] == expected_pool,
        "replaced_spans_found_once": all(base[p].count(s) == 1 for p, s in (
            (SPEC, spec_old_null), (SPEC, spec_old_cert), (SPEC, spec_anchor),
            (POOL, pool_old_g), (POOL, pool_old_unres))),
    })  # fmt: skip
    ok = (checks["answer_sha256_ok"] and all(checks["reviewer_texts_present"].values())
          and checks["spec_equals_base_with_replacements"]
          and checks["pool_equals_base_with_replacements"]
          and checks["replaced_spans_found_once"])  # fmt: skip
    res = {"schema": "refute-v0517-freeze-apply-check-1",
           "labels": ["exploratory", "method_status: not_validated"],
           "base_commit": BASE, "answer_sha256": ANSWER_SHA,
           "files": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in (SPEC, POOL)},
           "normalization": "blockquote markers and ** removed, whitespace collapsed",
           "connectors_not_from_the_review": CONNECTORS,
           "replacements": {
               SPEC: ["blocking item 2 replaces 'Null gate: ... R-b stays unresolved.'",
                      "blocking item 1 replaces the block quote's last sentence",
                      "the limits additions inserted before 'Nothing here is a verdict ...'"],
               POOL: ["blocking item 3 and the seed sentence replace §5's first sentence",
                      "blocking item 4 replaces §2's last two sentences"]},
           "checks": checks, "ok": ok}  # fmt: skip
    with out.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({"ok": ok, "checks": checks}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
