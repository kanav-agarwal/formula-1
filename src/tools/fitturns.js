// Place the official corner numbers on each game circuit: align the official corner positions (F1 timing X/Y, decimetres)
// to the game outline with a best-fit rotation/scale/shift (reflection allowed), then snap each corner to the nearest point of the
// track in lap order. Prints the fit error so a bad match is visible.
const THREE=require('/home/claude/vend/package/build/three.js');global.window={};require('/home/claude/tracks.js');const fs=require('fs');
const GP={'au-1953':'Australian','cn-2004':'Chinese','jp-1962':'Japanese','us-2022':'Miami','ca-1978':'Canadian','mc-1929':'Monaco','es-1991':'Barcelona','at-1969':'Austrian','gb-1948':'British','be-1925':'Belgian','hu-1986':'Hungarian','nl-1948':'Dutch','it-1922':'Italian','es-2026':'Spanish','az-2016':'Azerbaijan','sg-2008':'Singapore','us-2012':'United States','mx-1962':'Mexico City','br-1940':'São Paulo','us-2023':'Las Vegas','qa-2004':'Qatar','ae-2009':'Abu Dhabi','bh-2002':'Bahrain','sa-2021':'Saudi Arabian'};
const html=fs.readFileSync('/home/claude/vegas-f1.html','utf8');const VRAW=JSON.parse(html.match(/const RAW=VEGAS\?(\[\[.*?\]\]):/)[1]);
const out={};
for(const t of window.F1TRACKS){const name=GP[t.id];const cand=['/home/claude/dl_ti/ti2026/'+name+' Grand Prix/Qualifying/corners.json','/home/claude/dl_ti/ti2025/'+name+' Grand Prix/Qualifying/corners.json'];let f=cand.find(p=>fs.existsSync(p)&&JSON.parse(fs.readFileSync(p,'utf8')).CornerNumber.length>0);
  if(!f){console.log(t.id,'no corner data published');continue}const C=JSON.parse(fs.readFileSync(f,'utf8'));
  const V=false;const pts=V?VRAW:t.pts;const c0=new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(p[0],0,-p[1])),true,'centripetal');
  const LEN=V?6201:t.len,SC=LEN/c0.getLength(),N=V?3100:Math.round(LEN/2);let s=c0.getSpacedPoints(N).slice(0,N).map(v=>v.multiplyScalar(SC));
  if(V){let bi=0,bd=1e9;s.forEach((p,i)=>{const d=Math.hypot(p.x-1150*SC,p.z+69*SC);if(d<bd){bd=d;bi=i}});s=s.slice(bi).concat(s.slice(0,bi))}
  const X=s.map(p=>p.x),Y=s.map(p=>-p.z);// game frame: x east, y north
  const K=C.CornerNumber.length,lab=C.CornerNumber.map((n,k)=>n+((C.CornerLetter||[])[k]||'')),dist=C.Distance,Lref=(C.SectionEndDistance&&C.SectionEndDistance.length)?Math.max(...C.SectionEndDistance):LEN;
  const A=C.X.map((x,k)=>[x/10,C.Y[k]/10]);
  // similarity fit (with optional reflection) of points A onto B
  const fit=(B,refl)=>{const a=A.map(p=>[p[0],refl?-p[1]:p[1]]);let ax=0,ay=0,bx=0,by=0;for(let k=0;k<K;k++){ax+=a[k][0]/K;ay+=a[k][1]/K;bx+=B[k][0]/K;by+=B[k][1]/K}
    let sxx=0,sxy=0,na=0;for(let k=0;k<K;k++){const p=a[k][0]-ax,q=a[k][1]-ay,u=B[k][0]-bx,v=B[k][1]-by;sxx+=p*u+q*v;sxy+=p*v-q*u;na+=p*p+q*q}
    const th=Math.atan2(sxy,sxx),sc=Math.hypot(sxx,sxy)/na;return p=>{const x=p[0]-ax,y=(refl?-p[1]:p[1])-ay;return[bx+sc*(x*Math.cos(th)-y*Math.sin(th)),by+sc*(x*Math.sin(th)+y*Math.cos(th))]}};
  let best=null;
  for(const refl of[false,true])for(let off=0;off<N;off+=Math.round(N/120)){// start-line offset search
    let idx=dist.map(d=>Math.round((d/Lref*N+off))%N),T;
    for(let it=0;it<6;it++){T=fit(idx.map(i=>[X[i],Y[i]]),refl);
      // snap each corner to the nearest track point near its current guess, keeping lap order
      idx=A.map((p,k)=>{const q=T(p);let bd=1e18,bi=idx[k];for(let d=-90;d<=90;d++){const i=(idx[k]+d+N)%N,e=(X[i]-q[0])**2+(Y[i]-q[1])**2;if(e<bd){bd=e;bi=i}}return bi})}
    let err=0;A.forEach((p,k)=>{const q=T(p),i=idx[k];err+=Math.hypot(X[i]-q[0],Y[i]-q[1])/K});
    let ord=0;for(let k=1;k<K;k++){const g=(idx[k]-idx[k-1]+N)%N;if(g>N/2||g<3)ord++}
    const sc=err+ord*500;if(!best||sc<best.sc)best={sc,err,idx,refl,ord,off}}
  const sfOff=((best.idx[0]-Math.round(dist[0]/Lref*N))%N+N)%N;
  if(process.env.DBG===t.id)console.log(best.idx,best.err,best.off);
  out[t.id]=best.idx.map((i,k)=>[+(i/N).toFixed(5),lab[k]]);
  console.log(t.id.padEnd(8),'corners',String(K).padStart(2),'fit error',best.err.toFixed(1)+'m','order faults',best.ord,'mirror',best.refl,' start line vs official ~'+Math.round(Math.min(sfOff,N-sfOff)*LEN/N)+'m')}
fs.writeFileSync('/home/claude/trk/turns.json',JSON.stringify(out));
// ---- rotate each outline so it starts at the official start/finish line, then store official corner positions with it
{const TT=window.F1TRACKS;
 for(const t of TT){const name=GP[t.id];const cand=['/home/claude/dl_ti/ti2026/'+name+' Grand Prix/Qualifying/corners.json','/home/claude/dl_ti/ti2025/'+name+' Grand Prix/Qualifying/corners.json'];
   const f=cand.find(p=>fs.existsSync(p)&&JSON.parse(fs.readFileSync(p,'utf8')).CornerNumber.length>0);if(!f||!out[t.id])continue;
   const C=JSON.parse(fs.readFileSync(f,'utf8')),Lref=(C.SectionEndDistance&&C.SectionEndDistance.length)?Math.max(...C.SectionEndDistance):t.len;
   const c0=new THREE.CatmullRomCurve3(t.pts.map(p=>new THREE.Vector3(p[0],0,-p[1])),true,'centripetal'),N=Math.round(t.len/2);const s=c0.getSpacedPoints(N).slice(0,N);
   // each corner implies where the line is: its fitted position minus its official distance; take the median
   const imp=out[t.id].map(([fr],k)=>{let v=fr-C.Distance[k]/Lref;v-=Math.floor(v);return v}).sort((a,b)=>a-b);
   const ang=imp.map(v=>v*2*Math.PI);let sx=0,sy=0;ang.forEach(a=>{sx+=Math.cos(a);sy+=Math.sin(a)});let sf=Math.atan2(sy,sx)/(2*Math.PI);sf-=Math.floor(sf);
   const si=Math.round(sf*N)%N;const p0=s[si];
   // rebuild the point list from the line: resample the same curve every ~16 m starting there
   const M=Math.round(c0.getLength()/16),np=[];for(let k=0;k<M;k++){const u=(sf+k/M)%1,q=c0.getPointAt(u);np.push([Math.round(q.x*10)/10,Math.round(-q.z*10)/10])}
   t.pts=np;t.tn=out[t.id].map(([fr,l])=>{let v=fr-sf;v-=Math.floor(v);return[+v.toFixed(5),l]});t.sfShift=+sf.toFixed(4)}
 fs.writeFileSync('/home/claude/tracks.js','// Circuit outlines derived from bacinger/f1-circuits (MIT licence, Copyright (c) 2019-2025 Tomislav Bacinger); official corner positions and start lines from F1 timing data via TracingInsights\nwindow.F1TRACKS='+JSON.stringify(TT)+';\n');
 console.log('tracks.js rewritten with official start lines and corners')}
