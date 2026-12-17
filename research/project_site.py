from pathlib import Path
import json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1];out=R/'site/data';out.mkdir(parents=True,exist_ok=True)
cases=json.loads((R/'results/cases.json').read_text());cohort=json.loads((R/'cohort.json').read_text())
for scene in cohort['scenes']:
 key=scene['id'];z=np.load(R/'results'/f'{key}.npz');group=[c for c in cases if c['scene']==key];rows=[]
 for i,c in enumerate(group):
  rows.append({**c,'gains':z['gains'][i].tolist(),'paths':{a:z[a+'_path'][i].tolist() for a in ['raw','interval']},'decisions':{a:z[a+'_decisions'][i].tolist() for a in ['raw','interval']}})
 payload={'scene':scene,'field':z['field'].tolist(),'cases':rows}
 (out/f'{key}.json').write_text(json.dumps(payload,separators=(',',':'))+'\n')
summary=json.loads((R/'results/summary.json').read_text());(out/'summary.json').write_text(json.dumps({'cohort':cohort['scenes'],'analysis':summary},separators=(',',':'))+'\n')
(out/'hashes.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('*.json')) if p.name!='hashes.json'},indent=2)+'\n')
print('Projected',len(cases),'cases across16scenes')
