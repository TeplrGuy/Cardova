"""Escape rate per lens from a CSV of findings: id,lens,severity,found_locally(yes/no)."""
import collections
import csv
import sys

with open(sys.argv[1], encoding="utf-8", newline="") as source:
    rows = list(csv.DictReader(source))
by = collections.defaultdict(lambda: [0, 0])
for r in rows:
    k = (r["lens"], r["severity"]); by[k][0] += 1
    if r["found_locally"].strip().lower() != "yes": by[k][1] += 1
print(f"{'lens':22} {'sev':8} {'total':>5} {'escaped':>7} {'rate':>6}")
for (lens, sev), (t, e) in sorted(by.items()):
    print(f"{lens:22} {sev:8} {t:5} {e:7} {e/t:6.0%}")
tot = sum(t for t, _ in by.values()); esc = sum(e for _, e in by.values())
hi = [(t, e) for (l, s), (t, e) in by.items() if s == "High"]
print(f"{'ALL':22} {'':8} {tot:5} {esc:7} {esc/tot:6.0%}")
if hi: print(f"{'High severity only':22} {'':8} {sum(t for t,_ in hi):5} {sum(e for _,e in hi):7} {sum(e for _,e in hi)/sum(t for t,_ in hi):6.0%}")
