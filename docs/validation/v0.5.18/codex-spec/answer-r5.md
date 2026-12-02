FIX_REQUIRED

1. `HEAD` matched `706a7e76` and was on `main`. The sizing, timing receipt, prerequisite, timeout and disk-meter fixes landed. No binding threshold or cell list changed (`size18.py:119,158–169`, `runlog18.py:119–131,382–444`). Remaining NR-R5 and simulation gaps are below.  
   `runlog18.py:323,391` checks two different worker snapshots. Remove the earlier check and add after `workers = workers_now()` the exact check `if spec.get("night") and workers != 20: problems.append(f"{a.attempt} requires 20 workers outside business hours")`.

2. The pin accepted in-memory changes to `main`, a top-level `sys.path` call and a decorator on a pinned function (`runlog18.py:99–109,256–301`, `sim18.py:43–45,653–690`).  
   Replace the comparison rule with “Verify the historical blob against the launch receipt and compare the complete ordered module AST. Exempt only the bodies of `occurrence` and `tally` and the verified undecorated `arm_variances` addition. Preserve all other nodes, including entry points, decorators and defaults. Pin `docs/validation/v0.5.16/tools/seeds.py` to the receipt.”

3. The verified arrays, exclusive markers and Stage A baseline summary preserve the once rule (`nrr5.py:200–212,292–343,418–439`). A missing arm can still raise before Stage A, submission failures escape `_collect`, and the Stage B hash-gap return lacks fields the collector needs.  
   At `nrr5.py:386` use `expect[p["tic"]] = p`. At `:350–365` require “Record exceptions from both `submit()` and `result()` as per-star worker gaps.” At `:212` use `raise ValueError("the normalized curve differs at stage B")` so `_collect` records the gap and `summarize` counts the missing rows as lost.

4. Baseline R1 now runs independently and checks its own contrast (`sim18.py:246–268`). The S1 variance still uses the pre-lift covariance, and `tally` counts failures while leaving decision booleans intact (`sim18.py:172–187,244,377–395`, `d1-record.md:43–46`).  
   Use “For S1, use \(C_{\rm cell}=C+\pi\lambda L(ss^\top-QCQ^\top)L^\top\), where \(L=CQ^\top(QCQ^\top)^{-1}\) and \(s=\sqrt{\operatorname{diag}(QCQ^\top)}\). Return `joint_pass=None` after any failed invariant and `r1_red_pass=None` for the version with a failed identity. Propagate either `None` as `unresolved` in the corresponding cell result.”

