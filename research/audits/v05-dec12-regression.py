"""Research only. Deterministic full-round and boundary tests, not security proof."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v0.5"))
import vajra as v
from vajra_phase3 import permute, inverse, S, POPC
rng = np.random.default_rng(20261212)
# Full-round differential samples: each input bit once in each of two backgrounds.
weights = []
for base in rng.integers(0, 256, (2,128), dtype=np.uint8):
    batch = np.tile(base, (1025,1))
    ix = np.arange(1024)
    batch[1+ix,ix//8] ^= (1 << (ix%8)).astype(np.uint8)
    out = permute(batch)
    assert np.array_equal(inverse(out), batch)
    weights.extend(POPC[out[1:] ^ out[0]].sum(axis=1).tolist())
print(f"full-round inverse: 2050 states; differential pairs: {len(weights)} min={min(weights)} max={max(weights)} mean={np.mean(weights):.6f} sd={np.std(weights):.6f}",flush=True)
# Exact ANF coordinate degrees of the actual S-box by Mobius transform.
degrees=[]
for bit in range(8):
    coeff=[(int(s)>>bit)&1 for s in S]
    for j in range(8):
        for x in range(256):
            if x&(1<<j): coeff[x]^=coeff[x^(1<<j)]
    degrees.append(max(x.bit_count() for x,c in enumerate(coeff) if c))
print("S-box ANF coordinate degrees:", degrees, flush=True)
# Full-round integral samples (prior audit stopped at four rounds).
integrals=[]
for pos in (0,1,63,127):
    batch=np.tile(rng.integers(0,256,128,dtype=np.uint8),(256,1))
    batch[:,pos]=np.arange(256,dtype=np.uint8)
    integral=np.bitwise_xor.reduce(permute(batch),axis=0)
    integrals.append(int(np.count_nonzero(integral)))
print("32-round integral nonzero XOR bytes:",integrals,flush=True)
# New AEAD vectors: around padding and stream boundaries, including 64-block batch crossing.
k=bytes(range(64)); n=bytes(range(32))
vectors=[]
def data(length, salt): return bytes((i*37+salt)%256 for i in range(length))
def rejected(env,aad):
    try: v.decrypt(k,env,aad)
    except v.AuthenticationError: return
    raise AssertionError("invalid envelope accepted")
for m,a in [(0,10),(0,11),(0,12),(10,0),(11,0),(12,0),(63,63),(64,64),(65,65),(127,0),(128,0),(129,0),(4095,0),(4096,0),(4097,0)]:
    p=data(m,17); aad=data(a,31)
    c=v.encrypt(k,p,aad,n)
    assert v.encrypt(k,p,aad,n)==c and v.decrypt(k,c,aad)==p
    rejected(c,aad+b'\0')
    rejected(c[:-1],aad)
    rejected(c+b'\0',aad)
    if m:
        q=bytearray(c); q[-1]^=128; rejected(bytes(q),aad)
    vectors.append((k,n,aad,p,c))
Path("boundary-vectors.tsv").write_text("".join("\t".join(z.hex() for z in row)+"\n" for row in vectors))
print(f"AEAD deterministic repeats and round trips: {len(vectors)} each; wrong-AAD/truncation/extension rejections: {3*len(vectors)}; ciphertext mutation rejections: {sum(bool(row[3]) for row in vectors)}",flush=True)
