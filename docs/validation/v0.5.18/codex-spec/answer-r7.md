PROCEED_NRR5

The over-cap projection stops §4’s binding run. `nrr5-1` may run once, subject to its normal launch checks. The governing sentence is “After NR-R5 and D1's timing (no binding run), the agent stops and reports NR-R5 and the projected cost of §4's binding measurement.” `v0.5.18-charter-amendment-1.md:21–22`, `OPEN-V0518.md:6`, `v0.5.18-charter.md:128–132`.

D1 §10 matches the frozen figures at the displayed precision, including **181.32 CPU-h** binding, **199.45** with reserve, and **0.99 CPU-h** for NR-R5 at about **120 seconds** wall time. The timing SHA-256 matches seq 4. Local file and receipt checks passed. The launcher evaluates its checks before writing `before`, and its projection gate reads only `nrr5_fits_one_batch`. `d1-record.md:258–276`, `frozen.json:58–83`, `run-log.jsonl:6–7`, `runlog18.py:289–335,385–425`.

To clarify `d1-record.md:250`, replace the bullet with “a projection that does not fit the run about to launch. Carry §4’s over-cap projection in the stop report after NR-R5 and D1’s timing (AMEND-V0518-1, item 3).”

