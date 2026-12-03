function audit(){
 const mul=(a,b)=>{let r=0;for(let i=0;i<8;i++){if(b&1)r^=a;a<<=1;if(a&256)a^=0x11d;b>>=1}return r};
 const T=Array.from({length:256},(_,a)=>Uint8Array.from({length:256},(_,b)=>mul(a,b)));
 const inv=Uint8Array.from({length:256},(_,a)=>a?T[a].indexOf(1):0),S=inv.slice();[S[6],S[7]]=[S[7],S[6]];for(let i=0;i<256;i++)S[i]^=3;
 function* words(x){while(true){x^=x<<13;x^=x>>>17;x^=x<<5;yield x>>>0}}
 let p=Array.from({length:256},(_,i)=>i),g=words(0x56414a52);for(let i=255;i>0;i--){let j=g.next().value%(i+1);[p[i],p[j]]=[p[j],p[i]]}
 let M=p.slice(0,128).map(a=>p.slice(128).map(b=>inv[a^b]));g=words(0x434f4e53);let C=Array.from({length:32},()=>{let c=[];for(let i=0;i<32;i++){let w=g.next().value;for(let j=0;j<4;j++)c.push((w>>>(8*j))&255)}return c});
 function round(z,r){let s=z.map((v,i)=>S[v^C[r][i]]);return Uint8Array.from(M,row=>{let v=0;for(let j=0;j<128;j++)v^=T[row[j]][s[j]];return v})}
 let results=[];for(let pos of [0,1,63,127]){let batch=Array.from({length:256},(_,x)=>{let z=Uint8Array.from({length:128},(_,i)=>(i*73+pos*19)&255);z[pos]=x;return z});let weights=[];for(let r=0;r<4;r++){batch=batch.map(z=>round(z,r));let sum=new Uint8Array(128);for(let z of batch)for(let j=0;j<128;j++)sum[j]^=z[j];weights.push(sum.filter(x=>x!==0).length)}if(weights[0]||weights[1])throw Error("integral regression");results.push({pos,weights})}
 let z=Uint8Array.from({length:128},(_,i)=>i);for(let r=0;r<32;r++)z=round(z,r);return {results,kat:Array.from(z,x=>x.toString(16).padStart(2,"0")).join(""),roundEvaluations:4096+32};
}
console.log(JSON.stringify(audit(),null,2));
