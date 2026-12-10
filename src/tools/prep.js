// Resample each outline with a centripetal Catmull-Rom spline, push apart sections that run closer than MIN metres
// (simplified outlines put some sections unrealistically close), keep true crossings (Suzuka), then decimate to ~16 m spacing.
const THREE=require('/home/claude/vend/package/build/three.js');global.window={};require('/home/claude/tracks.js');const fs=require('fs');
const MIN=24,STEP=4;
for(const t of window.F1TRACKS){if(t.id==='us-2023')continue;
  const c0=new THREE.CatmullRomCurve3(t.pts.map(p=>new THREE.Vector3(p[0],0,-p[1])),true,'centripetal');
  const n=Math.round(c0.getLength()/STEP);let P=c0.getSpacedPoints(n).slice(0,n).map(v=>[v.x,v.z]);
  const hd=i=>{const a=P[(i+1)%n],b=P[(i-1+n)%n];return Math.atan2(a[1]-b[1],a[0]-b[0])};
  const ad=(a,b)=>{let d=a-b;while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;return Math.abs(d)};
  let moved=0;
  for(let it=0;it<60;it++){const push=P.map(()=>[0,0]);let any=false;
    for(let i=0;i<n;i++){let bd=1e9,bj=-1;for(let j=0;j<n;j++){let g=Math.abs(j-i);g=Math.min(g,n-g);if(g*STEP<130)continue;const d=Math.hypot(P[j][0]-P[i][0],P[j][1]-P[i][1]);if(d<bd){bd=d;bj=j}}
      if(bd>=MIN||bj<0)continue;const ang=ad(hd(i),hd(bj));if(ang>.6&&ang<Math.PI-.6)continue; // a real crossing: leave it
      const dx=P[bj][0]-P[i][0],dz=P[bj][1]-P[i][1],k=(MIN-bd)/2*.35/Math.max(bd,.01);push[i][0]-=dx*k;push[i][1]-=dz*k;any=true}
    if(!any)break;moved=it+1;
    // spread each push smoothly along the track (gaussian, ~40 m) so the line stays smooth
    const R=12,w=[];for(let k=-R;k<=R;k++)w.push(Math.exp(-(k*k)/(2*25)));const ws=w.reduce((a,b)=>a+b);
    const sm=P.map((_,i)=>{let x=0,z=0;for(let k=-R;k<=R;k++){const q=push[(i+k+n)%n];x+=q[0]*w[k+R];z+=q[1]*w[k+R]}return[x/ws,z/ws]});
    P=P.map((p,i)=>[p[0]+sm[i][0],p[1]+sm[i][1]])}
  // crossings: points within 6 m of a far-away section
  const X=[];for(let i=0;i<n;i+=2)for(let j=0;j<n;j+=2){let g=Math.abs(j-i);g=Math.min(g,n-g);if(g*STEP<130)continue;if(Math.hypot(P[j][0]-P[i][0],P[j][1]-P[i][1])<6&&j>i)X.push([i/n,j/n])}
  let mind=1e9;for(let i=0;i<n;i+=2)for(let j=0;j<n;j+=2){let g=Math.abs(j-i);g=Math.min(g,n-g);if(g*STEP<130)continue;const ang=ad(hd(i),hd(j));if(ang>.6&&ang<Math.PI-.6)continue;mind=Math.min(mind,Math.hypot(P[j][0]-P[i][0],P[j][1]-P[i][1]))}
  t.pts=P.filter((_,i)=>i%4===0).map(p=>[Math.round(p[0]*10)/10,Math.round(-p[1]*10)/10]);
  t.x=X.length?[+X[0][0].toFixed(4),+X[0][1].toFixed(4)]:undefined;
  console.log(t.id.padEnd(8),'iterations',String(moved).padStart(2),'closest now',mind.toFixed(1)+'m',X.length?'crossing at '+X[0].map(v=>(v*t.len|0)+'m').join(' / '):'')}
// Las Vegas keeps its hand-drawn track in the game; its outline here is only for the calendar thumbnail
fs.writeFileSync('/home/claude/tracks.js','// Circuit outlines derived from bacinger/f1-circuits (MIT licence, Copyright (c) 2019-2025 Tomislav Bacinger)\nwindow.F1TRACKS='+JSON.stringify(window.F1TRACKS)+';\n');
