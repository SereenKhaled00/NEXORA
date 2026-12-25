#!/usr/bin/env python3
"""Compare approved ONET CSVs with generated CSVs, preserving row order."""
import argparse, csv, itertools
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference', required=True, type=Path)
    p.add_argument('--generated', required=True, type=Path)
    args=p.parse_args()
    refs=sorted(args.reference.glob('*.csv'))
    if not refs or not args.generated.is_dir():
        p.error('Reference CSVs and generated directory are required')
    errors=[]
    for ref in refs:
        gen=args.generated/ref.name
        if not gen.is_file():
            errors.append(f'MISSING: {ref.name}'); continue
        with ref.open(encoding='utf-8-sig',newline='') as a, gen.open(encoding='utf-8-sig',newline='') as b:
            for i,(x,y) in enumerate(itertools.zip_longest(csv.reader(a),csv.reader(b)),1):
                if x!=y:
                    errors.append(f'MISMATCH: {ref.name} row {i}'); break
            else: print('PASS',ref.name)
    for e in errors: print(e)
    print(f'{len(refs)-len(errors)}/{len(refs)} CSV comparisons passed')
    return int(bool(errors))
if __name__=='__main__': raise SystemExit(main())
