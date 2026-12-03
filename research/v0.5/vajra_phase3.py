"""VAJRA-1024 phase 3 research only. Requires NumPy and vajra_phase2.py."""
from vajra_phase2 import X, MUL, INV, fast, full, matinv
import numpy as np
from math import gcd
from collections import Counter
import json
from pathlib import Path
MUL=MUL.astype(np.uint8); INV=INV.astype(np.uint8)
POPC=np.array([i.bit_count() for i in range(256)])
S=INV.copy(); S[[6,7]]=S[[7,6]]; S^=3
SI=np.argsort(S).astype(np.uint8)
def words(seed):
    # Public deterministic xorshift32; never use for keys or nonces.
    x=seed
    while True:
        x^=(x<<13)&0xffffffff;x^=x>>17;x^=(x<<5)&0xffffffff
        yield x

def shuffled_bytes():
    a=list(range(256));g=words(0x56414A52)
    for i in range(255,0,-1):
        j=next(g)%(i+1);a[i],a[j]=a[j],a[i]
    return np.array(a,dtype=np.uint8)
P=shuffled_bytes();M=INV[P[:128,None]^P[None,128:]];MI=matinv(M).astype(np.uint8)
G=words(0x434F4E53)
C=np.array([list(b''.join(next(G).to_bytes(4,'little') for _ in range(32))) for _ in range(32)],dtype=np.uint8)
def diffuse(states,m=M):
    z=np.asarray(states,dtype=np.uint8);single=z.ndim==1;z=np.atleast_2d(z)
    out=np.concatenate([np.bitwise_xor.reduce(MUL[m[None,:,:],z[i:i+64,None,:]],axis=2) for i in range(0,len(z),64)])
    return out[0] if single else out

def forward(z,i):return diffuse(S[z^C[i]])
def backward(z,i):return SI[diffuse(z,MI)]^C[i]
def permute(z,rounds=32):
    for i in range(rounds):z=forward(z,i)
    return z

def inverse(z,rounds=32):
    for i in reversed(range(rounds)):z=backward(z,i)
    return z

def main():
    print('baseline',full(S.astype(np.int32)),flush=True)
    powers=np.ones(256,dtype=np.uint8);scores={}
    for d in range(1,255):
        powers=MUL[powers,X]
        if gcd(d,255)==1:scores[d]=fast(powers.astype(np.int32))
    good=[d for d,(du,nl) in scores.items() if du<=4 and nl>=112]; invclass=sorted({(254*2**i)%255 for i in range(8)})
    print('power candidates',len(scores),'qualifying',good,'inverse/Frobenius class',invclass,flush=True)
    print('power distribution',sorted(Counter(scores.values()).items()),flush=True)
    assert len(set(P.tolist()))==256 and np.all(M)
    assert np.array_equal(diffuse(M.T,MI),np.eye(128,dtype=np.uint8))
    assert np.array_equal(diffuse(MI.T,M),np.eye(128,dtype=np.uint8))
    print('matrix branch number by Cauchy theorem: 129; inverse products passed',flush=True)
    print('row xor sums distinct',len(set(np.bitwise_xor.reduce(M,axis=1).tolist())), 'col xor sums distinct',len(set(np.bitwise_xor.reduce(M,axis=0).tolist())),flush=True)
    print('constant vectors unique',len({bytes(row) for row in C}),'distinct byte counts range',min(len(set(row)) for row in C),max(len(set(row)) for row in C),flush=True)
    rng=np.random.default_rng(20261203);test=rng.integers(0,256,(100,128),dtype=np.uint8)
    assert np.array_equal(inverse(permute(test)),test)
    print('100 full 32-round inverse tests passed',flush=True)
    accum={r:[] for r in (1,2,4,8)}
    for base in test[:2]:
        batch=np.tile(base,(1025,1));batch[1+np.arange(1024),np.arange(1024)//8]^=(1<<(np.arange(1024)%8)).astype(np.uint8)
        for i in range(8):
            batch=forward(batch,i)
            if i+1 in accum:accum[i+1].extend(POPC[batch[1:]^batch[0]].sum(axis=1).tolist())
    stats={r:{'mean_bits':float(np.mean(v)),'min':min(v),'max':max(v),'std':float(np.std(v)),'samples':len(v)} for r,v in accum.items()}
    print('avalanche',stats,flush=True)
    integral=[]
    for pos in (0,1,63,127):
        batch=np.tile(test[pos%100],(256,1));batch[:,pos]=X
        weights=[]
        for i in range(4):
            batch=forward(batch,i);weights.append(int(np.count_nonzero(np.bitwise_xor.reduce(batch,axis=0))))
        integral.append(weights)
    print('integral nonzero XOR bytes after rounds 1-4',integral,flush=True)
    assert all(v[:2]==[0,0] for v in integral)
    v=permute(np.arange(128,dtype=np.uint8));print('32-round KAT input 00..7f output',bytes(v).hex(),flush=True)
    result={'power_scores':scores,'avalanche':stats,'integral':integral,'matrix_partition':P.tolist(),'round_constants':[bytes(r).hex() for r in C],'kat_32':bytes(v).hex()}
    Path(__file__).with_name('vajra_phase3_results.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
