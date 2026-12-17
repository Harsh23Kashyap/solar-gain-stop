"""Independent cosine integration and four-detector controller (paper Eq2/4)."""
import numpy as np

STEP = np.deg2rad(2)
ARMS = ['raw', 'normalized', 'interval', 'corrected']
PATTERNS = np.array([[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1],[-1,1,1,-1]])

def pixel_rays(height=32, width=64):
    theta, phi = np.meshgrid((np.arange(height)+.5)*np.pi/height, (np.arange(width)+.5)*2*np.pi/width, indexing='ij')
    return np.stack([np.sin(theta)*np.cos(phi), np.sin(theta)*np.sin(phi), np.cos(theta)], -1).reshape(-1,3), (np.sin(theta)*np.pi/height*2*np.pi/width).ravel()

def normals(theta, phi):
    return np.stack([np.sin(theta)*np.cos(phi), np.sin(theta)*np.sin(phi), np.cos(theta)], -1)

def tabulate(radiance):
    rays, weights = pixel_rays()
    theta, phi = np.meshgrid(np.deg2rad(np.arange(0,181,2)), np.deg2rad(np.arange(0,360,2)), indexing='ij')
    grid = normals(theta, phi).reshape(-1,3)
    out = np.empty(len(grid))
    values = radiance.ravel()*weights
    for start in range(0,len(grid),256):
        out[start:start+256] = np.maximum(grid[start:start+256] @ rays.T,0) @ values
    return out.reshape(91,180)

def sample(field, n):
    polar = np.rad2deg(np.arccos(np.clip(n[:,2],-1,1)))/2
    azimuth = np.mod(np.rad2deg(np.arctan2(n[:,1],n[:,0])),360)/2
    row = np.minimum(np.floor(polar).astype(int),89)
    col = np.floor(azimuth).astype(int)%180
    y, x = polar-row, azimuth-np.floor(azimuth)
    return (1-y)*((1-x)*field[row,col]+x*field[row,(col+1)%180]) + y*((1-x)*field[row+1,col]+x*field[row+1,(col+1)%180])

def frame(n):
    phi = np.arctan2(n[:,1],n[:,0])
    theta = np.arccos(np.clip(n[:,2],-1,1))
    a = np.stack([np.cos(theta)*np.cos(phi),np.cos(theta)*np.sin(phi),-np.sin(theta)],-1)
    b = np.stack([-np.sin(phi),np.cos(phi),np.zeros(len(n))],-1)
    return a,b

def readings(field,n):
    a,b = frame(n)
    detectors = np.stack([(n+a)/np.sqrt(2),(n-a)/np.sqrt(2),(n+b)/np.sqrt(2),(n-b)/np.sqrt(2)],1)
    return sample(field,detectors.reshape(-1,3)).reshape(-1,4)

def decisions(p,g,arm,gains):
    if arm=='corrected': p=p/gains
    d=p[:,[0,2]]-p[:,[1,3]]
    if arm in ('raw','corrected'):return np.sign(d).astype(int)
    if arm=='normalized':
        bound=g[:,None]*(p[:,[0,2]]+p[:,[1,3]])+1e-12
        return np.where(np.abs(d)>bound,np.sign(d),0).astype(int)
    lo=p/(1+g[:,None]);hi=p/(1-g[:,None])
    scale=1-g[:,None]**2
    positive=(lo[:,[0,2]]-hi[:,[1,3]])*scale>1e-12
    negative=(lo[:,[1,3]]-hi[:,[0,2]])*scale>1e-12
    return positive.astype(int)-negative.astype(int)

def rotate(n,d):
    a,b=frame(n)
    alpha,beta=STEP*d[:,0],STEP*d[:,1]
    n1=np.cos(alpha)[:,None]*n+np.sin(alpha)[:,None]*a
    axis=-a
    n2=n1*np.cos(beta)[:,None]+np.cross(axis,n1)*np.sin(beta)[:,None]+axis*np.sum(axis*n1,axis=1)[:,None]*(1-np.cos(beta))[:,None]
    return n2/np.linalg.norm(n2,axis=1)[:,None]

def initial():
    j=np.arange(8);z=(j+.5)/8
    phi=j*np.pi*(3-np.sqrt(5))
    return np.stack([np.sqrt(1-z*z)*np.cos(phi),np.sqrt(1-z*z)*np.sin(phi),z],1)

def run(field,n,g,gains,arm):
    n=n.copy();active=np.ones(len(n),bool)
    path=[n.copy()];directions=[];moves=np.zeros(len(n),int);travel=np.zeros(len(n));stopped=np.zeros(len(n),bool)
    for _ in range(160):
        p=readings(field,n)*gains
        d=decisions(p,g,arm,gains)
        d[~active]=0
        idle=np.all(d==0,axis=1);stopped|=active&idle;active&=~idle
        nxt=rotate(n,d)
        travel+=np.arccos(np.clip(np.sum(n*nxt,axis=1),-1,1))
        moves+=np.any(d!=0,axis=1)
        directions.append(d);n=nxt;path.append(n.copy())
    return dict(path=np.stack(path,1),decisions=np.stack(directions,1),moves=moves,travel_deg=np.rad2deg(travel),exhausted=active,terminal=sample(field,n))
