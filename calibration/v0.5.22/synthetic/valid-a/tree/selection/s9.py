"""Synthetic search step: writes the C3 summaries and one CSV (stop (b2) only)."""

import json
import os

SYSTEMS = 244
os.makedirs("out", exist_ok=True)
with open("out/s9_summary.json", "w") as f:
    json.dump({"systems": SYSTEMS, "members": 501}, f, indent=1)
with open("out/s4_summary.json", "w") as f:
    json.dump({"elbadry/dedup": {"by_bodies": {"4": 209, "5": 33, "6": 1, "7": 1}}}, f, indent=1)
with open("out/t1.csv", "w") as f:
    f.write("id,val\n1,0.1234567\n2,3.5\n")
print("systems", SYSTEMS)
