// ---------- real surroundings from OpenStreetMap + elevation (envdata.js); falls back to generic scenery when missing ----------
if(ENV){const E=ENV,S=SC,gx=x=>x*S,gz=y=>-y*S;
  const e=E.e,B0x=gx(e.x0),B1x=gx(e.x1),B0z=gz(e.y1),B1z=gz(e.y0),BW=B1x-B0x,BD=B1z-B0z;
  // distance from the circuit on a raster (chamfer transform), used to keep the ground flat beside the track
  const RN=256,dist=new Float32Array(RN*RN).fill(1e9),cw=BW/RN,ch=BD/RN;
  for(let i=0;i<N;i++){const cx=Math.floor((PX[i]-B0x)/cw),cz=Math.floor((PZ[i]-B0z)/ch);if(cx>=0&&cz>=0&&cx<RN&&cz<RN)dist[cz*RN+cx]=0}
  {const a=Math.min(cw,ch),d2=Math.hypot(cw,ch);for(let pass=0;pass<2;pass++){for(let z=0;z<RN;z++)for(let x=0;x<RN;x++){const k=z*RN+x;let v=dist[k];if(x>0)v=Math.min(v,dist[k-1]+cw);if(z>0)v=Math.min(v,dist[k-RN]+ch);if(x>0&&z>0)v=Math.min(v,dist[k-RN-1]+d2);if(x<RN-1&&z>0)v=Math.min(v,dist[k-RN+1]+d2);dist[k]=v}
      for(let z=RN-1;z>=0;z--)for(let x=RN-1;x>=0;x--){const k=z*RN+x;let v=dist[k];if(x<RN-1)v=Math.min(v,dist[k+1]+cw);if(z<RN-1)v=Math.min(v,dist[k+RN]+ch);if(x<RN-1&&z<RN-1)v=Math.min(v,dist[k+RN+1]+d2);if(x>0&&z<RN-1)v=Math.min(v,dist[k+RN-1]+d2);dist[k]=v}}}
  const trackDist=(x,z)=>{const cx=Math.max(0,Math.min(RN-1,Math.floor((x-B0x)/cw))),cz=Math.max(0,Math.min(RN-1,Math.floor((z-B0z)/ch)));return dist[cz*RN+cx]};
  const G=e.n,rawH=(x,z)=>{const u=Math.max(0,Math.min(G-1.001,(x/S-e.x0)/(e.x1-e.x0)*(G-1))),v=Math.max(0,Math.min(G-1.001,(-z/S-e.y0)/(e.y1-e.y0)*(G-1))),i=u|0,j=v|0,fu=u-i,fv=v-j,Z=e.z;
    return(Z[j*G+i]*(1-fu)+Z[j*G+i+1]*fu)*(1-fv)+(Z[(j+1)*G+i]*(1-fu)+Z[(j+1)*G+i+1]*fu)*fv};
  const sm=t=>t<=0?0:t>=1?1:t*t*(3-2*t);
  terrH=(x,z)=>rawH(x,z)*sm((trackDist(x,z)-WALL-30)/260)-.06;
  // land cover painted onto one big ground texture: town paving, grass, forest floor, sand, water, streets, railways
  const TS=2048,lc=document.createElement('canvas');lc.width=lc.height=TS;const g=lc.getContext('2d'),px=x=>(gx(x)-B0x)/BW*TS,pz=y=>(gz(y)-B0z)/BD*TS;
  const base=STREET?'#7d7b76':DESERT?'#c2a679':'#6d8a4a';g.fillStyle=base;g.fillRect(0,0,TS,TS);
  const fillR=(r,c)=>{g.fillStyle=c;g.beginPath();for(let k=0;k<r.length;k+=2)k?g.lineTo(px(r[k]),pz(r[k+1])):g.moveTo(px(r[k]),pz(r[k+1]));g.closePath();g.fill()};
  for(const r of E.u)fillR(r,'#8a8882');for(const r of E.s)fillR(r,'#cdb68a');for(const r of E.g)fillR(r,DESERT?'#8f9a5a':'#6f8f45');for(const r of E.f)fillR(r,'#3f5a2c');for(const r of E.w)fillR(r,'#1d3b52');
  g.lineCap=g.lineJoin='round';const kpx=TS/BW*S;for(const r of E.r){g.strokeStyle='#4a4a4e';g.lineWidth=Math.max(1.2,r[0]*kpx);g.beginPath();for(let k=1;k<r.length;k+=2)k>1?g.lineTo(px(r[k]),pz(r[k+1])):g.moveTo(px(r[k]),pz(r[k+1]));g.stroke()}
  for(const r of E.rl){g.strokeStyle='#5b5048';g.lineWidth=Math.max(1,3*kpx);g.beginPath();for(let k=0;k<r.length;k+=2)k?g.lineTo(px(r[k]),pz(r[k+1])):g.moveTo(px(r[k]),pz(r[k+1]));g.stroke()}
  for(const r of E.b)fillR(r[3],'rgba(40,40,40,.55)');// building footprints darken the ground (contact shadow)
  {const im=g.getImageData(0,0,TS,TS),d=im.data;for(let k=0;k<d.length;k+=4){const n=(rnd()-.5)*18;d[k]+=n;d[k+1]+=n;d[k+2]+=n}g.putImageData(im,0,0)}
  const lct=new THREE.CanvasTexture(lc);lct.anisotropy=MAXA;lct.encoding=THREE.sRGBEncoding;
  // terrain mesh carrying the land cover; hills rise away from the track
  const TN=160,tg=new THREE.PlaneGeometry(BW,BD,TN,TN).rotateX(-Math.PI/2).translate(B0x+BW/2,0,B0z+BD/2),tp=tg.attributes.position;
  for(let k=0;k<tp.count;k++)tp.setY(k,terrH(tp.getX(k),tp.getZ(k))-.02);tg.computeVertexNormals();
  const terr=new THREE.Mesh(tg,new THREE.MeshStandardMaterial({map:lct,roughness:.97}));terr.receiveShadow=true;scene.add(terr);
  {const gm=scene.children.find(o=>o.isMesh&&o.geometry&&o.geometry.parameters&&o.geometry.parameters.width===12000);if(gm){gm.position.y=-1.2;gm.material.map=null;gm.material.color.set(base).multiplyScalar(.9)}}
  // water surfaces: lakes, rivers, harbours and the sea
  if(E.w.length){const wc=cnv(256,256,(q,w,h)=>{const im=q.createImageData(w,h);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const a=Math.sin(x*.19+Math.sin(y*.07)*2)*.5+Math.sin(y*.23+x*.05)*.5,k=(y*w+x)*4;im.data[k]=128+a*30;im.data[k+1]=128+Math.cos(x*.11+y*.17)*30;im.data[k+2]=255;im.data[k+3]=255}q.putImageData(im,0,0)});wc.wrapS=wc.wrapT=THREE.RepeatWrapping;wc.repeat.set(1/40,1/40);
    const wm=new THREE.MeshStandardMaterial({color:0x1b4660,roughness:.06,metalness:.35,normalMap:wc,normalScale:new THREE.Vector2(.35,.35)});const pos=[],uv=[];
    for(const r of E.w){const pts=[];for(let k=0;k<r.length;k+=2)pts.push(new THREE.Vector2(gx(r[k]),gz(r[k+1])));if(THREE.ShapeUtils.isClockWise(pts))pts.reverse();const tri=THREE.ShapeUtils.triangulateShape(pts,[]);
      let y=1e9;for(const p of pts)y=Math.min(y,terrH(p.x,p.y));y=Math.min(y,-.03)-.25;for(const t of tri)for(const k of[t[0],t[2],t[1]]){pos.push(pts[k].x,y,pts[k].y);uv.push(pts[k].x,pts[k].y)}}
    const wg=new THREE.BufferGeometry();wg.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));wg.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));wg.computeVertexNormals();const wmsh=new THREE.Mesh(wg,wm);wmsh.receiveShadow=true;scene.add(wmsh);
  }
  // buildings: every mapped footprint extruded to its mapped height (levels x 3.2 m when no height is tagged), regional colours, lit windows at night
  const PAL={MC:['#e8d6b8','#f0c9a0','#e9b8a6','#f3e4c8','#d9c7a0'],ES:['#e6d8bd','#d9c4a0','#efe4cf','#cdb48e'],IT:['#d9b98f','#e8d2a8','#c99a6b','#eadcc0'],JP:['#d8d8d4','#c8ccd0','#e6e4dc'],SG:['#c8d4dc','#dfe4e6','#b8c6cf'],AZ:['#d8c49a','#e6d6b2','#c9b083'],AE:['#e6dcc8','#f0e8d8'],QA:['#e6dcc8','#efe5d2'],BH:['#e4d6b8'],SA:['#e8dcc4','#d9c8a8'],MX:['#d9c2a2','#e8b88f','#c8a07a','#e4d4bc'],BR:['#d8cfc0','#c9b8a0','#e2d8c6','#bfae94']},pal=PAL[TRK.cc]||['#d4cfc6','#c8c2b6','#ddd8ce','#bfb8ab','#a9a6a0'];
  const fac=cnv(256,512,(q,w,h)=>{q.fillStyle='#ffffff';q.fillRect(0,0,w,h);for(let i=0;i<6000;i++){const c=200+rnd()*55|0;q.fillStyle='rgba('+c+','+c+','+c+',.35)';q.fillRect(rnd()*w,rnd()*h,2,2)}for(let y=0;y<8;y++)for(let x=0;x<4;x++){q.fillStyle='#2a2f38';q.fillRect(x*64+18,y*64+16,28,34);q.fillStyle='rgba(255,255,255,.18)';q.fillRect(x*64+18,y*64+16,28,4)}for(let y=0;y<8;y++){q.fillStyle='rgba(0,0,0,.08)';q.fillRect(0,y*64+56,w,5)}});
  const facE=cnv(256,512,(q,w,h)=>{q.fillStyle='#000';q.fillRect(0,0,w,h);for(let y=0;y<8;y++)for(let x=0;x<4;x++)if(rnd()<.38){q.fillStyle=rnd()<.8?'#ffd49a':'#cfe6ff';q.fillRect(x*64+20,y*64+18,24,30)}});
  const gl2=cnv(256,512,(q,w,h)=>{q.fillStyle='#6f8796';q.fillRect(0,0,w,h);for(let y=0;y<24;y++)for(let x=0;x<8;x++){const v=70+rnd()*60|0;q.fillStyle='rgb('+(v-20)+','+(v+5)+','+(v+25)+')';q.fillRect(x*32+1,y*21.3+1,30,19.3)}});
  const gl2E=cnv(256,512,(q,w,h)=>{q.fillStyle='#000';q.fillRect(0,0,w,h);for(let y=0;y<24;y++){const lit=rnd()<.4;for(let x=0;x<8;x++)if(lit?rnd()<.6:rnd()<.06){q.fillStyle='#ffe6b8';q.fillRect(x*32+3,y*21.3+3,26,15)}}});
  const shed=cnv(128,128,(q,w,h)=>{q.fillStyle='#ffffff';q.fillRect(0,0,w,h);for(let x=0;x<w;x+=6){q.fillStyle='rgba(0,0,0,.09)';q.fillRect(x,0,2,h)}});
  const seats=cnv(256,256,(q,w,h)=>{q.fillStyle='#3a3f4a';q.fillRect(0,0,w,h);const C=['#d23c3c','#2e6fd0','#f2f2f2','#f2c230','#3aa55a','#e8873a','#8e44ad'];for(let y=0;y<16;y++){q.fillStyle='#22262c';q.fillRect(0,y*16+12,w,4);for(let x=0;x<64;x++){q.fillStyle=rnd()<.75?C[(rnd()*C.length)|0]:'#5a6170';q.fillRect(x*4,y*16+3,3,8)}}});
  for(const t of[fac,facE,gl2,gl2E,shed,seats])t.wrapS=t.wrapT=THREE.RepeatWrapping;
  const MATS=[new THREE.MeshStandardMaterial({map:fac,emissive:0xffffff,emissiveMap:facE,emissiveIntensity:.8,roughness:.88,vertexColors:true}),
    new THREE.MeshStandardMaterial({map:gl2,emissive:0xffffff,emissiveMap:gl2E,emissiveIntensity:.9,roughness:.15,metalness:.6,vertexColors:true}),
    new THREE.MeshStandardMaterial({map:shed,roughness:.8,metalness:.15,vertexColors:true}),
    new THREE.MeshStandardMaterial({color:0xffffff,roughness:.92,vertexColors:true}),// roofs
    new THREE.MeshStandardMaterial({map:seats,roughness:.9,vertexColors:true})];// grandstands
  for(const m of MATS)m.side=THREE.DoubleSide;
  const GEO=[[],[],[],[],[]].map(()=>({p:[],u:[],c:[]})),col=new THREE.Color();let nB=0,nS=0;
  const trackSide=(x,z)=>{let bd=1e18,bj=0;const cx=Math.floor(x/TGC),cz=Math.floor(z/TGC);for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++){const L=TG.get((cx+a)+','+(cz+b));if(!L)continue;for(const j of L){const d=(PX[j]-x)**2+(PZ[j]-z)**2;if(d<bd){bd=d;bj=j}}}return{i:bj,s:Math.sign((x-PX[bj])*-Math.sin(HD[bj])+(z-PZ[bj])*Math.cos(HD[bj]))}};
  const blocked=(x,z,k,mh)=>{if(k===8&&mh>7)return false;if(!nearTrack(x,z,WALL+36))return false;if(nearTrack(x,z,WALL+2.5))return true;const sd=trackSide(x,z);return sd.s>0&&inPitRange(sd.i)};
  for(const b of E.b){const[k,h0,mh,r]=b;const pts=[];for(let q=0;q<r.length;q+=2)pts.push([gx(r[q]),gz(r[q+1])]);if(pts.length<3)continue;
    let cx=0,cz=0;for(const p of pts){cx+=p[0]/pts.length;cz+=p[1]/pts.length}
    let bad=blocked(cx,cz,k,mh);for(let q=0;q<pts.length&&!bad;q++){const a=pts[q],c2=pts[(q+1)%pts.length];if(blocked(a[0],a[1],k,mh)||blocked((a[0]+c2[0])/2,(a[1]+c2[1])/2,k,mh))bad=true}if(bad)continue;
    const y0=terrH(cx,cz)-.5,h=h0*S,tall=h>38&&(k===3||k===0||k===2),mi=k===6?4:k===4||k===5?2:tall?1:0,G1=GEO[mi],R=GEO[3];
    if(k===6)nS++;
    col.set(mi===4?'#ffffff':mi===1?'#ffffff':mi===2?(rnd()<.5?'#c9ccd0':'#a9b4bd'):pal[(rnd()*pal.length)|0]).multiplyScalar(.85+rnd()*.25);
    let u=0;const yb=y0+(mh>0?mh*S+.5:0),top=Math.max(yb+1,y0+.5+h),UW=mi===1?24:mi===4?16:12,VH=mi===1?86:mi===4?12:25.6;
    for(let q=0;q<pts.length;q++){const a=pts[q],c2=pts[(q+1)%pts.length],L=Math.hypot(c2[0]-a[0],c2[1]-a[1]);if(L<.05)continue;const u0=u/UW,u1=(u+L)/UW,v0=(yb-y0)/VH,v1=(top-y0)/VH;
      G1.p.push(a[0],yb,a[1],c2[0],yb,c2[1],c2[0],top,c2[1],a[0],yb,a[1],c2[0],top,c2[1],a[0],top,a[1]);G1.u.push(u0,v0,u1,v0,u1,v1,u0,v0,u1,v1,u0,v1);for(let t=0;t<6;t++)G1.c.push(col.r,col.g,col.b);u+=L}
    const v2=pts.map(p=>new THREE.Vector2(p[0],p[1]));let tri;try{tri=THREE.ShapeUtils.triangulateShape(v2,[])}catch(err){tri=[]}const cw2=THREE.ShapeUtils.isClockWise(v2);
    const rc=col.clone().multiplyScalar(mi===1?.55:.72);for(const t of tri)for(const kk of cw2?[t[0],t[1],t[2]]:[t[0],t[2],t[1]]){R.p.push(v2[kk].x,top,v2[kk].y);R.u.push(v2[kk].x/10,v2[kk].y/10);R.c.push(rc.r,rc.g,rc.b)}
    if(mh>0){for(const t of tri)for(const kk of cw2?[t[0],t[2],t[1]]:[t[0],t[1],t[2]]){R.p.push(v2[kk].x,yb,v2[kk].y);R.u.push(0,0);R.c.push(.3,.3,.32)}}
    nB++}
  GEO.forEach((G2,i)=>{if(!G2.p.length)return;const bg=new THREE.BufferGeometry();bg.setAttribute('position',new THREE.Float32BufferAttribute(G2.p,3));bg.setAttribute('uv',new THREE.Float32BufferAttribute(G2.u,2));bg.setAttribute('color',new THREE.Float32BufferAttribute(G2.c,3));bg.computeVertexNormals();
    const m=new THREE.Mesh(bg,MATS[i]);m.castShadow=m.receiveShadow=true;scene.add(m)});
  // trees: mapped forests filled at natural density, plus every individually mapped tree
  {const T=[],area=r=>{let a=0;for(let k=0;k<r.length;k+=2){const n=(k+2)%r.length;a+=r[k]*r[n+1]-r[n]*r[k+1]}return Math.abs(a)/2},inside=(r,x,y)=>{let c=false;for(let i=0,j=r.length-2;i<r.length;j=i,i+=2){const xi=r[i],yi=r[i+1],xj=r[j],yj=r[j+1];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c}return c};
    const tot=E.f.reduce((s,r)=>s+area(r),0),dens=Math.min(1/90,9000/Math.max(1,tot));
    for(const r of E.f){let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(let k=0;k<r.length;k+=2){x0=Math.min(x0,r[k]);x1=Math.max(x1,r[k]);y0=Math.min(y0,r[k+1]);y1=Math.max(y1,r[k+1])}
      const n=Math.round(area(r)*dens);for(let t=0,got=0;got<n&&t<n*4;t++){const x=x0+rnd()*(x1-x0),y=y0+rnd()*(y1-y0);if(!inside(r,x,y))continue;const X=gx(x),Z=gz(y);if(nearTrack(X,Z,WALL+5))continue;T.push([X,Z]);got++}}
    for(let k=0;k<E.t.length&&T.length<12000;k+=2){const X=gx(E.t[k]),Z=gz(E.t[k+1]);if(!nearTrack(X,Z,WALL+3))T.push([X,Z,1])}
    ENVTREES=T}
  window.__ENV={buildings:nB,stands:nS,trees:ENVTREES.length}}
