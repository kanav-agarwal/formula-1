// ---------- procedural instancing: grass, spectators and trackside people drawn as GPU instances, in tiles that are made as the camera comes near and dropped behind it.
// F1INST(ctx) is called once, when the whole scene is built (before hzTess). ctx: see the call in vegas-f1.html. Positions are in the flat, unlifted world; the ground
// shader lifts every instance by the height at its anchor (attribute hzA), so people sit level with their stand and grass follows the hills.
(()=>{'use strict';
const LV={off:null,low:{g:[26,4],p:[75,.42]},med:{g:[42,7],p:[125,.58]},high:{g:[62,11],p:[190,.72]}};// g: grass reach (m), tufts per m2; p: people reach (m), share of seats taken
window.F1INST=X=>{const {scene,camera,SET,TOUCH,N,DS,PX,PZ,HD,HWI,WL_,WR_,PAV,GRS,SROW,MPOST,VIBE,Hs}=X;
const T={value:0},CP={value:new THREE.Vector2()},R={g:{value:60},p:{value:100}};
let seed=1;const sr=s=>{seed=(s*2654435761>>>0)||1},rn=()=>{seed^=seed<<13;seed>>>=0;seed^=seed>>>17;seed^=seed<<5;seed>>>=0;return seed/4294967296};
// ---- fewer triangles: the big static instance sets (trees, trunks, posts, blocks) are cut into squares, so the ones behind the camera or outside the shadow box are not drawn
const stat={split:[0,0],merged:[0,0]};
const splitInst=(o,cell)=>{const a=o.instanceMatrix.array,G=new Map();for(let k=0;k<o.count;k++){const q=Math.floor(a[k*16+12]/cell)+','+Math.floor(a[k*16+14]/cell);if(!G.has(q))G.set(q,[]);G.get(q).push(k)}if(G.size<2)return;
  const bs=o.geometry.boundingSphere||(o.geometry.computeBoundingSphere(),o.geometry.boundingSphere);
  for(const L of G.values()){const g=new THREE.BufferGeometry();g.setIndex(o.geometry.index);for(const n in o.geometry.attributes)g.setAttribute(n,o.geometry.attributes[n]);for(const q of o.geometry.groups)g.addGroup(q.start,q.count,q.materialIndex);
    const m=new THREE.InstancedMesh(g,o.material,L.length),b=new THREE.Box3(),v=new THREE.Vector3();let r=0;L.forEach((k,i)=>{m.instanceMatrix.array.set(a.subarray(k*16,k*16+16),i*16);b.expandByPoint(v.set(a[k*16+12],a[k*16+13],a[k*16+14]));for(const c of[0,4,8])r=Math.max(r,Math.hypot(a[k*16+c],a[k*16+c+1],a[k*16+c+2]))});
    if(o.instanceColor){m.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(L.length*3),3);L.forEach((k,i)=>m.instanceColor.array.set(o.instanceColor.array.subarray(k*3,k*3+3),i*3))}
    g.boundingSphere=b.getBoundingSphere(new THREE.Sphere());g.boundingSphere.radius+=r*(bs.radius+bs.center.length())+12;m.frustumCulled=true;m.customDepthMaterial=o.customDepthMaterial;m.castShadow=o.castShadow;m.receiveShadow=o.receiveShadow;m.renderOrder=o.renderOrder;m.userData=o.userData;scene.add(m);stat.split[1]++}
  scene.remove(o);stat.split[0]++};
for(const o of scene.children.slice()){if(!o.isInstancedMesh||o.count<300||!o.matrixWorld.equals(new THREE.Matrix4())||o.instanceMatrix.usage===THREE.DynamicDrawUsage)continue;const n=(o.geometry.index||o.geometry.attributes.position).count/3*o.count;if(n>8000)splitInst(o,n>1e5?600:1000)}
// ---- fewer draw calls: the tiers of the main stands were one mesh each; join those that share a material
for(const mat of SROW.m||[]){const L=scene.children.filter(o=>o.isMesh&&!o.isInstancedMesh&&o.material===mat&&!o.children.length&&!o.geometry.index&&!o.geometry.attributes.color&&o.geometry.attributes.uv);if(L.length<2)continue;
  const g=new THREE.BufferGeometry();for(const n of['position','normal','uv']){const z=n==='uv'?2:3,A=new Float32Array(L.reduce((s,o)=>s+o.geometry.attributes[n].array.length,0));let k=0;for(const o of L){A.set(o.geometry.attributes[n].array,k);k+=o.geometry.attributes[n].array.length}g.setAttribute(n,new THREE.BufferAttribute(A,z))}
  const m=new THREE.Mesh(g,mat);m.castShadow=L[0].castShadow;m.receiveShadow=L[0].receiveShadow;for(const o of L){scene.remove(o);o.geometry.dispose()}scene.add(m);stat.merged[0]+=L.length;stat.merged[1]++}
// ---- shapes
const shape=()=>{const p=[],n=[],c=[];return{p,n,c,quad(a,b,d,e,part,nr){const u=new THREE.Vector3().subVectors(b,a),v=new THREE.Vector3().subVectors(d,a),w=nr||u.cross(v).normalize();for(const q of[a,b,d,a,d,e]){p.push(q.x,q.y,q.z);n.push(w.x,w.y,w.z);c.push(...part)}},
  box(x0,x1,y0,y1,z0,z1,part,skip,tp){tp=tp||0;const V=(x,y,z)=>new THREE.Vector3(x,y,z<0&&y===y1&&tp?z+tp:y===y1&&tp?z-tp:z),A=V(x0,y0,z0),B=V(x1,y0,z0),C=V(x1,y0,z1),D=V(x0,y0,z1),E=V(x0,y1,z0),F=V(x1,y1,z0),G=V(x1,y1,z1),H=V(x0,y1,z1);
    this.quad(B,F,G,C,part);this.quad(A,E,F,B,part);this.quad(C,G,H,D,part);if(!/t/.test(skip||''))this.quad(E,H,G,F,part);if(!/b/.test(skip||''))this.quad(D,H,E,A,part)},
  geo(){return[new THREE.Float32BufferAttribute(p,3),new THREE.Float32BufferAttribute(n,3),new THREE.Float32BufferAttribute(c,3)]}}};
// a seated person facing +x, feet at 0: part 0 shirt, 1 legs, 2 skin, 3 hair or cap, 4 arms (second number: which side)
const MAN=(()=>{const s=shape();s.box(-.13,.11,.42,.96,-.21,.21,[0,0,0],'',.04);s.box(-.05,.42,.36,.5,-.17,.17,[1,0,0],'b');s.box(.3,.42,0,.4,-.16,.16,[1,1,0],'tb');s.box(-.08,.11,1.0,1.2,-.085,.085,[2,0,0],'t');s.box(-.11,.12,1.17,1.27,-.1,.1,[3,0,0],'',.03);
  for(const k of[-1,1])s.box(-.04,.05,.5,.9,k*.25-.045,k*.25+.045,[4,k,0],'t');return s.geo()})();
const TUFT=(()=>{const p=[],n=[],c=[];sr(77);for(let k=0;k<15;k++){const a=k*2.4+rn()*.5,r=.02+.16*Math.sqrt(rn()),x=Math.cos(a*1.7)*r,z=Math.sin(a*1.7)*r,w=.0035+rn()*.0025,h=.6+rn()*.55,l=(.03+rn()*.09),dx=Math.cos(a),dz=Math.sin(a);
    p.push(x-dz*w,0,z+dx*w,x+dz*w,0,z-dx*w,x+dx*l,h,z+dz*l);for(let q=0;q<3;q++)n.push(0,1,0);c.push(0,k/15,0,0,k/15,0,1,k/15,0)}return[new THREE.Float32BufferAttribute(p,3),new THREE.Float32BufferAttribute(n,3),new THREE.Float32BufferAttribute(c,3)]})();
// ---- materials: ordinary lit materials whose vertex shader places the instance itself (so shadows, fog, night light and the hill shader all still apply)
const mat=(k,side,pars,col,nor,pos)=>{const m=new THREE.MeshLambertMaterial({vertexColors:true,side});m.defines=Object.assign({},m.defines,{HZA:''});const HZ=!!X.HZON;
  m.onBeforeCompile=s=>{s.uniforms.uT=T;s.uniforms.uCP=CP;s.uniforms.uR=R[k];s.vertexShader='uniform float uT,uR;uniform vec2 uCP;attribute vec4 aP,aC,aK;\n'+(HZ?'':'attribute vec2 hzA;\n')+pars+s.vertexShader.replace('#include <color_vertex>','#include <color_vertex>\n'+col).replace('#include <beginnormal_vertex>',nor).replace('#include <begin_vertex>',pos);
    s.fragmentShader=s.fragmentShader.replace(/\( gl_FrontFacing \)/g,'( true )')};m.customProgramCacheKey=()=>'inst'+k+(HZ?'h':'');return m};
const FADE='float ds=distance(aP.xz,uCP);';
const PM=mat('p',THREE.FrontSide,`vec2 iR(vec2 v,float a){float c=cos(a),s=sin(a);return vec2(c*v.x-s*v.y,s*v.x+c*v.y);}
`,`{float pt=color.r;vec3 sk=aK.x<.33?vec3(.88,.7,.58):aK.x<.66?vec3(.72,.5,.37):vec3(.42,.28,.2);vColor=pt<.5?aC.rgb:pt<1.5?mix(vec3(.1,.12,.2),vec3(.36,.33,.3),aK.w)*(color.g>.5?.8:1.):pt<2.5?sk:pt<3.5?(aK.z>.55?mix(aC.rgb,vec3(.85),step(.8,aK.z)):mix(vec3(.08,.06,.05),vec3(.45,.33,.18),aK.z)):mix(aC.rgb,sk,step(.5,aK.w));}`,
`vec3 objectNormal=vec3(normal);{objectNormal.xz=iR(objectNormal.xz,aP.w);}`,
`vec3 transformed=position;{${FADE}float sc=1.-smoothstep(uR*(.62+.3*aC.a),uR*(.7+.3*aC.a),ds),st=step(.5,aK.y),pt=color.r,wv=step(.9,aK.z)+st*step(.6,aK.w),ph=aC.a*40.,t=uT*(2.2+aK.w*2.);
 if(st>.5){if(pt>.5&&pt<1.5){transformed.x=color.g>.5?transformed.x-.36:clamp(transformed.x,-.06,.1);if(color.g<.5)transformed.y=transformed.y>.45?.86:.38;}else transformed.y+=.4;}
 if(pt>3.5){float up=clamp(wv,0.,1.);if(up>.5){float y=transformed.y-.9-st*.4,sw=sin(t*2.+ph)*.35;transformed.y=.9+st*.4-y;transformed.z+=color.g*.0-y*sw;transformed.x+=.08;}else transformed.x+=(.9+st*.4-transformed.y)*.35;}
 transformed.y+=st*max(0.,sin(t*2.6+ph))*.05*step(.5,wv);transformed.x+=sin(uT*.6+ph)*.03*transformed.y;
 transformed*=(.9+.2*aK.w)*sc;transformed.xz=iR(transformed.xz,aP.w+sin(uT*.35+ph)*.18);transformed+=aP.xyz;}`);
const GM=mat('g',THREE.DoubleSide,'',`vColor=aC.rgb*mix(.62,1.22+.25*color.g,color.r);`,`vec3 objectNormal=vec3(0.,1.,0.);`,
`vec3 transformed=position;{${FADE}float sc=1.-smoothstep(uR*(.3+.6*aC.a),uR*(.42+.58*aC.a),ds),c=cos(aP.w),s=sin(aP.w),w=1.+ds*.02;transformed*=vec3(aK.y*3.*w,aK.x,aK.y*3.*w)*sc;transformed.xz=vec2(c*transformed.x-s*transformed.z,s*transformed.x+c*transformed.z);
 transformed.xz+=vec2(sin(uT*1.7+aP.x*.35),sin(uT*1.3+aP.z*.4))*.16*transformed.y*color.r;transformed+=aP.xyz;}`);
const mesh=(S,M,P,C,K,A,n,c,r)=>{const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',S[0]);g.setAttribute('normal',S[1]);g.setAttribute('color',S[2]);const I=(k,a,z,nm)=>g.setAttribute(k,new THREE.InstancedBufferAttribute(a.subarray(0,n*z),z,nm));
  I('aP',P,4,false);I('aC',C,4,true);I('aK',K,4,true);I('hzA',A,2,false);g.instanceCount=n;g.boundingSphere=new THREE.Sphere(c,r);const m=new THREE.Mesh(g,M);m.receiveShadow=true;m.matrixAutoUpdate=false;m.userData.inst=1;scene.add(m);return m};
const hexs=l=>l.map(h=>{const v=parseInt(h.slice(1),16);return[v>>16,v>>8&255,v&255]});
const WEAR=hexs(['#e9e6df','#d8d2c6','#20242c','#3a4250','#8c2b2b','#274b8c','#c9a23a','#5f7a4a','#7a5a86','#c96f2f','#6f8fb0','#b8b0a4']),FANS=VIBE.fans?hexs(VIBE.fans):hexs(['#c8202a','#1f4fb0','#f0f0f0','#ff8000','#0f8a6a','#1b2350']);
// ---- people tiles: rows of seats, and groups standing at the fence. A row: [x1,z1,x2,z2,y,facing x,facing z,anchor x,anchor z] (no anchor: it follows the ground), plus kind (1 standing group, 2 marshals)
const PT=new Map(),GT=[];
const addRow=q=>{const L=Math.hypot(q[2]-q[0],q[3]-q[1]),n=Math.max(1,Math.round(L/30));for(let k=0;k<n;k++){const a=k/n,b=(k+1)/n,r=[q[0]+(q[2]-q[0])*a,q[1]+(q[3]-q[1])*a,q[0]+(q[2]-q[0])*b,q[1]+(q[3]-q[1])*b,...q.slice(4)],x=(r[0]+r[2])/2,z=(r[1]+r[3])/2,K=Math.floor(x/48)+','+Math.floor(z/48);
  let t=PT.get(K);if(!t)PT.set(K,t={x:0,z:0,y:0,rows:[],m:null,id:PT.size+1});t.rows.push(r);t.x+=x;t.z+=z;t.y+=r[4]}};
for(const q of SROW)if(!X.nearWall((q[0]+q[2])/2,(q[1]+q[3])/2,0))addRow(q);
{// people standing behind the fence on the outside of corners and here and there along the straights, where the real map leaves the ground free
  const free=(x,z,i,s,o)=>o<X.MAPD[s>0?1:0][i]-1.5&&!X.nearWall(x,z,1.6)&&!X.onPitRoad(x,z,11)&&!X.inTS(x,z)&&!X.ENVB.some(b=>(b[0]-x)**2+(b[1]-z)**2<(b[2]+1)**2);
  if(X.GRASS)for(let i=60;i<N-230;i+=5)for(const s of[-1,1]){sr(i*7+s+3);if(X.XING[i]||X.INTUN[i]||X.pitOn(i,s)||X.STANDS.some(q=>q[2]===s&&((i-q[0]+N+12)%N)<q[1]-q[0]+24))continue;const oc=X.OUTS[s>0?1:0][i];if(rn()>(oc>.3?.5:.1))continue;
    const o=(s>0?WR_:WL_)[i]+2.6+rn()*2.5,rx=-Math.sin(HD[i])*s,rz=Math.cos(HD[i])*s,x=PX[i]+rx*o,z=PZ[i]+rz*o;if(!free(x,z,i,s,o)||!free(x+rx*3,z+rz*3,i,s,o+3))continue;const h=2+rn()*3,c=Math.cos(HD[i])*h,d=Math.sin(HD[i])*h;addRow([x-c,z-d,x+c,z+d,X.terrH(x,z),-rx,-rz,null,null,1])}
  for(const [j,sd,w] of MPOST||[]){const o=w+1.35,rx=-Math.sin(HD[j])*sd,rz=Math.cos(HD[j])*sd,x=PX[j]+rx*o,z=PZ[j]+rz*o;if(X.nearWall(x,z,.7)||X.onPitRoad(x,z,8))continue;const c=Math.cos(HD[j])*1.6,d=Math.sin(HD[j])*1.6;addRow([x-c,z-d,x+c,z+d,X.terrH(x,z),-rx,-rz,null,null,2])}}
for(const t of PT.values()){const n=t.rows.length;t.x/=n;t.z/=n;t.y/=n;t.r=0;for(const q of t.rows)t.r=Math.max(t.r,Math.hypot(q[0]-t.x,q[1]-t.z),Math.hypot(q[2]-t.x,q[3]-t.z),Math.abs(q[4]-t.y))}
const buildP=(t,D)=>{let cap=0;for(const q of t.rows)cap+=Math.ceil(Math.hypot(q[2]-q[0],q[3]-q[1])/.5)+4;const P=new Float32Array(cap*4),C=new Uint8Array(cap*4),K=new Uint8Array(cap*4),A=new Float32Array(cap*2);let n=0;sr(t.id*131+7);
  for(const q of t.rows){const L=Math.hypot(q[2]-q[0],q[3]-q[1]),kd=q[9]||0,m=kd===2?2:kd?Math.round(L*1.3):Math.floor(L/.56),yw=Math.atan2(q[6],q[5]),gap=kd?0:rn()*6;for(let k=0;k<m&&n<cap;k++){
      const u=(k+.5)/m,al=u*L;if(!kd&&(rn()>D||Math.abs((al+gap)%13-6.5)>5.9)){rn();continue}// free seats and stairways
      const j=kd===1?rn()*2.6-.3:(rn()-.5)*.12,s=kd===1?rn():u+(rn()-.5)*.1/L,x=q[0]+(q[2]-q[0])*s-q[5]*j,z=q[1]+(q[3]-q[1])*s-q[6]*j,c=kd===2?[240,110,20]:rn()<.5?FANS[rn()*FANS.length|0]:WEAR[rn()*WEAR.length|0],b=.7+rn()*.3,w=n*4;
      P[w]=x;P[w+1]=q[4];P[w+2]=z;P[w+3]=yw+(rn()-.5)*.5;for(let e=0;e<3;e++)C[w+e]=c[e]*b;C[w+3]=rn()*255;K[w]=rn()*255;K[w+1]=kd||rn()<.1?255:0;K[w+2]=rn()*(kd===2?190:255);K[w+3]=rn()*255;A[n*2]=q[7]==null?x:q[7];A[n*2+1]=q[7]==null?z:q[8];n++}}
  if(!n)return null;return mesh(MAN,PM,P,C,K,A,n,new THREE.Vector3(t.x,t.y,t.z),t.r+9)};
// ---- grass tiles: 24 m of verge on one side, between the paved strip (or the gravel) and the wall
const GL=12,gr=VIBE.gr||[1,1,1],gc=[.31*.698*gr[0],.44*.71*gr[1],.19*.588*gr[2]].map(v=>v*255*1.02);
if(X.GRASS)for(let i=0;i+GL<=N;i+=GL)for(const s of[-1,1]){const j=i+(GL>>1),W=(s>0?WR_:WL_)[j];GT.push({i,s,x:PX[j]-Math.sin(HD[j])*s*W*.8,z:PZ[j]+Math.cos(HD[j])*s*W*.8,r:14+W*.5,m:null})}
const lim=(i,s)=>{const k=s>0?1:0,W=(s>0?WR_:WL_)[i];if(X.XR[i]||X.XING[i]||X.BRGU[i]||X.INTUN[i]||X.pitOn(i,s))return null;let a=HWI[i]+PAV[k][i]+.18;if(GRS[k][i])a=Math.max(HWI[i]+PAV[k][i]+.7,Math.min(W-.8,HWI[i]+PAV[k][i]+22))+.15;return W-.12-a>.25?[a,W-.12]:null};
const buildG=(t,D)=>{sr(t.i*31+t.s+9);const pit=X.onPitRoad(t.x,t.z,t.r+12);const Q=[];let cap=0;for(let k=0;k<GL;k++){const i=(t.i+k)%N,j=(i+1)%N,a=lim(i,t.s),b=lim(j,t.s);if(!a||!b){Q.push(null);continue}const w=Math.min(a[1]-a[0],b[1]-b[0]),n=Math.round(DS*(Math.min(w,11)*D*.8+5.));Q.push([i,j,a,b,n]);cap+=n}
  if(!cap)return null;const P=new Float32Array(cap*4),C=new Uint8Array(cap*4),K=new Uint8Array(cap*4),A=new Float32Array(cap*2);let n=0;
  for(const q of Q)if(q){const [i,j,a,b,m]=q;for(let k=0;k<m;k++){const f=rn(),lo=a[0]+(b[0]-a[0])*f,hi=Math.min(a[1]+(b[1]-a[1])*f,a[1]+1,b[1]+1),tall=k<9,o=(tall?hi-Math.pow(rn(),2)*.45*Math.min(1,hi-lo):lo+(hi-lo)*Math.pow(rn(),1.5))*t.s;
      const x=PX[i]+(PX[j]-PX[i])*f-(Math.sin(HD[i])*(1-f)+Math.sin(HD[j])*f)*o,z=PZ[i]+(PZ[j]-PZ[i])*f+(Math.cos(HD[i])*(1-f)+Math.cos(HD[j])*f)*o,p=.5+.5*Math.sin(x*.31+Math.sin(z*.17)*2)*Math.cos(z*.27),h=tall?.14+rn()*.2:.055+p*.06+rn()*.035,b2=.82+rn()*.34,dry=rn()<.12?1:0,w=n*4;if(pit&&X.onPitRoad(x,z,5.5))continue;
      P[w]=x;P[w+1]=0;P[w+2]=z;P[w+3]=rn()*6.283;C[w]=Math.min(255,gc[0]*b2*(1+dry*.5));C[w+1]=Math.min(255,gc[1]*b2*(1+dry*.12));C[w+2]=Math.min(255,gc[2]*b2*(1+dry*.3));C[w+3]=rn()*255;K[w]=h*255;K[w+1]=(.33+rn()*.3)*255;K[w+2]=0;K[w+3]=0;A[n*2]=x;A[n*2+1]=z;n++}}
  if(!n)return null;return mesh(TUFT,GM,P,C,K,A,n,new THREE.Vector3(t.x,.2,t.z),t.r+6)};
// ---- each frame: move the clock; ten times a second make the nearest missing tiles (a few at a time) and drop the far ones
const drop=t=>{if(t.m&&t.m!==1){scene.remove(t.m);t.m.geometry.dispose()}t.m=null};let last=-1e9,lv='';
const level=()=>{const d=SET.dens||'auto';return d!=='auto'?d:SET.gfx==='perf'?'off':SET.gfx==='bal'?(TOUCH?'low':'med'):TOUCH?'med':'high'};
const sweep=(L,rad,D,mk,max)=>{const cx=camera.position.x,cz=camera.position.z,miss=[];for(const t of L){const d=Math.hypot(t.x-cx,t.z-cz)-t.r;if(d<rad){if(!t.m)miss.push([d,t])}else if(t.m&&d>rad+40)drop(t)}
  miss.sort((a,b)=>a[0]-b[0]);const t0=performance.now();for(let k=0;k<miss.length&&(k<max||miss[k][0]<rad*.4)&&performance.now()-t0<6;k++)miss[k][1].m=mk(miss[k][1],D)||1};
return{stat,PT,GT,level,reset(){last=-1e9},tick(){const l=level(),V=LV[l],now=performance.now();if(l!==lv){for(const t of PT.values())drop(t);for(const t of GT)drop(t);lv=l;last=-1e9;if(V){R.g.value=V.g[0];R.p.value=V.p[0]}}if(!V)return;T.value=now/1000%10000;CP.value.set(camera.position.x,camera.position.z);if(now-last<(last<0?0:60))return;last=now;
  sweep(GT,V.g[0],V.g[1],buildG,3);sweep(PT.values(),V.p[0],V.p[1],buildP,2)}}};
})();
