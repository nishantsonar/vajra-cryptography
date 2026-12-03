// Independent framing-only audit; does not execute the permutation.
const assert = require('node:assert/strict');
const magic=Buffer.from([0x56,0x4a,0x52,5]);
const u64=n=>{const b=Buffer.alloc(8);b.writeBigUInt64BE(BigInt(n));return b};
const pad=b=>Buffer.concat([b,Buffer.from([128]),Buffer.alloc((63-b.length%64))]);
const frame=(d,...parts)=>Buffer.concat([Buffer.from([d]),magic,...parts]);
const nonce=Buffer.alloc(32), binding=Buffer.alloc(64), tag=Buffer.alloc(32);
const seen=new Set();let count=0;
for(let a=0;a<=128;a++)for(let m=0;m<=128;m++){
 const x=frame(1,nonce,binding,u64(a),Buffer.alloc(a),u64(m),Buffer.alloc(m));
 const p=pad(x);assert.equal(p.length%64,0);assert.equal(p[x.length],128);
 const h=p.toString('hex');assert(!seen.has(h));seen.add(h);count++;
}
const b=pad(frame(3,nonce));assert.equal(b.length,64);
for(let i=0;i<16384;i++){const p=pad(frame(2,tag,u64(i)));assert.equal(p.length,64);const h=p.toString('hex');assert(!seen.has(h));seen.add(h);}
assert(!seen.has(b.toString('hex')));
console.log('16641 distinct authentication frames; 16384 distinct counter frames; 1 binding frame; no duplicates in this sample.');
