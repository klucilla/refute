FIX_REQUIRED

1. `HEAD` matched `7ff98e0d` and was on `main`. The diff stays within `codex-spec/README.md:16–32` and the stated test and §10 changes. Two round 1 wording qualifications remain.  
   At `v0.5.18-f1-correction-5.md:100–101`, replace “the full span” with “the sample count, which can differ from the grid span.”  
   Replace §9.3 (`:154–157`) with “The banded form omits cross-epoch terms above \(K\), including all cross-epoch terms on the binding grid without detrending. Spectral clipping can restore such terms. Omitting a positive sum lowers the banded variance relative to the full form, and omitting a negative sum raises it.”

2. The guards are correct and §7 matches their order, including the interleaved self-checks. Conversion and shape checks run inside the handler, both influence checks precede \(K\), the AM2 rank check precedes residuals, and the variance and spectral checks precede the floor (`f1c5.py:327–346,375–473`, `v0.5.18-f1-correction-5.md:122–134`).

3. No additional assessment change surfaced. Outside the intended guards, only the taper changes scoring arithmetic, at \(k>N_a\). F1’s coverage count is preserved after F1 returns. Input failures before F1 report zero (`f1c5.py:329–360,428–473,494–496`).

4. The tested paths match. At `v0.5.18-f1-correction-5.md:178–179` use “the Bartlett weights on the toy AM2 curve, where \(K<N_a\).”  
   Replace the untested list at `:185–187` with “Untested `not_assessed` paths: short segments, invalid steps, nonincreasing grid indices, both rank checks, nonfinite \(h\) or lag estimates, nonpositive \(\hat\gamma(0)\), the variance and spectral guard, nonpositive \(V\), numerical exceptions, and the three self-checks.”  
   Replace `codex-spec/README.md:34–35` with “This revision defines 26 pytest cases. The recorded JUnit run reports 25 tests, with zero failures, errors or skips.” I counted the parametrized cases without rerunning them (`test_v0518_f1c5.py:50–443`).

