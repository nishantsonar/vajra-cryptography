"""Targeted regression only; not a cryptographic security proof."""
from pathlib import Path
import json
from vajra import encrypt,decrypt,AuthenticationError
k=bytes(range(64));n=bytes(range(32));a=b'audit'; c=encrypt(k,b'',a,n)
def rejected(key,env,aad):
    try: decrypt(key,env,aad)
    except AuthenticationError: return
    raise AssertionError('invalid input accepted')
for i in range(64):
    q=bytearray(k);q[i]^=1;rejected(bytes(q),c,a)
print('64 empty-message wrong-key mutations rejected',flush=True)
for i in range(len(c)*8):
    q=bytearray(c);q[i//8]^=1<<(i%8);rejected(k,bytes(q),a)
print('544 empty-envelope bit mutations rejected',flush=True)
v=[]
for msg,aad in [(b'',b''),(b'',a),(b'x',b''),(bytes(range(64)),b''),(bytes(range(65)),b'A'*64),(bytes(range(128)),b'B'*65)]:
    env=encrypt(k,msg,aad,n);assert decrypt(k,env,aad)==msg
    v.append(dict(key=k.hex(),nonce=n.hex(),aad=aad.hex(),plaintext=msg.hex(),envelope=env.hex()))
Path('vectors.json').write_text(json.dumps(v,indent=2)+'\n')
Path('vectors.tsv').write_text(''.join('\t'.join(x[t] for t in ('key','nonce','aad','plaintext','envelope'))+'\n' for x in v))
print('6 Python round trips and generated local vectors',flush=True)
for i in range(16):
    p=bytes([i])*64;q=bytes([i+1])*64
    x=encrypt(k,p,a,n);y=encrypt(k,q,a,n)
    assert x[36:68]!=y[36:68] and bytes(j^l for j,l in zip(x[68:],y[68:]))!=bytes(j^l for j,l in zip(p,q))
    assert decrypt(k,y,a)==q
print('16 nonce reuse pair regression tests passed',flush=True)
old=bytearray(c);old[3]=4;rejected(k,bytes(old),a)
print('v0.4 version marker rejected',flush=True)
