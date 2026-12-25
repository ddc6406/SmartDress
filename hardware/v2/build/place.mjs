// simulated annealing: short connections, no overlapping parts
import fs from 'fs'; const H=import.meta.dirname, g=JSON.parse(fs.readFileSync(H+'/geom.json')), seed0=+(process.argv[2]||1), warm=process.argv[3]=='warm'?JSON.parse(fs.readFileSync(H+'/place.json')):{} // warm: start from place.json and only nudge
let sd=seed0*7919; const rnd=()=>{sd|=0;sd=sd+0x6D2B79F5|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}
const names=Object.keys(g.parts), mov=names.filter(n=>!g.parts[n].fixed), GAP=.04, lo=100.45, hi=134.55
const st={}; for(const n of names){const p=g.parts[n]; st[n]=p.fixed?{x:p.pcb[0],y:p.pcb[1],r:0}:{x:101+rnd()*33,y:101+rnd()*33,r:rnd()*4|0}}
for(const n of mov)if(warm[n])st[n]={x:warm[n][0],y:warm[n][1],r:warm[n][2]/90}
const isWarm=process.argv[3]=='warm'
const box=(n,s=st[n])=>{const b=g.parts[n].rot[s.r].box;return[b[0]+s.x-GAP,b[1]+s.y-GAP,b[2]+s.x+GAP,b[3]+s.y+GAP]}
const fixed=[...g.obst]; for(const n of names)if(g.parts[n].fixed&&!['J4','M1'].includes(n))fixed.push(box(n))
const ov=(a,b)=>{const w=Math.min(a[2],b[2])-Math.max(a[0],b[0]),h=Math.min(a[3],b[3])-Math.max(a[1],b[1]);return w>0&&h>0?w*h+Math.min(w,h)*.6:0}
const nets={}; for(const n of names)g.parts[n].rot[0].pads.forEach((p,i)=>{if(p[1]!='GND')(nets[p[1]]??=[]).push([n,i])})
const W=n=>['+3V3','VBUS','VSYS','VBAT'].includes(n)?.25:/^PH_(WE|IN)/.test(n)?3:/USB_D|FET_D|CELL/.test(n)?1.6:1
const of={}; for(const k in nets)for(const[n]of nets[k])(of[n]??=new Set).add(k)
const wl=k=>{let a=1e9,b=-1e9,c=1e9,d=-1e9;for(const[n,i]of nets[k]){const s=st[n],p=g.parts[n].rot[s.r].pads[i],x=p[2]+s.x,y=p[3]+s.y;if(x<a)a=x;if(x>b)b=x;if(y<c)c=y;if(y>d)d=y}return W(k)*(b-a+d-c)}
const nr={}; g.near.forEach((e,i)=>{for(const n of[e[0],e[1]])(nr[n]??=[]).push(i)})
const nd=i=>{const[a,b,pin]=g.near[i],s=st[a],t=st[b];let x=t.x,y=t.y;if(pin){const p=g.parts[b].rot[t.r].pads.find(p=>p[0]==pin);x+=p[2];y+=p[3]}return 1.2*Math.hypot(s.x-x,s.y-y)}
let OW=1; const over=(n,full)=>{const b=box(n);let o=0;for(const f of fixed)o+=ov(b,f);for(const m of mov)if(m!=n)o+=ov(b,box(m));o+=(Math.max(0,lo-b[0])+Math.max(0,lo-b[1])+Math.max(0,b[2]-hi)+Math.max(0,b[3]-hi))*3;return o}
const loc=(...ns)=>{let e=0;const ks=new Set,ds=new Set;for(const n of ns){e+=OW*over(n);of[n]?.forEach(k=>ks.add(k));nr[n]?.forEach(i=>ds.add(i))}for(const k of ks)e+=wl(k);for(const i of ds)e+=nd(i);return e}
const N=5e6; for(let i=0;i<N;i++){const f=i/N,T=isWarm?.6*Math.pow(.01,f):12*Math.pow(.0008,f);OW=isWarm?20+380*f**2:2+400*f**3;const n=mov[rnd()*mov.length|0]
 if(rnd()<(isWarm?.01:.12)){const m=mov[rnd()*mov.length|0];if(m==n)continue;const e=loc(n,m),a={...st[n]},b={...st[m]};st[n]={...a,x:b.x,y:b.y};st[m]={...b,x:a.x,y:a.y};const d=loc(n,m)-e;if(d>0&&rnd()>Math.exp(-d/T)){st[n]=a;st[m]=b}}
 else{const e=loc(n),a={...st[n]},R=Math.max(.15,(isWarm&&warm[n]?1.5:16)*(1-f)**2);st[n]={x:a.x+(rnd()-.5)*2*R,y:a.y+(rnd()-.5)*2*R,r:rnd()<.2?rnd()*4|0:a.r};const s=st[n];s.x=Math.round(s.x*20)/20;s.y=Math.round(s.y*20)/20;const d=loc(n)-e;if(d>0&&rnd()>Math.exp(-d/T))st[n]=a}}
let o=0;const bad=[];for(const n of mov){const v=over(n);o+=v;if(v>1e-6)bad.push(n)} let w=0;for(const k in nets)w+=wl(k)
fs.writeFileSync(H+`/place-${seed0}.json`,JSON.stringify(Object.fromEntries(mov.map(n=>[n,[+st[n].x.toFixed(2),+st[n].y.toFixed(2),g.parts[n].rot[st[n].r].a]]))))
console.log(seed0,'overlap',o.toFixed(3),bad.join(' '),'length',w.toFixed(0))
