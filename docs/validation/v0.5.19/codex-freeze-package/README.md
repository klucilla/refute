# v0.5.19 block DE: Codex on the rule freeze review package

Labels: `exploratory`, `method_status: not_validated`. Block DE, step 5 (#218, #224): SRC-V0519
item 2 asks that the freeze review's package (prompt and manifest, as for v0.5.17) be prepared,
committed and checked by Codex before the adviser runs it. These are rounds 4 and 5 of the charter's
budget of 20 (`docs/plans/v0.5.19-charter.md`, section 8; rounds 1 to 3 are in
[`../codex-port/`](../codex-port/README.md)); 15 remain. Codex ran read only (sandbox read-only), on
CPUs 8 to 31, through `.cache/v04/tools/codex_affinity.ps1 -Workdir`, in the clean detached checkout
`.cache/v0519dd/codex-co` at the commit named in each round. Round 2 resumes round 1's thread.

These records are kept outside `docs/plans/v0.5.19-freeze-review/` and are not listed in its
`MANIFEST.json`: the freeze reviewer is blind to them.

| Round | Reviewed | Prompt | Answer, unchanged | Verdict |
| --- | --- | --- | --- | --- |
| 1 (budget 4) | `9d9cb448f244a15e623cb91faa07e1f8a626d180` | [`prompt-r1.md`](prompt-r1.md), 5,313 bytes, SHA-256 `0cfe94ce26064db812ed947969cc91a4dfa195bec09dc5f76c02304cdae8d5ff` | [`answer-r1.md`](answer-r1.md), 6,793 bytes, SHA-256 `d462ce8fe36da7e9614e55848ae6fed8d92ebb196f78d9a1e28c142dc22b14a4` | `FIX_REQUIRED` |
| 2 (budget 5) | `5a7098afa37b185080531fd5e600ecc5ef800174` | [`prompt-r2.md`](prompt-r2.md), 1,888 bytes, SHA-256 `02810130c47345ef809c7e4ad8e38ed393c2f866d6fd0114810669458bd4f705` | [`answer-r2.md`](answer-r2.md), 859 bytes, SHA-256 `90acc88acd0dac5d7dffd3add90691b4e3da80b7031fe2661c59840aaa1c704b` | `APPROVABLE` |

Thread `01a23c64-a83a-7822-bbc4-c9e768944afa` (new in round 1, resumed in round 2). Usage as each
run reports it: round 1, 678,603 input tokens (590,336 cached), 9,307 output (2,389 reasoning);
round 2, 1,142,768 (1,042,176 cached), 12,010 output (2,739 reasoning).

The answers' file links name the review checkout `.cache/v0519dd/codex-co`; the files are the same
as in the commits named above.

## The package as approved by round 2

At `5a7098afa37b185080531fd5e600ecc5ef800174`: `docs/plans/v0.5.19-freeze-review/prompt.md`,
7,770 bytes, SHA-256 `3def770e4b9a471633182def9ecf458a2975e78414180c0c9a4c93a5da397cbe`, and
`MANIFEST.json` (24 files hashed as blobs at `77ab38a78595073297c3cfb8596dda42fa3168c8`, the port
commit). Neither file changes in the later commit that stores these records.

## Round 1: applied

1. Blocking, blindness and σ_ref: `docs/plans/consult-224/DECIDE-224.md` removed (it states an
   earlier adviser's recommendation); the harness's choice no longer named beside the two formulas;
   Codex's derivation-first paragraph adopted (trace the v0.5.17 and v0.5.16 D1 records, the
   v0.5.16 charter section 3, `sim17.py` and `d2_sim.py` before opening the harness; predicted gate
   outcomes left out; an unsettled definition returns `NOT_APPROVABLE`). Kept outside the package,
   as Codex confirmed: the v0.5.17 freeze review's `RECORD.md` and `answer.md`, the v0.5.18 D1
   record and `sim18.py`. The `sim17.py` change at `5bcbe1f0` touches comments and docstrings only.
2. Blocking, decision scope and answer: Codex's answer paragraph adopted verbatim.
3. Blocking, allowlist and execution: the review is static ("Inspect the listed tests as source.
   Keep the review static."); `detrend.py`, `params.py`, `types.py` and `synthetic.py` added
   (computed from the blobs; equal to Codex's values).
4. Manifest R: hashed whole, inspected only in lines 1 to 182 (9,046 bytes); `stars`, its last
   field, begins at line 183.
5. Context: "The two earlier rounds left #224 unmet."

## Round 2

`APPROVABLE`, no fix. Codex notes that the adviser must verify the pushed package SHA before opening
the session.

## For the adviser (from round 1, item 5; not part of the package)

Before opening the session, verify the exact pushed package SHA, a clean checkout, the prompt entry,
and each listed file's byte count and SHA-256; stop on any mismatch. Run one fresh read-only
`claude-fable-5-2` session with a 400,000-token cap, supplying the verified prompt and the listed
files only. After the session, store the answer byte for byte at
`docs/plans/v0.5.19-freeze-review/answer.md` and record the model, thread or session ID, reviewed
SHA and artifact hashes. Codex verifies any verbatim changes. Adoption remains a maintainer stop
under the charter's section 6.3. A second Fable session needs a new authorization.
