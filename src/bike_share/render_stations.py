"""Build offline station maps from summaries; need monthly JSON created by station_snapshot.py.
Usage: python render_stations.py [output.html] (run in this repository's bike_work directory).
"""
import sys,json
from pathlib import Path
root=Path(__file__).resolve().parent
land=json.loads((root/'borough-shore.json').read_text()); data={p.stem:json.loads(p.read_text()) for p in sorted((root/'station_months').glob('*.json'))}
assert data and all(len(d[s])==5 and all(-75<r['lng']<-73 and 40<r['lat']<42 for r in d[s]) for d in data.values() for s in ('start','end'))
src=(root/'stations-template.html').read_text()
out=Path(sys.argv[1]) if len(sys.argv)>1 else root.parents[1]/'docs/bike-stations.html'
out.write_text(src.replace('__LAND__',json.dumps(land,separators=(',',':'))).replace('__DATA__',json.dumps(data,separators=(',',':')).replace('<','\\u003c')))
print(out, sorted(data))
