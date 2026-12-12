## Recommendation

**Choose option (ii), applied consistently to all 54 rows, with a separate, mandatory correspondence audit against the printed paper.**

The charter should make the author's pre-existing checks the authority for numerical acceptance. The paper establishes what published statement each check represents. Refute independently implements the checks and establishes that correspondence.

This requires a small but important clarification of the C1 question. The v0.5.24 charter asked whether the printed numbers agree after rounding to their printed digits. The proposed question is narrower.

> Do the author's 54 pre-existing numerical checks hold on the pinned published files or script literals, and does each check faithfully represent the corresponding published statement, within its explicitly recorded scope?

An author's tolerance that permits disagreement with an unambiguous printed statement requires adjudication before locking.

## 1. Authority on exposed files

The binding rule is `CLAUDE.md:132–136`, Process diet 2, item 4.

> Claims, acceptance and verdicts require locked, pre-registered confirmation on targets or data that are unexposed and did not inform the choices, or on prospective data; a claim that follows a failed or weakened one on the same question cites every earlier attempt in its pre-registration.

The exposure is substantial. `v0.5.22-lock-spec.md:42–47` records that the agent informally knew whether most rows held while writing the manifest.

**No subsequent choice of predicate can undo that exposure.**

The strongest available argument under the existing rules is direct replication of an entirely pre-existing, externally specified set of checks. `CLAUDE.md:230` defines `refute replicate` as “re-derive a published claim from public data, then attack it.”

OPEN-V0524, item 0, adopted that interpretation but expressly limited its authority.

> This authorizes this phase only and changes no rule.

Therefore v0.5.25 needs a **fresh, explicit, phase-specific authority decision**, identifying the target, pin, prior exposure, all three earlier attempts and the absence of output-informed selection or numerical discretion. Preserve the exposure disclosure in every verdict and report.

The binding rule contains no express direct-replication exception. If the maintainer cannot establish that interpretation under the existing rules, stop before the verdict route. A charter cannot silently create an exception. A binding rule change would require the applicable blind review.

## 2. Proposed charter rule

> Each of the 54 expected IDs shall correspond one-to-one to an existing check in the pinned author's script. Its expression, expected value, comparison operator, tolerance, numerical semantics and applicable boundaries shall be independently transcribed from that source. An alternative representation is permitted only upon demonstrated semantic equivalence. The corresponding printed statement, units, precision and scope shall be independently established from the pinned preprint. No predicate, tolerance, transformation or exclusion may be selected using published outputs. An undocumented or materially ambiguous correspondence is `unresolved`. Any unresolved row stops the lock.

Apply this rule uniformly, including to apparently straightforward rows. Preserve the previous manifest and document each change in the new version.

## 3. Treatment of the six rows

| Row | Recommended treatment |
|---|---|
| **C1-39** | Retain `6450 au`. Inspect check line 104 and its comparison helper. Retain `sig:3` only if equivalent to the author's actual rule. |
| **C1-46** | Retain `780 yr`. Inspect line 118. The word “near” supports approximation but establishes no numerical tolerance by itself. |
| **C1-48** | Retain `300 000 yr`. Inspect line 120. Do not infer `sig:1` solely from the five trailing zeros. |
| **C1-08** | Restore the author's absolute check of 253, subject to source verification. Record the printed “one more pair” as a joint correspondence with C1-06, which requires 252. Both must hold to establish the printed relationship. |
| **C1-23** | Compare the original fraction against `0.996` using the author's actual comparison semantics. Record `99.6%` as the unit conversion. Retain `scale=100, round:1` only if equivalent across the admissible domain, including boundaries. |
| **C1-49** | Retain the range check alone, after verifying line 132, its formula and endpoint operators. Explicitly label the printed `0.17 km s⁻¹` point estimate **untested**. No claim of reproducing that point estimate. |

C1-08 illustrates why aggregate equivalence is insufficient. A plan count of 254 and baseline of 253 passes the difference predicate while failing the author's absolute predicate. Individual row attribution matters.

## 4. What the maintainer must read by hand

Require a dated correspondence record covering all 54 IDs.

- **Paper:** exact page, occurrence, complete signed token, adjoining language, units, qualifiers and scope.
- **Author's source:** every check call, actual and expected operands, helper definitions, defaults, tolerances, assignments, constants, file paths, indexing and aggregation.
- **Translation:** every nonliteral operation, precision choice, dependency between rows, rounding boundary and difference from GA.
- **Conclusion:** equivalent transcription, justified published-language correspondence, explicitly limited scope, or `unresolved`.

Perform this audit without consulting the numerical outputs again or evaluating expressions.

## 5. Which rows remain unresolved?

**All six remain pending source verification in this review.** The pinned script and PDF are absent from the clone. The manifest notes establish prior interpretations, not their correctness.

In particular, leave C1-39, C1-46 and C1-48 `unresolved` if the author's source cannot independently establish their acceptance rules. Apply the same standard to C1-23's tolerance and C1-49's boundaries.

I would reject option (i) because a uniform convention adopted after exposure still introduces consequential Refute discretion. It would also mishandle exact counts such as C1-29's `2000` unless further qualified.

I would reject option (iii) as the default because selective removal after exposure weakens the census rationale.

**Keep all 54 IDs expected. If one cannot be justified, stop the lock and record the limitation.** That is more defensible than either inventing precision or reducing coverage.