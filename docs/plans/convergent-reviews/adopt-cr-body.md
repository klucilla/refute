**ADOPT-CR: Convergent reviews, adoption of the final text (#218)**

I approve the adoption of **Convergent reviews**, as follows.

1. **The adopted text** is [`docs/plans/convergent-reviews/final-text.md`](https://github.com/klucilla/refute/blob/783d4802cde32470db0776fb74f2f6a59cdff260/docs/plans/convergent-reviews/final-text.md), committed at `783d4802cde32470db0776fb74f2f6a59cdff260`, SHA-256 `c9cc4c34d228b9e2ff6fcbe41f11279eea62b67e9d5016a6096bc830daa543c5`. It is proposal v2 with the five edits of the second blind review ("Safeguards affected and minimal edits") applied exactly as written, and nothing more. The cross-reference added to the Codex line of "Process diet" ("For charter, lock-spec and freeze reviews, see also **Convergent reviews** below.") is a pointer only and adds no rule.
2. **Sources**, by SHA-256:
   - proposal v2 (`proposal-v2.md`): `b18cd32b5232f3d510587a2bd3cb091c7964d26f54d78b5b25a1357676a3c9a7`;
   - the first blind review (`blind-review-answer.md`): `a5a8e2755163d505a46870c34d0a46c7497c35278cbe55c2f357867538e6f2ad`;
   - the second blind review (`blind-review-2-answer.md`): `391332aa14633fe330729755a1fd1e48f93051a4069732255efb195c1b3b8a06`.
3. **The pull request** is https://github.com/klucilla/refute/pull/232, with head `dcfcb40373a146d809c35b9ec30307930bfbab2f`. I approve exactly the tree `f0f61548d347d04c0f506e7efc88f0c24436b4e5` (`git rev-parse dcfcb40373a146d809c35b9ec30307930bfbab2f^{tree}`).
4. **Scope.** It applies to phases opened after this adoption. Existing phase authorizations, verdicts and records keep their force.
5. **Order after this approval** (no force push of any branch):
   1. Amend the message only of the head commit to add the trailer `Lane-Approval: <the id of this comment>`. The tree must stay `f0f61548d347d04c0f506e7efc88f0c24436b4e5`, and its parent must stay `f8f8b5c6884b99964db7fd23c139262120697907`, the tip of `main`.
   2. Run `scripts/ci_evidence.py` on the amended commit, at the level `scripts/ci_plan.py` gives for it. For this change it gives `docs`, with no test job; if it gives `fast` or `full`, the evidence must hold at that level.
   3. Push the amended commit directly to `main` as a fast-forward, with no other change. If `main` has moved, stop: a rebase or any change of the tree needs a new approval.
   4. Close pull request #232 with a comment that names the commit on `main`, and delete the branch `convergent-reviews` (its tree is the approved one). **Approved.**