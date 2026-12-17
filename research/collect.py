"""First scored collection. Refuses to overwrite any existing result folder."""
from pathlib import Path
import hashlib,json,os,time
import numpy as np
import cv2
from model import ARMS,PATTERNS,initial,tabulate,run
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    out=ROOT/'results';out.mkdir(exist_ok=False)
    start=time.time();cohort=json.loads((ROOT/'cohort.json').read_text())['scenes'];records=[]
    configs=[(g,p,j) for g in [0,.02,.05,.1] for p in range(4) for j in range(8)]
    g=np.array([x[0] for x in configs]);gains=1+g[:,None]*PATTERNS[[x[1] for x in configs]]
    starts=initial()[[x[2] for x in configs]]
    for scene in cohort:
        key=scene['id'];img=cv2.imread(str(ROOT/'sources/hdr'/f'{key}.hdr'),cv2.IMREAD_UNCHANGED)
        assert img is not None and img.shape==(512,1024,3) and np.all(np.isfinite(img)) and np.min(img)>=0
        radiance=img.astype(np.float64).sum(2).reshape(32,16,64,16).mean((1,3))
        field=tabulate(radiance);scale=field.max();assert scale>0;field/=scale
        outputs={arm:run(field,starts,g,gains,arm) for arm in ARMS}
        assert np.array_equal(outputs['normalized']['decisions'],outputs['interval']['decisions'])
        assert np.array_equal(outputs['normalized']['path'],outputs['interval']['path'])
        arrays={'radiance':radiance,'field':field,'scale':np.array(scale),'starts':starts,'g':g,'gains':gains}
        for arm,v in outputs.items():arrays.update({arm+'_'+k:a for k,a in v.items()})
        np.savez_compressed(out/f'{key}.npz',**arrays)
        for i,(gain,p,j) in enumerate(configs):
            records.append({'id':f'{key}-g{int(gain*100):02}-p{p}-s{j}','scene':key,'stratum':scene['stratum'],'gain':gain,'pattern':p,'start':j,'fixed_up':float(field[0,0]),'arms':{a:{'terminal':float(v['terminal'][i]),'moves':int(v['moves'][i]),'travel_deg':float(v['travel_deg'][i]),'exhausted':bool(v['exhausted'][i])} for a,v in outputs.items()}})
        print(key,'complete',len(records),flush=True)
    (out/'cases.json').write_text(json.dumps(records,separators=(',',':'))+'\n')
    (out/'execution.json').write_text(json.dumps({'elapsed_seconds':time.time()-start,'scenes':len(cohort),'cases':len(records),'numpy':np.__version__,'opencv':cv2.__version__,'device':'CPU','collection':'first'},indent=2)+'\n')
    print('COMPLETE',len(records),flush=True)
