# scans every triangle in the scene (walls, fences, signs, buildings, instanced objects) between 0.3 m and 4.5 m above the road
# and lists anything that stands on the racing surface: python twalls.py ids|all [margin m]
import sys;from h import *
from tids import ALL
JS=r"""(M)=>__t.ev(`(()=>{const M=${M};const C=8,G=new Map(),K=(a,b)=>a*100003+b;for(let i=0;i<N;i++){const k=K(Math.floor(PX[i]/C),Math.floor(PZ[i]/C));if(!G.has(k))G.set(k,[]);G.get(k).push(i)}
const near=(x,z,up)=>{const a=Math.floor(x/C),b=Math.floor(z/C);let bd=1e9,bi=-1;for(let p=-2;p<=2;p++)for(let q=-2;q<=2;q++){const L=G.get(K(a+p,b+q));if(L)for(const j of L){if(up!==undefined&&!!BRGU[j]!==up)continue;const d=(PX[j]-x)**2+(PZ[j]-z)**2;if(d<bd){bd=d;bi=j}}}return bi<0?null:[bi,Math.sqrt(bd)]};
const skip=new Set();for(const c of [car].concat(ai))for(const v of Object.values(c))if(v&&v.isObject3D)skip.add(v);scene.children.forEach(g=>{if(Math.hypot(g.position.x-car.x,g.position.z-car.z)<.5)skip.add(g)});if(typeof SCC!=='undefined'&&SCC)skip.add(SCC.m);
const out=[];const A=new THREE.Vector3(),B2=new THREE.Vector3(),D=new THREE.Vector3(),IM=new THREE.Matrix4(),W=new THREE.Matrix4();scene.updateMatrixWorld(true);
scene.children.forEach((top,ti)=>{if(skip.has(top))return;top.traverse(m=>{if(!m.isMesh||!m.geometry||!m.geometry.attributes.position)return;let v=m;while(v){if(!v.visible)return;v=v.parent}
 const p=m.geometry.attributes.position,ix=m.geometry.index,n=ix?ix.count:p.count,inst=m.isInstancedMesh?m.count:1;const hits=new Map();
 for(let q=0;q<inst;q++){if(m.isInstancedMesh){m.getMatrixAt(q,IM);W.multiplyMatrices(m.matrixWorld,IM);if(!near(W.elements[12],W.elements[14])&&n<3000)continue}else W.copy(m.matrixWorld);
 for(let t=0;t+2<n;t+=3){const g=o=>ix?ix.getX(t+o):t+o;A.fromBufferAttribute(p,g(0)).applyMatrix4(W);B2.fromBufferAttribute(p,g(1)).applyMatrix4(W);D.fromBufferAttribute(p,g(2)).applyMatrix4(W);
  const lo=Math.min(A.y,B2.y,D.y),hi=Math.max(A.y,B2.y,D.y),up=lo>500,Y0=up?1000:0;if(up){A.y-=1000;B2.y-=1000;D.y-=1000}if(hi-Y0<.3||lo-Y0>4.5)continue;
  const L=Math.max(Math.hypot(A.x-B2.x,A.z-B2.z),Math.hypot(A.x-D.x,A.z-D.z),Math.hypot(D.x-B2.x,D.z-B2.z)),S=Math.min(60,Math.max(2,Math.ceil(L/1.2)));
  for(let a=0;a<=S;a++)for(let b=0;a+b<=S;b++){const u=a/S,w=b/S,r=1-u-w,y=A.y*r+B2.y*u+D.y*w;if(y<.3||y>4.5)continue;const x=A.x*r+B2.x*u+D.x*w,z=A.z*r+B2.z*u+D.z*w,e=near(x,z,up);if(!e)continue;const dd=HWI[e[0]]+M-e[1];if(dd>0){const o=hits.get(e[0]);if(!o||dd>o)hits.set(e[0],dd)}}}}
 if(hits.size){const ks=[...hits.keys()].sort((a,b)=>a-b),R=[];let s=ks[0],e=s,mx=hits.get(s);for(const k of ks.slice(1).concat([1e9])){if(k-e>6){R.push([s,e,+mx.toFixed(1)]);s=k;mx=0}e=k;mx=Math.max(mx,hits.get(k)||0)}
  out.push([ti,m.name||top.name||'',m.geometry.type+(m.isInstancedMesh?'*':''),'#'+(m.material.color?m.material.color.getHexString():(m.material[0]&&m.material[0].color.getHexString())||'?'),m===WALLM?'wall':m.material===WALLM?'WALL':'',R.length,R.slice(0,12).map(r=>r.join('/')).join(' ')])}})});
 let gaps=0;for(let i=0;i<N;i++)if(Math.min(WL_[i],WR_[i])<HWI[i]+.9)gaps++;return [gaps,out]})()`)"""
async def main(b):
    ids=ALL if sys.argv[1]=='all' else sys.argv[1]
    for t in ids.split(','):
        pg=await load(b,t,'race',{'gridN':1,'laps':3,'form':False})
        r=await pg.evaluate(JS,float(sys.argv[2]) if len(sys.argv)>2 else 0.)
        print('==',t,'walls tighter than 0.9 m:',r[0]);[print('  ',*x) for x in r[1]];sys.stdout.flush();await pg.close()
run(main)
