C

- **A** violates `CLAUDE.md:230`, which explicitly requires registration in the lock commit. A declared deviation is not an approved exception.
- `calibration/OPEN-LOCKS.json:1` is empty. `scripts/lane.py:655–673` does not enforce timely registration, but that omission grants no exemption.
- **B** violates LOCK-V0529 and `docs/plans/v0.5.29-charter-final.md:52`. `check_bundle.py:153–160` rejects the third file, as defined by `compare/bundle.py:47–48`.
- `CLAUDE.md:198,234` preserves standing rules and individual approvals. The charter explicitly excludes lane-rule changes (`:106`).
- **Stop before K.** Obtain an explicit maintainer resolution authorizing the registration exception and its precise timing before proceeding. The existing approval does not resolve that conflict.