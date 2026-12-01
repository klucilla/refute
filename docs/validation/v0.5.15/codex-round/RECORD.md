# Record: the round's single Codex review (block CM, step 5)

- **How:** `.cache/v04/tools/codex_affinity.ps1` with `-Workdir` on a clean detached checkout of
  `03aef530a323a14ac8d30479a68c7ab0cef3da18`; sandbox read-only, CPU affinity 8 to 31; a new
  thread, `01a23269-933c-7b01-bd2f-1df684d2a1f3`. Range: `8b634031..03aef530`. Outside the phase's
  round budget (the round's final review; Process diet).
- **Prompt:** [prompt.md](prompt.md) (SHA-256
  `96551d7e2587c7b37b2400aa8d1dcd19ec6184fd6658d7af080470d1c8d362c9`); **answer:**
  [answer.md](answer.md) (`53b73661bf76fc7a128e8d1a953af66f2b93519675f128f5e237e45a21deac4e`),
  stored unchanged.
- **Verdict:** `FIX_REQUIRED`, five findings, all with a realistic trigger, all fixed directly
  (amendment 2): the demo command stops writing bytecode before it imports the demo (limit L3 of
  the report for modules loaded earlier; a test checks it with `PYTHONPYCACHEPREFIX`); `run.py`
  takes one output folder, `{out}`, for the command and the evidence; it records a cut-short
  report row instead of failing, and an error reading the evidence never loses the `after` line;
  the report counts 3 budget rounds and states that CPU time and peak disk were not measured.
