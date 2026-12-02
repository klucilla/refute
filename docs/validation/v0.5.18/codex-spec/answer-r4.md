FIX_REQUIRED

1. **NR-R5.** `HEAD` matched `d35787d5` and was on `main`. The three hash checks, frozen F1 replay, per-star counts, paired bootstrap and reported-only embedded-baseline diagnostic are faithful (`nrr5.py:94–178,235–245,273–334`).  
   At `nrr5.py:175–178,350–392`, require “A missing expected TIC or arm count is a recorded Stage A gap. Exit 3 before any correction 5 call.” The current fallback can raise `KeyError`.  
   At `nrr5.py:194–206,391–403`, require “Stage B uses the verified Stage A arrays. Record worker failures as gaps and preserve Stage A baseline counts independently of Stage B completion.” At `:226`, use `"lost_reason": slot["reason"],`.

2. **Freeze.** The sizing rule is faithful. I independently obtained **135 replicates, 134 required passes, joint power 0.887149** (`size18.py:60–91`, `d1-record.md:74–86`, `OPEN-V0518.md:5`).  
   At `size18.py:156–165` require “Freeze only the committed timing output whose SHA-256 matches the successful 20-worker launch receipt.” At `runlog18.py:105`, use `"after": ["seeds-1", "timing-1"],`.  
   At `d1-record.md:89–106` add “Report one-sided N1/R1 Clopper–Pearson upper bounds for class 0 in each cell at α = 0.05/6. For R6-dt, report would-be clips and the delivered shift only for slots with an independent SD at the same geometry. If trimming leaves fewer than two reference draws, record that shift as unrun.”

3. **Injection and S2.** The null identity and red-shift magnitude are correct. At `d1-record.md:39`, use “The signed red shift is \(+D\sigma_{\rm ref}\) times the deeper parity’s mean flux for even, and negative for odd” (`d2_sim.py:115–126`, `sim18.py:150–169`). S2 correctly multiplies both denominator variances by \(k\) and leaves the injection fixed (`sim18.py:195–222,245–272`).  
   At `d1-record.md:99–100` and `sim18.py:225`, require “Report true variance per arm as \(q_d^\top C_{\rm cell}q_d\), where \(q_{d,i}=q_i(1-d_i)\) and \(C_{\rm cell}\) is the generating raw-noise covariance.” The stored `sdt**2` is the pre-injection variance.

4. **Binding form.** Sharing, draw order, the conditional lift and the loss and coverage gates match (`sim18.py:124–147,185–224,290–351`). `tally` ignores both validity flags, and baseline R1 is skipped when only correction 5 loses the red row (`sim18.py:226–240,309–358`).  
   Require “Any failed `invariant` makes the cell `unresolved`. Any failed mode-none contrast identity makes that version’s R1 bound `unresolved`. Evaluate baseline R1 on every baseline-assessed red row using the geometry’s \(q\), independently of correction 5’s assessment.” Keep the geometry preflight’s incompatible-S1 result as `unresolved` without running that cell.

5. **Caps and launch.** Reported work trims first, and the CY launcher has no binding command and permits one NR-R5 attempt (`size18.py:125–149`, `runlog18.py:80–109,235–275`). At `size18.py:119`, use `budget = SHARE * CAP_S - used_s - nrr5_s` and mirror it in `d1-record.md:175–176`. The charter’s 80% applies to total projected spend.  
   At `runlog18.py:322–325,365–373`, require “Refuse `timing-1` and `nrr5-1` unless the worker count selected at launch is 20 and the full window is outside business hours. Set NR-R5’s timeout to 1,500 seconds and pass the remaining phase disk allowance to the job meter.” The current timeout is 1,800 seconds and the meter defaults to unlimited writes.

