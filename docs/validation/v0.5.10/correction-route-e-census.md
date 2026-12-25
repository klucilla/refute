# Correction: two details of the route (e) census of v0.5.10 (exploratory)

**What is corrected:** the table of section "(b) Route (e)" of [the
report](../../reports/v0.5.10-report.md), made by [route_e.py](route_e.py). The census was exploratory.
No verdict, lock or acceptance used it, and none changes. The published files are kept as they are, and
nothing was computed again.

1. **The limits of each sector are 3 hours late.** `jd()` (lines 54 and 55) turns a date without a time
   zone into a Julian date with `datetime.timestamp()`, which reads it in the machine's own time zone.
   That machine was set to UTC-3: the commit with the output, `f489f3aa`, has the offset `-0300`. So each
   sector's window goes from 03:00 UTC of its first day to 03:00 UTC of the day after its last, and not
   from 00:00 to 24:00 UTC.
   - *What it changes:* a predicted transit in the first 3 hours of a sector was left out, and one in the
     3 hours after its end was counted. The counts of transits (2,454 and 21,456) and of entries with at
     least one transit (205 and 1,222) can move by a small amount in either direction.
   - *What it does not change:* which stars fall on silicon. That depends on the pointing alone.
2. **The gap between the detectors is wider than the one used.** `GAP` (line 50) leaves out 0.25 degree
   on each side of a camera's axes. The mission's handbook gives a gap that "subtend[s] 36' to 41'"
   (section 8.1), so 0.30 to 0.34 degree on each side. The 2 mm of HEASARC's page give 0.39.
   - *What it changes:* about 1 to 2.5 % of the area that the census calls "yes" lies in a gap. So a few
     of the stars called on silicon may not be. The table does not say which.

**Sources:** [TESS Instrument Handbook
v0.1](https://archive.stsci.edu/files/live/sites/mast/files/home/missions-and-data/active-missions/tess/_documents/TESS_Instrument_Handbook_v0.1.pdf),
sections 4.2 and 8.1; [HEASARC, TESS telescope
information](https://heasarc.gsfc.nasa.gov/docs/tess/telescope_information.html). Both read on
2026-12-24.

**How it was found:** by reading the program for a later plan, on 2026-12-24.
