import numpy as np, random
from collections import Counter
from itertools import combinations
X=np.arange(256,dtype=np.int32); XX=X[:,None]^X[None,:]
par=np.array([i.bit_count()%2 for i in range(256)],dtype=np.int32)
H=1-2*par[X[:,None]&X[None,:]]
def mul(a,b):
    r=0
    for _ in range(8):
        if b&1:r^=a
        a<<=1
        if a&256:a^=0x11d
        b>>=1
    return r
MUL=np.array([[mul(i,j) for j in range(256)] for i in range(256)],dtype=np.int32)
INV=np.zeros(256,dtype=np.int32)
for i in range(1,256): INV[i]=np.flatnonzero(MUL[i]==1)[0]
def fast(s):
    d=np.bincount((X[:,None]*256+(s[None,:]^s[XX])).ravel(),minlength=65536).reshape(256,256)
    w=H[s,:].copy()
    for step in (1,2,4,8,16,32,64,128):
        t=w.reshape(-1,2,step,256);a=t[:,0].copy();b=t[:,1].copy();t[:,0]=a+b;t[:,1]=a-b
    return int(d[1:].max()),int(128-np.abs(w[:,1:]).max()//2)
def full(s):
    assert len(set(s))==256
    du,nl=fast(s); inv=np.argsort(s); bct=np.empty((255,255),dtype=np.int32)
    for b in range(1,256):
        t=inv[s^b]; bct[:,b-1]=np.count_nonzero((t[None,:]^t[XX[1:]])==X[1:,None],axis=1)
    anf=par[s[:,None]&X[None,1:]].copy()
    for i in range(8):
        z=X[(X&(1<<i))!=0]; anf[z]^=anf[z^(1<<i)]
    degrees=np.max(np.where(anf,np.array([i.bit_count() for i in range(256)])[:,None],0),axis=0)
    sac=np.array([np.mean(((s^s[X^(1<<i)])>>j)&1) for i in range(8) for j in range(8)])
    return dict(du=du,nl=nl,bu=int(bct.max()),degree_min=int(degrees.min()),degree_max=int(degrees.max()),fixed=int(np.sum(s==X)),opposite=int(np.sum(s==(X^255))),sac_min=float(sac.min()),sac_mean=float(sac.mean()),sac_max=float(sac.max()))
def feistel(seed):
    rng=random.Random(seed); l=X>>4;r=X&15
    for _ in range(6):
        f=list(range(16));rng.shuffle(f);l,r=r,l^np.array(f)[r]
    return (l<<4)|r
def matrix(n,seed):
    rng=random.Random(seed); a=rng.sample(range(256),2*n); x,y=a[:n],a[n:]; return x,y,INV[np.array(x)[:,None]^np.array(y)[None,:]]
def mm(a,b):
    return np.bitwise_xor.reduce(MUL[a[:,:,None],b[None,:,:]],axis=1)
def matinv(a):
    n=len(a); z=np.concatenate([a.copy(),np.eye(n,dtype=np.int32)],axis=1)
    for i in range(n):
        candidates=np.flatnonzero(z[i:,i]);
        if not len(candidates): raise ValueError('singular')
        p=i+candidates[0];z[[i,p]]=z[[p,i]];z[i]=MUL[z[i],INV[z[i,i]]]
        for j in range(n):
            if j!=i:z[j]^=MUL[z[i],z[j,i]]
    return z[:,n:]
def main():
    baseline=INV.copy();baseline[[6,7]]=baseline[[7,6]];baseline^=3
    print('baseline',full(baseline),flush=True)
    scores=[]
    for seed in range(512):
        s=feistel(seed);du,nl=fast(s);scores.append((du,-nl,seed))
    scores.sort();print('search counts',Counter((d,-n) for d,n,_ in scores),flush=True); print('top',scores[:10],flush=True)
    d,n,seed=scores[0];s=feistel(seed)
    mask=next((m for m in range(256) if not np.any((s^m)==X) and not np.any((s^m)==(X^255))),None)
    if mask is not None:s=s^mask
    print('feistel',seed,mask,full(s),flush=True)
    m=next(m for m in range(256) if not np.any((INV^m)==X) and not np.any((INV^m)==(X^255)))
    print('inverse reference',m,full(INV^m),flush=True)
    matrices=[]
    for n,seed in [(8,1024),(16,2048)]:
        x,y,a=matrix(n,seed); iv=matinv(a);assert np.array_equal(mm(a,iv),np.eye(n,dtype=np.int32)); assert np.array_equal(mm(iv,a),np.eye(n,dtype=np.int32));print('matrix',n,'x',x,'y',y,'first col',a[:,0].tolist(),flush=True);print('matrix hex', [' '.join(f'{v:02X}' for v in row) for row in a],flush=True)
        matrices.append((a,iv))
    a=matrices[0][0]; count=0
    for k in range(1,9):
        for rows in combinations(range(8),k):
            for cols in combinations(range(8),k):
                matinv(a[np.ix_(rows,cols)]);count+=1
    print('8x8 nonzero minors',count,flush=True)
    a,ai=matrices[0];b,bi=matrices[1];z=np.zeros((8,16),dtype=np.int32);z[0,0]=1;out=mm(mm(a,z),b.T);assert np.count_nonzero(out)==128; assert np.array_equal(mm(mm(ai,out),bi.T),z);print('1024-bit single-byte diffusion output nonzero',np.count_nonzero(out),'first row',out[0].tolist(),flush=True)
    rng=np.random.default_rng(1024)
    for _ in range(100):
        z=rng.integers(0,256,size=(8,16),dtype=np.int32);assert np.array_equal(mm(mm(ai,mm(mm(a,z),b.T)),bi.T),z)
    print('100 full-state round trips pass',flush=True)
    u=np.zeros((8,16),dtype=np.int32);u[0,0]=1
    x=mm(u,bi.T);y=mm(a,u)
    assert np.array_equal(mm(mm(a,x),b.T),y)
    bound=min(r*(17-t)+t*(9-r) for r in range(1,9) for t in range(1,17))
    assert bound==np.count_nonzero(x)+np.count_nonzero(y)==24
    print('Full-state byte branch number: 24; witness weights:',np.count_nonzero(x),np.count_nonzero(y),flush=True)
if __name__=='__main__':main()