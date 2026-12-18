"""Reconstruct Falcon 9 launch data using the course's archived API and lookup JSON files."""
from pathlib import Path
import json
import pandas as pd
P=Path(__file__).parent
read=lambda name:json.loads((P/name).read_text())
rocket,payload,site,core=[read(n+'.json') for n in ['rockets','payloads','launchpads','cores']]
raw=pd.json_normalize(read('API_call_spacex_api.json'))
print('First static fire date:',raw.static_fire_date_utc.iloc[0])
rows=[]
for r in raw.to_dict('records'):
 if len(r['cores'])!=1 or len(r['payloads'])!=1:continue
 if pd.Timestamp(r['date_utc']).date()>pd.Timestamp('2020-11-13').date():continue
 version=rocket[r['rocket']]['name']
 if version!='Falcon 9':continue
 c=r['cores'][0]; p=payload[r['payloads'][0]];s=site[r['launchpad']]; k=core.get(c['core'],{})
 rows.append({'FlightNumber':len(rows)+1,'Date':pd.Timestamp(r['date_utc']).date(),'BoosterVersion':version,
  'PayloadMass':p['mass_kg'],'Orbit':p['orbit'],'LaunchSite':s['name'],
  'Outcome':str(c['landing_success'])+' '+str(c['landing_type']),'Flights':c['flight'],
  'GridFins':c['gridfins'],'Reused':c['reused'],'Legs':c['legs'],'LandingPad':c['landpad'],
  'Block':k.get('block'),'ReusedCount':k.get('reuse_count'),'Serial':k.get('serial'),
  'Longitude':s['longitude'],'Latitude':s['latitude']})
df=pd.DataFrame(rows)
print('Falcon 9 records:',len(df),'Missing payload before imputation:',df.PayloadMass.isna().sum(),'Missing landing pads:',df.LandingPad.isna().sum())
df.PayloadMass=df.PayloadMass.fillna(df.PayloadMass.mean())
df.to_csv(P/'reconstructed_part_1.csv',index=False)
# A successful first-stage recovery is True ASDS, True RTLS, or True Ocean in the course label definition.
df['Class']=df.Outcome.str.startswith('True').astype(int)
print('Launches per site:\n',df.LaunchSite.value_counts())
print('Orbit counts:\n',df.Orbit.value_counts())
print('Landing outcomes:\n',df.Outcome.value_counts())
print('Success rate:',df.Class.mean())
df.to_csv(P/'reconstructed_part_2.csv',index=False)
