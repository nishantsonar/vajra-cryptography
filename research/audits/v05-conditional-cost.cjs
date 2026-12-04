// Exact integer arithmetic; no cipher execution.
function cost(a,m){return 3+Math.floor((117+a+m)/64)+1+Math.ceil(m/64)}
let count=0;for(let a=0;a<=128;a++)for(let m=0;m<=128;m++){let pad=64-(117+a+m)%64;if(cost(a,m)!==3+(117+a+m+pad)/64+Math.ceil(m/64))throw Error("cost");count++}
console.log(JSON.stringify({count,min:cost(0,0),max:cost(65536,1048576),bounds:[32,48,64,96,128].map(e=>({e,collisionExponent:2*e-257,verificationExponent:e-256}))},null,2))
