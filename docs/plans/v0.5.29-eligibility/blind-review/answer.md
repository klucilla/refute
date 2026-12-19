ACCEPTABLE WITH THESE EDITS

## (a) Can the locked execution count as confirmation under the existing rules?

**No.**

- Item 4 requires both pre-registration under a lock and unexposed, uninfluential data, or prospective data. These are cumulative requirements for the retrospective route (`CLAUDE.md:114-117,131-137`).
- X1 evaluated all 54 rows, including the disagreement on C1-45. The comparison outcome is foreseeable before the proposed lock (`ROADMAP.md:134-144`, `determination.md:7`).
- Rerun approval authorizes execution. It does not establish confirmatory eligibility (`CLAUDE.md:119-128,132-133`).
- Earlier authorizations were phase-specific and concerned files previously read. They do not extend to this phase or authorize confirmation following X1's complete evaluation (`ROADMAP.md:246-250,317-320,393-396,470-473`).

The proposed determination therefore requires an explicit exception. The maintainer's authority to resolve review disagreements remains subject to the existing rules (`CLAUDE.md:192`).

## (b) Does the exception weaken a protected safeguard?

**None of the protected safeguards necessarily needs to be weakened.** The exception expressly relaxes item 4's exposure requirement. Three ambiguities must be resolved to keep that relaxation confined to item 4.

| Safeguard | Assessment |
|---|---|
| Pre-registration, locks and rerun approval | Preserved for the new execution. E4, C1 and V1 have specified procedures, triggers and approval stops (`CLAUDE.md:102-110,144-148,300-304`, `v0.5.29-charter.md:51-57,98-104`). |
| Hidden data | Preserved. The exception expressly excludes holdouts, hidden windows and reserved confirmation sets (`CLAUDE.md:135-136`, `determination.md:19-21`). |
| Deterministic verdicts, vocabulary, evidence and coverage | Preserved by the frozen comparison, verdict table, recount and distinction between verified checksum evidence and zero examined evidence (`CLAUDE.md:144-146,263-267,294-296`, `v0.5.29-charter.md:7-8,34,44-45,76`). |
| Earlier verdicts and advancement | No earlier C1 verdict exists. However, the advance rule independently requires fresh confirmation data for a correction round. The exception must expressly preserve that restriction (`CLAUDE.md:146-147`, `ROADMAP.md:27-43,119,171`, `v0.5.29-charter.md:12-19`). |
| Results are never tuned to pass a gate | The unchanged comparison and retention of C1-45 support compliance. The present prohibition on outcome-informed choices covers private outputs only, although the aggregate outcome is already known. This leaves an avoidable gap (`ROADMAP.md:17-19,137-144`, `determination.md:10-13,25-27`). |
| Other non-negotiable and operational rules | No relaxation is authorized. The claim concerns printed numbers, preserves the author's reply period, uses synthetic fix tests and excludes dependency changes (`CLAUDE.md:144-148,281-296`, `v0.5.29-charter.md:7-8,40,68-71,103-106`). |

**F3 deserves particular attention.** It changes package admissibility, which can affect whether criterion 4 is met, even with an unchanged comparator token. The defect predates X1, and X1 had no undecided rows. Those facts support the proposed fix but do not establish that its adoption was independent of the known outcome (`ROADMAP.md:137-139,190-193`, `v0.5.29-charter.md:24,36,76,86,96`).

The supplied documents establish no actual result tuning.

## (c) What would make the exception acceptable?

Require explicit adoption following blind review, preserve the advance rule independently, prohibit choices informed by X1's known outcomes, and reconcile the byte-identity and code-change conditions with the charter's actual permitted changes (`ROADMAP.md:27-43,69-77`, `determination.md:10-12,24-27`, `v0.5.29-charter.md:24-27,34-40`).

The resulting verdict would establish only the outcome of the specified direct replication. It would carry no independent predictive confirmation (`determination.md:16,19-21`, `v0.5.29-charter.md:7-8`).

## Minimal verbatim edits

### 1. `determination.md:11-12`

Replace:

```text
No rule, threshold, predicate, manifest row or verdict line changes after X1; C1-45 is untouched.
3. The only code changes are the fixes of F1 and F3
```

With:

```text
No comparison rule, threshold, comparison predicate, manifest row or verdict-table line changes after X1; C1-45 is untouched.
3. Apart from the labels, phase metadata, documentation and tests enumerated in charter section 5, items 3 to 5, the only code changes are the fixes of F1 and F3
```

### 2. `determination.md:25-27`

Replace:

```text
- any byte of the files of item 1 differs from V's at the lock, or any rule, threshold, predicate, manifest row or verdict line changes after X1;
- a code change beyond the fixes of F1 and F3, or one of them found to change a row's computation or the token the comparator writes;
- X1's private outputs are opened, or a choice is shown to have been made from them;
```

With:

```text
- any byte protected by charter section 5's byte-for-byte requirement differs from V's at the lock, or item 2 of the basis fails;
- a change beyond those enumerated in charter section 5, items 1 to 5, or any change to a row's computation or the token the comparator writes;
- X1's private outputs are opened, or any choice of comparison, package admission, fix, exit criterion or failure disposition is shown to have been informed by X1's outcomes, including the recorded summary;
```

### 3. `v0.5.29-charter.md:24`

Replace:

```text
No rule, threshold, predicate, manifest row or verdict line changes after X1; C1-45 is untouched. (3) The only code changes are the fixes of F1 and F3
```

With:

```text
No comparison rule, threshold, comparison predicate, manifest row or verdict-table line changes after X1; C1-45 is untouched. (3) Apart from the labels, phase metadata, documentation and tests enumerated in section 5, items 3 to 5, the only code changes are the fixes of F1 and F3
```

### 4. `v0.5.29-charter.md:25`

Replace:

```text
it changes no rule and is no precedent, and it is no precedent for a claim with a holdout or a hidden window.
```

With:

```text
it is subject to the [eligibility determination](v0.5.29-eligibility/determination.md) in full, including its conditions of withdrawal, which are part of the basis above. It excepts only the exposure requirement of Process diet 2, item 4, and creates no precedent. It does not waive the advance rule: if this is a correction round requiring a fresh confirmation set, the exception is unavailable.
```

### 5. `v0.5.29-charter.md:27`

Replace:

```text
either OPEN-V0529 records the authorization of this section as the maintainer's decision, with the disagreement named, or the phase does not open until such an exception is adopted after its blind review.
```

With:

```text
the phase does not open unless the maintainer explicitly adopts the narrow exception after its blind review and records that decision, with the disagreement named, in OPEN-V0529.
```