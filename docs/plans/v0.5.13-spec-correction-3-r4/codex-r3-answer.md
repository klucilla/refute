**SURVIVED.** Revision 4 faithfully implements AW3. No blocking findings remain.

1. **Non-blocking · lines 241, 297.** These are the only lines changed since round 2. All 18 hunks of the current patch reconstruct revision 4 byte for byte, and revision 3 matches its recorded SHA-256. The Riley and Scott wording matches the stored literature review in the offline check.

2. **Non-blocking · lines 281–297, 325, 341–348, 458–468.** The phase values are correct: **0.6875** at half a bin, a minimum of **0.65625** at three-eighths, and **0.82** at one-tenth. The one-way bound holds with all four grids valid and unchanged weights. B3 carries grid validity by reference to that property. The 39 of 3,000 is correctly presented as a model expectation.

3. **Non-blocking · lines 243, 325, 479–483, 503, 513, 520, 551, 615–621.** All eight B1–B4 blocks match word for word, with the required placements and markers. The separate B4 note correctly checks for absent metrics on the two `not_assessed` fixtures.

4. **Non-blocking · lines 441–447, 480–486, 632.** Independent recounts confirm **+0.73%, +0.14%, 0%, +37.2%**, median **486** bins, an aligned ratio of **0.689458** with zero exceedances, and the exact **16 of 86** F1 assertions with **167** remaining overall.

5. **Non-blocking · lines 4–14, 170–183, 289–297, 468, 487, 498, 546–551.** All nine requested non-blocking items are present, and item 10 is unapplied. The AW1 reviews, floor alternatives, second-failure risk and Decision B limit are recorded. The diff preserves A′, the failure procedure and the measurement thresholds.