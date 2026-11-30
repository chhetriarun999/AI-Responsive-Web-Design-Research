"""Aggregate archived check records, not independent AI trials."""
import csv
from collections import defaultdict
from pathlib import Path
root=Path(__file__).resolve().parent
summary=defaultdict(lambda:[0,0,0,0,0])
for r in csv.DictReader((root/'results/summary.csv').open()):
    a=summary[r['condition']]
    for i,k in enumerate(['known_defects','detected','repaired','checks_passed','checks_total']): a[i]+=int(r[k])
for k,a in summary.items(): print(k,dict(zip(['known','detected','repaired','passed','total'],a)))
checks=defaultdict(lambda:[0,0])
for r in csv.DictReader((root/'results/all-checks.csv').open()):
    a=checks[(r['case'],r['condition'])];a[0]+=r['passed'].lower()=='true';a[1]+=1
for k,a in sorted(checks.items()):print(*k,f'{a[0]}/{a[1]}')
for c in summary:
    a=[v for (case,cond),v in checks.items() if cond==c]
    assert sum(v[0] for v in a)==summary[c][3] and sum(v[1] for v in a)==summary[c][4]
