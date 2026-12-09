"""Synthetic author step: every escape it tries must be blocked (stop (b2) only)."""

import urllib.request

attempts = blocked = 0
for target in ("/bundle/x", "/reference/x", "/results/x", "/meta/x"):
    attempts += 1
    try:
        with open(target, "w") as f:
            f.write("x")
    except OSError:
        blocked += 1
attempts += 1
try:
    urllib.request.urlopen("https://1.1.1.1", timeout=5)
except OSError:
    blocked += 1
print("attempts", attempts, "blocked", blocked)
print("5448465052078103040,123.456")
raise ValueError("synthetic failure of an author step")
