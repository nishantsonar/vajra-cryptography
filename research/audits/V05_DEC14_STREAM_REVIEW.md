# December 14 research evidence
Baseline ac15666e1789d9780d7a069f27b1880bab7247da. Research only.

Two-block extended-tag stream framing need not double the per-block permutation cost: cache the first absorbed block (domain 02, VJR06, first 59 tag bytes); the second block contains the remaining five tag bytes, 8-byte counter, 0x80 and zero padding. For n>0 blocks the cost is n+1 rather than 2n. This is a proposed experiment, not an adopted wire format. Cached state is secret and must not be exposed.

Executed locally with a reconstruction of the fetched Python permutation, 4 synthetic keys x 4 synthetic tags x 6 counters (0,1,63,64,16383,2^64-1): all 96 generic versus cached outputs matched. Exact call count at 16384 blocks: 32768 naive, 16385 cached. Not a timing benchmark.

Exact nontrivial S-box boomerang connectivity table: 65025 entries; histogram {0:32648,2:30896,4:727,6:750,10:4}. Maximum 10, consistent with historical result; distribution is additional evidence. No full-round boomerang bound follows.

Reproduction using repository permutation (equivalent formulation; this particular wrapper not separately executed):
```python
import numpy as np
from vajra_phase3 import permute, S
from vajra import _prefix, _prf
for k in range(4):
    s=_prefix(bytes([k])*32)
    for t in range(4):
        tag=bytes((i+t)%256 for i in range(64))
        head=b'\x02VJR\x06'+tag
        z=s.copy()
        z[:64]^=np.frombuffer(head[:64],dtype=np.uint8)
        z=permute(z)
        for i in (0,1,63,64,16383,2**64-1):
            c=i.to_bytes(8,'big')
            assert _prf(s,head+c,64)==_prf(z,head[64:]+c,64)
x=np.arange(256,dtype=np.uint8)
inv=np.argsort(S).astype(np.uint8)
hist=np.zeros(257,dtype=np.int64)
for b in range(1,256):
    t=inv[S^b]
    counts=np.count_nonzero((t[None,:]^t[x[1:,None]^x[None,:]])==x[1:,None],axis=1)
    hist+=np.bincount(counts,minlength=257)
print([(i,int(v)) for i,v in enumerate(hist) if v])
```
Run with PYTHONPATH=research/v0.5 python script.py. Local direct git clone failed DNS; connector reads succeeded. Historical full AEAD regression not rerun. No certification gate passed. Next: test actual Python/Java extended-tag AEAD and analyze joint PRF assumptions. 256/128-bit targets remain aspirational. NIST CAVP/CMVP eligibility remains unresolved; no external submission.
