// सड़क के लोग: हर मॉडल को क़रीब 2500 तिकोनों तक हल्का करता है -> out/npc.json (नाप) + out/npc.bin
import fs from 'fs';import{execFileSync as x}from'child_process';import{MeshoptSimplifier as M}from'./mo/package/meshopt_simplifier.js';await M.ready;
// हिस्सा: 0 शरीर, 1 कपड़ा, 2 जूता, 3 आँख, 4 भौंह, 5 बाल, 6 पल्लू
const T={0:1000,1:950,2:190,3:90,4:60,5:620,6:260},head={},buf=[];let at=0;const push=a=>{const b=Buffer.from(a.buffer,a.byteOffset,a.byteLength),p=(4-at%4)%4;buf.push(Buffer.alloc(p));at+=p;const o=at;buf.push(b);at+=b.length;return o};
for(const k of['saree','kurti','kurta','shirt','tee']){
  x('python3',['-c',`import numpy as np
d=np.load('out/${k}.npz');[d[n].tofile('out/_'+n) for n in d.files]`]);
  const rd=(n,T)=>{const b=fs.readFileSync('out/_'+n);return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))},P=rd('P',Float32Array),N=rd('N',Float32Array),U=rd('U',Float32Array),J=rd('J',Uint8Array),W=rd('W',Float32Array),K=rd('K',Uint8Array),R=rd('R',Uint8Array),AO=rd('A',Float32Array),F=rd('F',Uint32Array),A=new Float32Array(K.length*6);
  for(let i=0;i<K.length;i++){A.set(N.subarray(i*3,i*3+3),i*6);A.set(U.subarray(i*2,i*2+2),i*6+3);A[i*6+5]=R[i]}
  const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];for(let i=0;i<P.length;i++){mn[i%3]=Math.min(mn[i%3],P[i]);mx[i%3]=Math.max(mx[i%3],P[i])}
  let I=[];for(const c in T){const f=[];for(let i=0;i<F.length;i+=3)if(K[F[i]]==c)f.push(F[i],F[i+1],F[i+2]);if(!f.length)continue;let q=new Uint32Array(f);if(q.length/3>T[c])q=M.simplifyWithAttributes(q,P,3,A,6,c==1?[.3,.3,.3,.05,.6,1]:[.35,.35,.35,.5,.5,1],null,T[c]*3,1,c==5?[]:[])[0];I.push(...q)}
  const mp=new Map(),v=[],rr=[],ix=new Uint16Array(I.map((i,q)=>{const a=q-q%3,r=Math.max(R[I[a]],R[I[a+1]],R[I[a+2]])&&(R[I[a]]===R[I[a+1]]?R[I[a]]:R[I[a+2]]),key=i*8+r;if(!mp.has(key)){mp.set(key,v.length);v.push(i);rr.push(r)}return mp.get(key)})),n=v.length,p=new Uint16Array(n*3),nn=new Int8Array(n*4),u=new Uint16Array(n*2),j=new Uint8Array(n*4),w=new Uint8Array(n*4),kk=new Uint8Array(n);
  v.forEach((s,i)=>{for(let c=0;c<3;c++){p[i*3+c]=Math.round((P[s*3+c]-mn[c])/(mx[c]-mn[c])*65535);nn[i*4+c]=Math.round(N[s*3+c]*127)}for(let c=0;c<2;c++)u[i*2+c]=Math.round(Math.min(1,Math.max(0,U[s*2+c]))*65535);let t=0;nn[i*4+3]=Math.round(AO[s]*127);for(let c=0;c<4;c++){j[i*4+c]=J[s*4+c];w[i*4+c]=Math.round(W[s*4+c]*255);t+=w[i*4+c]}w[i*4]+=255-t;kk[i]=rr[i]});
  head[k]={...JSON.parse(fs.readFileSync(`out/${k}.json`)),mn,mx,l:{n,t:ix.length/3,p:push(p),nn:push(nn),u:push(u),j:push(j),w:push(w),k:push(kk),i:push(ix)}};console.log(k,n,ix.length/3)}
fs.writeFileSync('out/npc.json',JSON.stringify(head));fs.writeFileSync('out/npc.bin',Buffer.concat(buf));for(const f of fs.readdirSync('out'))if(f[0]=='_')fs.unlinkSync('out/'+f);
