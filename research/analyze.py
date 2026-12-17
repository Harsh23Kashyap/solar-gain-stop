"""Registered scene-weighted paired summary; all gain settings retained."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
cases=json.loads((ROOT/'results/cases.json').read_text());scenes=list(dict.fromkeys(c['scene'] for c in cases))
summary={}
for g in [0,.02,.05,.1]:
    group=[c for c in cases if c['gain']==g]
    paired=np.array([np.mean([c['arms']['interval']['terminal']-c['arms']['raw']['terminal'] for c in group if c['scene']==s]) for s in scenes])
    rng=np.random.default_rng(20261217);boot=paired[rng.integers(0,16,(10000,16))].mean(1)
    deltas=[c['arms']['interval']['terminal']-c['arms']['raw']['terminal'] for c in group]
    summary[str(g)]={'cases':len(group),'interval_minus_raw_pp':float(paired.mean()*100),'scene_bootstrap_ci95_pp':(np.quantile(boot,[.025,.975])*100).tolist(),'gains':sum(x>1e-10 for x in deltas),'ties':sum(abs(x)<=1e-10 for x in deltas),'losses':sum(x< -1e-10 for x in deltas),'arms':{a:{k:float(np.mean([c['arms'][a][k] for c in group])) for k in ['terminal','moves','travel_deg','exhausted']} for a in ['raw','normalized','interval','corrected']},'fixed_up':float(np.mean([c['fixed_up'] for c in group])),'scenes':[{'scene':s,'delta_pp':float(v*100)} for s,v in zip(scenes,paired)]}
primary=[c for c in cases if c['gain']==.05]
output={'primary_gain':.05,'primary':summary['0.05'],'all_gain_settings':summary,'worst_primary_losses':sorted(primary,key=lambda c:c['arms']['interval']['terminal']-c['arms']['raw']['terminal'])[:5],'normalized_interval_exact_equality':all(c['arms']['interval']==c['arms']['normalized'] for c in cases),'limits':'External selected16scene numerical diagnostic; terminal relative irradiance and angular travel only, not UrbanSky reproduction, net energy or hardware validation.'}
(ROOT/'results/summary.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps({g:{k:v for k,v in s.items() if k!='scenes'} for g,s in summary.items()},indent=2))
