#!/usr/bin/env python3
"""Compare rerun Integration outputs to approved reference CSVs by parsed row order."""
from pathlib import Path
import csv,itertools,sys
ROOT=Path(__file__).resolve().parents[1]
REFERENCE=ROOT/'02_Approved_Reference_Tables'
GENERATED=ROOT/'01_Runnable_Workspace'/'Integration'
errors=[]
files=sorted(REFERENCE.glob('*.csv'))
for reference in files:
    generated=GENERATED/reference.name
    if not generated.is_file():
        errors.append(f'MISSING: {generated.name}')
        continue
    with reference.open('r',encoding='utf-8-sig',newline='') as ra, generated.open('r',encoding='utf-8-sig',newline='') as rb:
        aa,bb=csv.reader(ra),csv.reader(rb)
        for n,(a,b) in enumerate(itertools.zip_longest(aa,bb), start=1):
            if a != b:
                errors.append(f'MISMATCH: {reference.name} row {n}')
                break
        else:
            print('PASS',reference.name)
if errors:
    for e in errors: print(e,file=sys.stderr)
    sys.exit(1)
print(f'PASS: all {len(files)} generated CSVs match approved table contents (including header/order).')
