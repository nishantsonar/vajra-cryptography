// Independent v0.5 component audit. Run: node v05-component-audit.cjs
function mul(a,b){let r=0;for(let i=0;i<8;i++){if(b&1)r^=a;a<<=1;if(a&256)a^=0x11d;b>>=1;}return r;}
const inv=Array(256).fill(0);for(let a=1;a<256;a++)for(let b=1;b<256;b++)if(mul(a,b)===1){inv[a]=b;break;}
const s=inv.slice();[s[6],s[7]]=[s[7],s[6]];for(let i=0;i<256;i++)s[i]^=3;
let du=0,lat=0,bu=0;const si=Array(256);s.forEach((v,i)=>si[v]=i);
const parity=x=>{let p=0;while(x){p^=1;x&=x-1;}return p;};
for(let a=1;a<256;a++){const d=Array(256).fill(0);for(let x=0;x<256;x++)d[s[x]^s[x^a]]++;du=Math.max(du,...d);}
for(let b=1;b<256;b++){const w=s.map(v=>1-2*parity(v&b));for(let h=1;h<256;h*=2)for(let i=0;i<256;i+=2*h)for(let j=i;j<i+h;j++){let u=w[j],v=w[j+h];w[j]=u+v;w[j+h]=u-v;}lat=Math.max(lat,...w.map(Math.abs));const t=s.map(v=>si[v^b]);for(let a=1;a<256;a++){let n=0;for(let x=0;x<256;x++)if((t[x]^t[x^a])===a)n++;bu=Math.max(bu,n);}}
let seed=0x56414a52;const p=Array.from({length:256},(_,i)=>i);for(let i=255;i>0;i--){seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;seed>>>=0;let j=seed%(i+1);[p[i],p[j]]=[p[j],p[i]];}
const m=p.slice(0,128).map(a=>p.slice(128).map(b=>inv[a^b]));let minors=0;for(let i=0;i<128;i++)for(let j=i+1;j<128;j++)for(let k=0;k<128;k++)for(let l=k+1;l<128;l++){if((mul(m[i][k],m[j][l])^mul(m[i][l],m[j][k]))===0)throw Error('zero minor');minors++;}
const result={bijection:new Set(s).size,du,lat,nonlinearity:128-lat/2,bu,partition:new Set(p).size,minors,branch:129};
console.log(JSON.stringify(result));
