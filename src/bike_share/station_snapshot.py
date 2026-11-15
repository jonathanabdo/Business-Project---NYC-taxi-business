"""Summarize a complete NYC trip archive. Usage: python station_snapshot.py YYYY-MM archive.zip summary.json
Requires pandas. Exclude the separate JC archive. Feed all CSV parts for this month, or the annual archive containing them.
Station keys are IDs within the given month. Rankings count valid station IDs with names, regardless of missing coordinates.
"""
import sys,re,json,zipfile,collections,tempfile,shutil,os
import pandas as pd
month,archive,out=sys.argv[1:]; key=month.replace('-','')
by={k:{} for k in ('start','end')}
rides=0;users=collections.Counter();types=collections.Counter();seconds=0.;dur_n=0
def process(z):
 global rides,seconds,dur_n
 for item in z.infolist():
  n=item.filename
  if '__MACOSX' in n or key not in n or os.path.basename(n).startswith('.') or n.startswith('JC'):continue
  if n.lower().endswith('.zip'):
   with tempfile.TemporaryFile() as f,z.open(item) as src:
    shutil.copyfileobj(src,f);f.seek(0)
    with zipfile.ZipFile(f) as inner:process(inner)
  if not n.lower().endswith('.csv'):continue
  with z.open(item) as f:
   for d in pd.read_csv(f,dtype=str,chunksize=150000,keep_default_na=False):
    d.rename(columns=lambda a:a.replace(' ','_').lower(),inplace=True)
    def field(*names):
     return next((d[name] for name in names if name in d.columns),pd.Series('',index=d.index))
    starts=field('started_at','starttime','start_time');d=d[starts.str.startswith(month) | starts.str.match(r'0?%d/\d{1,2}/%s'%(int(month[5:]),month[:4]))];rides+=len(d)
    users.update(field('member_casual','usertype','user_type').str.lower().replace({'subscriber':'member','customer':'casual'}).value_counts().to_dict());types.update(field('rideable_type').replace('','unknown').value_counts().to_dict())
    if 'tripduration' in d:du=pd.to_numeric(d['tripduration'],errors='coerce')
    else:du=(pd.to_datetime(field('ended_at','stoptime','stop_time'),format='mixed',errors='coerce')-pd.to_datetime(field('started_at','starttime','start_time'),format='mixed',errors='coerce')).dt.total_seconds()
    du=du[du>0];seconds+=du.sum();dur_n+=du.count()
    for side in by:
     a=pd.DataFrame({'id':field(side+'_station_id'),'name':field(side+'_station_name'),'lat':pd.to_numeric(field(side+'_lat',side+'_station_latitude'),errors='coerce'),'lng':pd.to_numeric(field(side+'_lng',side+'_station_longitude'),errors='coerce')})
     a=a[(a.id!='')&(a.name!='')]
     g=a.groupby('id').agg(name=('name','first'),count=('id','size'),lat=('lat','sum'),lng=('lng','sum'),lc=('lat','count'))
     for sid,na,count,lat,lng,lc in g.itertuples():
      v=by[side].setdefault(sid,[na,0,0.,0.,0]);v[1]+=count;v[2]+=lat;v[3]+=lng;v[4]+=lc
with zipfile.ZipFile(archive) as z:process(z)
assert rides
res={'rides':rides,'month':month,'members':dict(users),'types':dict(types),'meanMinutes':round(seconds/60/dur_n,1) if dur_n else None}
for side,rows in by.items():
 res[side+'Located']=sum(x[1] for x in rows.values());res[side]=[dict(name=v[0],count=v[1],lat=round(v[2]/v[4],5) if v[4] else None,lng=round(v[3]/v[4],5) if v[4] else None) for sid,v in sorted(rows.items(),key=lambda kv:(-kv[1][1],kv[0]))[:5]]
open(out,'w').write(json.dumps(res,indent=2));print(month,rides,res['start'][0],flush=True)
