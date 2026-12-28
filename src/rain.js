// Falling rain, spray in the air is in the game script (tyreFx), drops on the camera lens or visor are in gfx.js. This file: the streaks.
// One box of drops travels with the camera and repeats in every direction, so there is rain wherever you look and the graphics chip does all the moving.
(()=>{
const BX=[34,20,34];
// X: {scene,camera,n}
function make(X){const n=X.n,g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,0,0,1,0,0,-1,1,0,1,1,0]),3));g.setIndex([0,1,2,2,1,3]);
  const s=new Float32Array(n*4);for(let i=0;i<n*4;i++)s[i]=Math.random();g.setAttribute('sd',new THREE.InstancedBufferAttribute(s,4));g.instanceCount=n;
  const U={uO:{value:new THREE.Vector3()},uD:{value:new THREE.Vector3(0,-.3,0)},uC:{value:new THREE.Vector3(1,1,1)},uA:{value:0},uPx:{value:.001}};
  const m=new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,side:THREE.DoubleSide,
    vertexShader:`#include <common>
attribute vec4 sd;uniform vec3 uO,uD;uniform float uPx,uA;varying float vA;varying vec2 vQ;
void main(){vec3 B=vec3(${BX.map(v=>v.toFixed(1)).join(',')});vec3 p=(fract(sd.xyz+uO)-.5)*B;
 float d=length(p),L=length(uD);vec3 dir=uD/max(L,1e-4),sideV=cross(dir,normalize(p+vec3(1e-4)));sideV/=max(length(sideV),1e-3);
 // a drop is about 2 mm wide; far ones are drawn a pixel wide and fainter instead of flickering
 float w=.0024+.0018*sd.w,wp=max(w,d*uPx*.6);
 vec3 q=p+sideV*position.x*wp+uD*(position.y-.5)*(.7+.6*sd.w);
 vQ=vec2(position.x,position.y);vA=uA*min(1.,w/wp*1.7)*smoothstep(.6,2.2,d)*(1.-smoothstep(11.,17.,d))*(.5+.5*sd.w);
 gl_Position=projectionMatrix*viewMatrix*vec4(cameraPosition+q,1.);}`,
    fragmentShader:`#include <common>
uniform vec3 uC;varying float vA;varying vec2 vQ;void main(){float a=vA*(1.-vQ.x*vQ.x)*smoothstep(0.,.3,vQ.y)*(1.-smoothstep(.7,1.,vQ.y));if(a<.004)discard;gl_FragColor=vec4(uC,a);
#include <tonemapping_fragment>
#include <encodings_fragment>
}`});
  m.userData.noHZ=true;m.fog=false;const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.renderOrder=5;o.visible=false;o.userData.noRefl=true;X.scene.add(o);
  const off=[0,0,0],v=new THREE.Vector3(),last=new THREE.Vector3(1e9,0,0);
  // rain 0..1, light: colour of a drop, open: 0 inside a tunnel, still: no movement (paused)
  return{mesh:o,tick(dt,rain,light,open,px){const c=X.camera.position,a=rain*open;o.visible=a>.02;if(!o.visible){last.copy(c);return}
    g.instanceCount=Math.max(8,Math.round(n*(.25+.75*rain)));
    if(dt>0){v.copy(c).sub(last).divideScalar(dt);if(v.length()>140)v.set(0,0,0)}last.copy(c);
    const f=[1.6,-8.5-1.5*rain,.8];// the wind leans it a little
    for(let k=0;k<3;k++){off[k]=(off[k]+(f[k]*dt-(dt>0?v.getComponent(k)*dt:0))/BX[k])%1;U.uO.value.setComponent(k,off[k]<0?off[k]+1:off[k])}
    U.uD.value.set(f[0]-v.x,f[1]-v.y,f[2]-v.z).multiplyScalar(-1/55);const L=U.uD.value.length();if(L>1.5)U.uD.value.multiplyScalar(1.5/L);
    U.uC.value.copy(light);U.uA.value=.42+.3*rain;U.uPx.value=px}}}
window.RAINFX={make};
})();
