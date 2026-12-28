// Wet track: a film of water, puddles and a drier racing line, with planar reflections of the cars, walls, trees, buildings and lights.
// The reflected picture is the same view with every point turned upside down about the road before the hills lift it (rfY), so reflections follow the
// ground and always meet things where they touch it. The mark for "draw upside down" is a tiny number in the projection matrix, so no material needs a uniform.
// Needs gfx.js (its HDR pipeline). Nothing here runs, and no shader contains any of it, unless the track is wet.
(()=>{
const MARK=1e-7,V2=THREE.Vector2;
const GL_Y='float rfY(float y){return projectionMatrix[0][1]>0.?(y>500.?2000.-max(y,1000.):-max(y,0.)):y;}\n';
// circuits without hills have no lifting code to hook into: put the turn in three's own chunk
function flat(){THREE.ShaderChunk.project_vertex+=`
if(projectionMatrix[0][1]>0.){vec4 rfW=vec4(transformed,1.);
#ifdef USE_INSTANCING
rfW=instanceMatrix*rfW;
#endif
rfW=modelMatrix*rfW;rfW.y=-max(rfW.y,0.);mvPosition=viewMatrix*rfW;gl_Position=projectionMatrix*mvPosition;}
`}
const U={rfT:{value:null},rfPx:{value:new V2(1,1)},rfOn:{value:0},rfL:{value:null},rfN:{value:1},rfW:{value:1},rfF:{value:1},rfD:{value:.5},rfR:{value:0},rfC:{value:0}};// rfF: film of water 0..1, rfW: how full the puddles are, rfD: how dry the racing line is, rfR: rain falling, rfC: clock
const PARS=`
#ifdef WET
varying vec3 vRW;uniform sampler2D rfT,rfL;uniform vec2 rfPx;uniform float rfOn,rfN,rfW,rfF,rfD,rfR,rfC;float wF=0.,wP=0.;
float rH(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float rN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(rH(i),rH(i+vec2(1.,0.)),f.x),mix(rH(i+vec2(0.,1.)),rH(i+vec2(1.,1.)),f.x),f.y);}
// wF: how wet (0 dry, 1 a film of water), wP: standing water. It gathers in the hollows and at the edges; the cars keep the racing line drier
void wetAt(vec2 uv){vec2 p=vRW.xz;float far=length(vViewPosition),n=rN(p*.1)*.55+rN(p*.29+9.)*.29+rN(p*.9+3.)*.16*(1.-smoothstep(60.,140.,far)),dry=0.,edge=0.,cov=0.;
#ifdef WETROAD
 vec4 t=texture2D(rfL,vec2(uv.y/rfN,.5));float hw=t.g*16.,x=(uv.x*2.-1.)*hw,d=abs(x-(t.r*2.-1.)*hw);cov=t.b;dry=exp(-d*d/3.4);edge=smoothstep(.55,1.,abs(x)/max(hw,1.));
#endif
 float e=.035+far*.0006;wP=smoothstep(.6-e,.6+e,n+.07*edge-(.1+.2*rfD)*dry+(rfW-1.)*.3)*min(1.,rfF*1.5);wF=clamp(rfF*(.9-rfD*dry)+wP,0.,1.);if(vRW.y<-.25)wP=0.;wF*=1.-cov;wP*=1.-cov;}
// rings where drops land: one drop per cell and beat, on a grid that shifts each time
vec2 rRip(vec2 p,float s){p*=s;vec2 i=floor(p);float h=rH(i+7.),t=rfC*(1.3+h*.4)+h,k=floor(t);t-=k;vec2 c=.5+.28*vec2(rH(i+k*1.7)-.5,rH(i+k*2.3+5.)-.5)*2.,d=fract(p)-c;float r=length(d),q=(r-t*.42)*26.;return d/max(r,.01)*sin(q)*exp(-q*q*.12)*(1.-t)*step(1.-rfR,rH(i+k*3.1));}
vec3 wetMix(vec3 col,vec3 N,vec3 gN){vec3 V=normalize(vViewPosition);float nv=clamp(dot(gN,V),0.,1.),F=.02+.98*pow(1.-nv,5.);
 vec3 rN2=normalize(mix(gN,N,.12*(1.-wP)));vec2 uv=gl_FragCoord.xy*rfPx+(N.xy-gN.xy)*mix(.03,.0025+.02*rfR,wP);vec4 r=vec4(0.);
 if(rfOn>.5&&vRW.y>-.25){float sp=mix(.05,.003,wP),lod=mix(3.2,.4,wP);
  // rough wet asphalt smears a light into a long streak toward the viewer; standing water is a mirror
  r=texture2DLodEXT(rfT,uv,lod)*.34+(texture2DLodEXT(rfT,uv+vec2(0.,sp*.45),lod)+texture2DLodEXT(rfT,uv-vec2(0.,sp*.45),lod))*.21+(texture2DLodEXT(rfT,uv+vec2(0.,sp),lod+.6)+texture2DLodEXT(rfT,uv-vec2(0.,sp),lod+.6))*.12;}
 vec3 sky=vec3(0.);
#ifdef USE_ENVMAP
 sky=getLightProbeIndirectRadiance(V,rN2,mix(.38,.06,wP),maxMipLevel)/max(envMapIntensity,.01);
#endif
 return mix(col,min(r.rgb,vec3(14.))+sky*(1.-min(r.a,1.)),F*wF*mix(.62,1.,wP));}
#endif
`;
const MATS=[],DULL=[];let on=false,Rn=null,X=null;
// road: also carries the racing line. Called once per material, after everything else that changes its shader
function wet(m,road){if(!m||m.userData.rfw)return;m.userData.rfw=1;const own=Object.prototype.hasOwnProperty.call(m,'onBeforeCompile'),pre=m._obc||(own?m.onBeforeCompile:null),id='wet'+MATS.length+(m._obc?'|hz':'');MATS.push([m,road]);
  m.onBeforeCompile=(s,r)=>{if(pre)pre(s,r);if(!on)return;Object.assign(s.uniforms,U);
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vRW;').replace('#include <begin_vertex>','#include <begin_vertex>\nvRW=(modelMatrix*vec4(transformed,1.)).xyz;if(vRW.y>500.)vRW.y-=1000.;');
    s.fragmentShader=s.fragmentShader.replace('#include <clipping_planes_pars_fragment>','#include <clipping_planes_pars_fragment>\n'+PARS)
      .replace('#include <alphamap_fragment>','wetAt(vUv);diffuseColor.rgb*=mix(1.,.7,wF);\n#include <alphamap_fragment>')
      .replace('#include <normal_fragment_begin>','roughnessFactor=mix(roughnessFactor,.42,wF*.8);roughnessFactor=mix(roughnessFactor,.12,wP);\n#include <normal_fragment_begin>')
      .replace('#include <clearcoat_normal_fragment_begin>','vec3 wN=normal;normal=normalize(mix(normal,geometryNormal,wP));if(rfR>.01&&length(vViewPosition)<34.){vec2 rp=(rRip(vRW.xz,3.1)+rRip(vRW.zx+4.3,4.7))*wF*(1.-smoothstep(16.,34.,length(vViewPosition)));vec3 rw=(viewMatrix*vec4(rp.x,0.,rp.y,0.)).xyz;wN=normalize(wN+rw*(.5+wP));normal=normalize(normal+rw*.35);}\n#include <clearcoat_normal_fragment_begin>')
      .replace('#include <aomap_fragment>','#include <aomap_fragment>\ntotalEmissiveRadiance*=mix(1.,.5,wF);reflectedLight.indirectSpecular*=1.-wF;reflectedLight.directSpecular*=1.-max(wP,wF*.6);')
      .replace('gl_FragColor = vec4( outgoingLight','outgoingLight=wetMix(outgoingLight,wN,geometryNormal);\n\tgl_FragColor = vec4( outgoingLight')};
  m.customProgramCacheKey=()=>id+(on?'W':'')}
const dull=(m,k)=>{DULL.push([m,k,m.opacity]);return m};// rubber marks: mostly washed away
// x: {scene,camera,N,DS,line(i),half(i),cover(i),bridge(),Hs(x,z),q()}
function init(R,x){Rn=R;X=x;const N=x.N,a=new Uint8Array(N*4);for(let i=0;i<N;i++){const h=x.half(i);a[i*4]=255*Math.max(0,Math.min(1,.5+.5*x.line(i)/h));a[i*4+1]=255*h/16;a[i*4+2]=x.cover(i)?255:0;a[i*4+3]=255}
  const t=new THREE.DataTexture(a,N,1,THREE.RGBAFormat);t.wrapS=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;U.rfL.value=t;U.rfN.value=N*x.DS/20;
  const gl=R.getContext(),ff=gl.frontFace.bind(gl);last=gl.CCW;gl.frontFace=m=>{last=m;ff(inv?(m===gl.CW?gl.CCW:gl.CW):m)};flipGL=v=>{inv=v;gl.frontFace(last)};apply()}
let last=0,inv=false,flipGL=null;
// called whenever the weather or the time of day is set
function apply(){if(!X)return;const w=X.wet();if(w===on)return;on=w;for(const [m,road] of MATS){m.defines=Object.assign({},m.defines);delete m.defines.WET;delete m.defines.WETROAD;if(w){m.defines.WET='';if(road)m.defines.WETROAD=''}m.needsUpdate=true}
  for(const [m,k,o] of DULL)m.opacity=o*(w?k:1);if(!w&&RT){RT.dispose();RT=null;U.rfT.value=null;U.rfOn.value=0}}

// ---- the reflected picture
let RT=null,C2=null,HID=[],scan=0;const Q=[null,[.34,260],[.5,800],[.75,3000]];
const bx=new THREE.Box3(),sp=new THREE.Sphere(),v3=new THREE.Vector3(),col0=new THREE.Color(),black=new THREE.Color(0);
// things that lie on the ground (they would cover their own reflections), the sky and the terrain are left out; the sky is added in the road's shader
function hidden(o){if(o.userData.rf!==undefined&&o.userData.rfg===o.geometry)return o.userData.rf;let h=0;const m=[].concat(o.material)[0];
  if(o.isPoints||o.isLine||o.userData.noRefl||m&&(m.userData.noHZ||m.isShaderMaterial))h=1;else if(o.geometry){const g=o.geometry;if(!g.boundingBox)g.computeBoundingBox();bx.copy(g.boundingBox);
    if(o.isInstancedMesh){if(bx.max.y-bx.min.y<.02&&bx.max.y<.3)h=1}else{bx.applyMatrix4(o.matrixWorld);let y=bx.max.y;if(y>900&&y<1100)y-=1000;if(y<.25)h=1}}
  o.userData.rfg=o.geometry;return o.userData.rf=h}
function pipe(T){T.before.push(()=>render(T));T.mid.push(()=>{U.rfOn.value=0})}
function render(T){U.rfOn.value=0;if(!on||U.rfF.value<.03)return;const q=Q[X.q()];if(!q){return}
  const {scene,camera}=X,w=Math.max(16,Math.round(T.w*q[0])),h=Math.max(16,Math.round(T.h*q[0]));
  if(!RT){RT=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,format:THREE.RGBAFormat,minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter,generateMipmaps:true,stencilBuffer:false});U.rfT.value=RT.texture}
  else if(RT.width!==w||RT.height!==h)RT.setSize(w,h);
  C2=C2||new THREE.PerspectiveCamera();C2.position.copy(camera.position);C2.quaternion.copy(camera.quaternion);C2.scale.copy(camera.scale);C2.fov=camera.fov;C2.aspect=camera.aspect;C2.zoom=camera.zoom;C2.near=camera.near;C2.far=Math.min(camera.far,q[1]);if(camera.view)C2.view=Object.assign({},camera.view);else C2.view=null;C2.layers.mask=camera.layers.mask;C2.updateProjectionMatrix();
  for(const k of[0,4,5,8,9])C2.projectionMatrix.elements[k]=camera.projectionMatrix.elements[k];C2.projectionMatrix.elements[1]=X.onBridge()?MARK*2:MARK;C2.projectionMatrixInverse.copy(C2.projectionMatrix).invert();C2.updateMatrixWorld();
  if(scan--<=0){scan=60;HID=[];scene.traverse(o=>{if((o.isMesh||o.isPoints||o.isLine)&&hidden(o))HID.push(o)})}
  const off=[],hide=o=>{if(o&&o.visible){o.visible=false;off.push(o)}};for(const o of HID)hide(o);for(const o of X.skip())hide(o);
  const FP=THREE.Frustum.prototype,had=FP.intersectsObject,bg=scene.background,sa=Rn.shadowMap.autoUpdate,ac=Rn.autoClear,al=Rn.getClearAlpha(),lift=X.bridge();col0.copy(Rn.getClearColor(col0));
  // culling: an object is where its reflection is drawn
  FP.intersectsObject=function(o){const g=o.geometry;if(!g.boundingSphere)g.computeBoundingSphere();sp.copy(g.boundingSphere).applyMatrix4(o.matrixWorld);const c=sp.center,r=sp.radius;if(r>400){sp.radius=r*1.3+60;return this.intersectsSphere(sp)}
    c.y=lift!==null&&c.y>500&&c.y<2000?2000-c.y+lift:-c.y+X.Hs(c.x,c.z);sp.radius=r*1.3+.5;return this.intersectsSphere(sp)};
  scene.background=null;Rn.shadowMap.autoUpdate=false;Rn.autoClear=true;Rn.setClearColor(black,0);flipGL(true);
  try{Rn.setRenderTarget(RT);Rn.render(scene,C2)}finally{flipGL(false);FP.intersectsObject=had;scene.background=bg;Rn.shadowMap.autoUpdate=sa;Rn.autoClear=ac;Rn.setClearColor(col0,al);for(const o of off)o.visible=true}
  U.rfPx.value.set(1/T.w,1/T.h);U.rfOn.value=1}
window.REFL={GL_Y,flat,wet,dull,init,apply,pipe,U,get on(){return on},get rt(){return RT}};
})();
