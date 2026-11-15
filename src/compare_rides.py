"""Reproduce the slide numbers. Run from the repo root: python src/compare_rides.py"""
import csv, statistics
from pathlib import Path
rows=list(csv.DictReader((Path(__file__).resolve().parents[1]/'docs/bike-taxi-months.csv').open()))
pairs={r['month']:(int(r['nyc_bike_rides']),int(r['eligible_green_taxi_trips'])) for r in rows}
def common(a,b):
    months=[m for m in range(1,13) if all(f'{y}-{m:02}' in pairs for y in [a,b])]
    return {y:tuple(sum(pairs[f'{y}-{m:02}'][k] for m in months) for k in (0,1)) for y in [a,b]}
changes=[]
for m,v in sorted(pairs.items()):
    prev=pairs.get(f'{int(m[:4])-1}{m[4:]}')
    if prev:changes.append(tuple(n-p for n,p in zip(v,prev)))
for a,b in [(2020,2026),(2025,2026)]:print('Matched period totals (bikes, eligible green taxis):',common(a,b))
for name,data in [('Monthly counts',list(pairs.values())),('Changes from the same month last year',changes)]:
    print(name,'n=',len(data),'Pearson r=',round(statistics.correlation(*zip(*data)),4))
