import numpy as np
from model import pixel_rays,tabulate,sample,decisions,rotate
r,w=pixel_rays();assert abs(w.sum()-4*np.pi)<.006
uniform=tabulate(np.ones((32,64)));assert np.max(abs(uniform-np.pi))<.006
north=np.array([[0.,0.,1.]]);assert abs(sample(uniform,north)[0]-np.pi)<.006
field=np.tile(np.arange(91)[:,None],(1,180));assert np.allclose(sample(field,np.array([[1.,0,0],[-1.,0,0]])),45)
g=np.repeat([0,.02,.05,.1],1000);rng=np.random.default_rng(917);p=rng.uniform(0,1,(len(g),4));gain=np.ones_like(p)
assert np.array_equal(decisions(p,g,'normalized',gain),decisions(p,g,'interval',gain))
true=rng.uniform(0,1,(len(g),4));gain=1+rng.uniform(-1,1,true.shape)*g[:,None]
d=decisions(true*gain,g,'interval',gain);truth=np.sign(true[:,[0,2]]-true[:,[1,3]])
assert np.all((d==0)|(d==truth))
n=rotate(np.repeat(north,4,axis=0),np.array([[1,0],[-1,0],[0,1],[0,-1]]));assert np.allclose(np.linalg.norm(n,axis=1),1);assert np.allclose(n[:,2],np.cos(np.deg2rad(2)))
print('PASS: uniform cosine integral, periodic field sampling, 4000 bound identities, bounded signs, unit rotations')
