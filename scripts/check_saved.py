"""Offline saved-science/projection audit; does not reacquire data or simulate hardware."""
from pathlib import Path
import hashlib,json
import numpy as np
R=Path(__file__).resolve().parents[1]
def read(n):return json.loads((R/n).read_text())
seals=read('SCIENTIFIC_SEALS.json')['files']
for n,h in seals.items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
cases=read('results/cases.json');expected={c['id']:c for c in cases};count=0
for scene in read('cohort.json')['scenes']:
 key=scene['id'];z=np.load(R/'results'/f'{key}.npz');b=read('site/data/'+key+'.json');assert b['field']==z['field'].tolist();assert len(b['cases'])==128
 for i,c in enumerate(b['cases']):
  assert {k:v for k,v in c.items() if k not in ['paths','decisions','gains']}==expected[c['id']]
  assert c['gains']==z['gains'][i].tolist()
  for a in ['raw','interval']:
   assert c['paths'][a]==z[a+'_path'][i].tolist();assert c['decisions'][a]==z[a+'_decisions'][i].tolist()
  assert c['arms']['normalized']==c['arms']['interval'];count+=1
summary=read('results/summary.json');assert read('site/data/summary.json')['analysis']==summary
for g in [0,.02,.05,.1]:
 rows=[c for c in cases if c['gain']==g];s=summary['all_gain_settings'][str(g)]
 assert len(rows)==s['cases']==512
 for a in ['raw','interval','normalized','corrected']:
  for metric in ['terminal','moves','travel_deg','exhausted']:
   assert abs(float(np.mean([c['arms'][a][metric] for c in rows]))-s['arms'][a][metric])<1e-12
 d=[c['arms']['interval']['terminal']-c['arms']['raw']['terminal'] for c in rows];assert abs(np.mean(d)*100-s['interval_minus_raw_pp'])<1e-12
 assert sum(x>1e-10 for x in d)==s['gains'];assert sum(x< -1e-10 for x in d)==s['losses']
 scene_means=np.array([np.mean([c['arms']['interval']['terminal']-c['arms']['raw']['terminal'] for c in rows if c['scene']==scene['id']]) for scene in read('cohort.json')['scenes']])
 draws=np.random.default_rng(20261217).integers(0,16,(10000,16));ci=np.quantile(scene_means[draws].mean(1),[.025,.975])*100;assert np.max(abs(ci-np.array(s['scene_bootstrap_ci95_pp'])))<1e-12
for n,h in read('site/data/hashes.json').items():assert hashlib.sha256((R/'site/data'/n).read_bytes()).hexdigest()==h,n
assert count==2048 and read('results/independent-check.json')['status']=='pass'
print(json.dumps({'passed':True,'protected_scientific_files':len(seals),'cases':count,'bootstrap_settings':4,'scope':'Saved records, all projected paths/decisions/means and independent bootstrap recomputation; not fresh source collection.'}))
