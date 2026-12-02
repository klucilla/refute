SOUND

The revised budget justifies the enclosure used to certify S1. I found no blocking item before the binding chain.

- **Taylor bounds and rounding.** The adjacent partial sums bracket sine and the reduced exponential on their respective domains. The stated padding covers rounding of the series, argument construction, and the `z^1024 × z^128` reconstruction. The certification path no longer relies on the platform’s `sin` or `exp` accuracy. SciPy remains an independent cross-check. [sim17.py](/C:/Projetos/refute/.cache/v0517/codex-d1-checkout/docs/validation/v0.5.17/tools/sim17.py:179)
- **Knot lookup and integration.** The running maximum of sine upper bounds and the reverse running minimum of sine lower bounds give the correct search arrays. The lower lookup at zero safely falls back to the exact \(q(0)=0\). The upper lookup at one reaches the last knot, whose integral includes the endpoint allowance. The normalization and final ratio bounds widen outward. [Tail enclosure](/C:/Projetos/refute/.cache/v0517/codex-d1-checkout/docs/validation/v0.5.17/tools/sim17.py:248) · [Correlation lookup](/C:/Projetos/refute/.cache/v0517/codex-d1-checkout/docs/validation/v0.5.17/tools/sim17.py:275)
- **Non-blocking helper edge case.** A positive subnormal result from `_exp_bracket` can round up despite the relative lower padding. In this S1 calculation, only the \(B\) term can reach that range, and subtracting a subnormal \(B_{\rm lo}\) rounds back to the normal \(A_{\rm hi}\). The integrand’s upper bound stays valid. Returning zero for subnormal lower results would make the helper’s standalone contract exact. [sim17.py](/C:/Projetos/refute/.cache/v0517/codex-d1-checkout/docs/validation/v0.5.17/tools/sim17.py:213)

Reviewed `d9450ff1a293a66266c03826b3ec88222b336938` read-only. I ran no phase tools or self-tests and computed no thresholds or results. Actual attainment and runtime remain unverified.

