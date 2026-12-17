"""Independent saved-result audit; does not import the simulation implementation."""
import hashlib,json,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def lookup(field,v):
    shape=v.shape[:-1];v=v.reshape(-1,3)
    t=np.arccos(np.maximum(-1,np.minimum(1,v[:,2])))*90/np.pi
    p=np.mod(np.arctan2(v[:,1],v[:,0])*90/np.pi,180)
    a=np.minimum(t.astype(int),89);b=p.astype(int)%180
    fy=t-a;fx=p-np.floor(p)
    return ((field[a,b]*(1-fx)+field[a,(b+1)%180]*fx)*(1-fy)+(field[a+1,b]*(1-fx)+field[a+1,(b+1)%180]*fx)*fy).reshape(shape)

def turn(v,d):
    phi=math.atan2(v[1],v[0]);theta=math.acos(max(-1,min(1,v[2])))
    a=np.array([math.cos(theta)*math.cos(phi),math.cos(theta)*math.sin(phi),-math.sin(theta)])
    b=np.array([-math.sin(phi),math.cos(phi),0.])
    def rot(x,axis,angle):
        angle=math.radians(2*int(angle));return x*math.cos(angle)+np.cross(axis,x)*math.sin(angle)+axis*float(axis@x)*(1-math.cos(angle))
    x=rot(rot(v,b,d[0]),-a,d[1]);return x/np.linalg.norm(x)

def audit():
    cases=json.loads((ROOT/'results/cases.json').read_text());lookup_cases={c['id']:c for c in cases}
    acquisitions=json.loads((ROOT/'sources/hdr-acquisition.json').read_text())
    max_field=0.;transitions=0;scalar=0
    for source in acquisitions:
        key=source['id'];assert hashlib.sha256((ROOT/'sources/hdr'/f'{key}.hdr').read_bytes()).hexdigest()==source['sha256']
        z=np.load(ROOT/'results'/f'{key}.npz');field=z['field'];scale=float(z['scale']);rad=z['radiance']
        indices=sorted(range(91*180),key=lambda i:hashlib.sha256(f'{key}:{i}'.encode()).digest())[:32]
        for index in indices:
            row,col=divmod(index,180);theta=math.radians(row*2);phi=math.radians(col*2)
            n=[math.sin(theta)*math.cos(phi),math.sin(theta)*math.sin(phi),math.cos(theta)]
            total=0.
            for y in range(32):
                t=(y+.5)*math.pi/32;st=math.sin(t);ct=math.cos(t);w=st*math.pi/32*2*math.pi/64
                for x in range(64):
                    p=(x+.5)*2*math.pi/64
                    total+=float(rad[y,x])*max(n[0]*st*math.cos(p)+n[1]*st*math.sin(p)+n[2]*ct,0)*w
            err=abs(total/scale-field[row,col]);max_field=max(max_field,err);assert err<2e-12
        assert np.array_equal(z['normalized_path'],z['interval_path'])
        assert np.array_equal(z['normalized_decisions'],z['interval_decisions'])
        g=z['g'];gains=z['gains']
        for arm in ['raw','normalized','interval','corrected']:
            path=z[arm+'_path'];dirs=z[arm+'_decisions'];assert path.shape==(128,161,3)
            assert np.max(abs(np.linalg.norm(path,axis=2)-1))<2e-12
            v=path[:,:-1,:];phi=np.arctan2(v[:,:,1],v[:,:,0]);theta=np.arccos(np.clip(v[:,:,2],-1,1))
            a=np.stack([np.cos(theta)*np.cos(phi),np.cos(theta)*np.sin(phi),-np.sin(theta)],-1)
            b=np.stack([-np.sin(phi),np.cos(phi),np.zeros_like(phi)],-1)
            sensors=np.stack([v+a,v-a,v+b,v-b],2)/np.sqrt(2)
            truth=lookup(field,sensors);p=truth*gains[:,None,:]
            if arm=='corrected':p=p/gains[:,None,:]
            diff=p[:,:,[0,2]]-p[:,:,[1,3]]
            d=np.sign(diff).astype(int)
            if arm in ['normalized','interval']:
                d[np.abs(diff)<=g[:,None,None]*(p[:,:,[0,2]]+p[:,:,[1,3]])+1e-12]=0
            terminated=np.maximum.accumulate(np.all(d==0,axis=2),axis=1)
            d[terminated]=0
            assert np.array_equal(d,dirs)
            assert np.array_equal(np.sum(np.any(dirs!=0,axis=2),axis=1),z[arm+'_moves'])
            assert np.max(abs(lookup(field,path[:,-1,:])-z[arm+'_terminal']))<1e-12
            # Independent scalar Rodrigues replay on one hash-selected primary case per scene.
            options=np.where(g==.05)[0];i=min(options,key=lambda j:hashlib.sha256(f'{key}:replay:{j}'.encode()).digest())
            for step in range(160):
                expected=turn(path[i,step],dirs[i,step]);assert np.max(abs(expected-path[i,step+1]))<2e-12;scalar+=1
            # Verify every remaining saved rotation with closed-form matrix-free geometry.
            alpha=np.deg2rad(2*dirs[:,:,0]);beta=np.deg2rad(2*dirs[:,:,1])
            n1=v*np.cos(alpha)[:,:,None]+a*np.sin(alpha)[:,:,None]
            axis=-a;n2=n1*np.cos(beta)[:,:,None]+np.cross(axis,n1)*np.sin(beta)[:,:,None]+axis*np.sum(axis*n1,axis=2)[:,:,None]*(1-np.cos(beta))[:,:,None]
            n2/=np.linalg.norm(n2,axis=2)[:,:,None];assert np.max(abs(n2-path[:,1:,:]))<2e-12;transitions+=dirs.shape[0]*dirs.shape[1]
        for i in range(128):
            gain=float(g[i]);p=(i//8)%4;j=i%8;c=lookup_cases[f'{key}-g{int(gain*100):02}-p{p}-s{j}']
            for arm in c['arms']:
                for k in ['terminal','moves','travel_deg','exhausted']:
                    assert abs(float(c['arms'][arm][k])-float(z[arm+'_'+k][i]))<1e-12
    proof={'status':'pass','cases':len(cases),'scenes':len(acquisitions),'field_nodes':len(acquisitions)*32,'max_independent_field_error':max_field,'all_saved_transitions':transitions,'scalar_replay_transitions':scalar,'normalized_interval_equal':True,'limits':'Checks the frozen numerical model, not physical sensor or PV fidelity.'}
    (ROOT/'results/independent-check.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))
if __name__=='__main__':audit()
