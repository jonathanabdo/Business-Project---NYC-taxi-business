"""Refresh the embedded comparison data after editing the 2020-01 to 2026-08 CSV."""
import csv,json,re
from pathlib import Path
docs=Path(__file__).resolve().parents[2]/'docs'
with (docs/'bike-taxi-months.csv').open() as f:rows=list(csv.DictReader(f))
months=[f'{y}-{m:02}' for y in range(2020,2027) for m in range(1,13) if (y,m)<=(2026,8)]
assert [r['month'] for r in rows]==months, 'This release expects the complete 80-month window'
data=[]
for r in rows:
    rec={'m':r['month'],'b':int(r['nyc_bike_rides']),'t':int(r['eligible_green_taxi_trips'])}
    for k,v in [('mem','program_member_rides'),('cas','program_casual_rides'),('sec','program_mean_seconds')]:
        rec[k]=int(r[v]) if r[v] else None
    data.append(rec)
p=docs/'nyc-bike-share.html'
s,n=re.subn(r'<script>const D=\[.*?\];\n',lambda m:'<script>const D='+json.dumps(data,separators=(',',':'))+';\n',p.read_text(),count=1,flags=re.S)
assert n==1
p.write_text(s)
