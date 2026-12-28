// The picture pipeline: linear light, HDR frame, bloom, tone mapping and grading. Loaded before the game script; needs three.js r128 (WebGL2 for the HDR frame).
(()=>{
const C=THREE.ShaderChunk,L=THREE.ShaderLib;
// ---- 1. linear light. Colours and textures in the game are authored as the eye sees them (sRGB). Every material turns its finished surface colour into linear light here,
// before any lighting, and the last step turns the result back. NOLIN: the texture already holds linear light (mirrors, reflections).
C.common+='\nvec3 toLin(vec3 c){return pow(max(c,vec3(0.)),vec3(2.2));}\n';
C.alphamap_fragment+='\n#ifndef NOLIN\n\tdiffuseColor.rgb=toLin(diffuseColor.rgb);\n#endif\n#ifdef EMI\n\tdiffuseColor.rgb*=float(EMI);\n#endif';// EMI: a lamp or screen, that many times brighter than white paper in sunlight-free terms
C.emissivemap_fragment+='\n\ttotalEmissiveRadiance=toLin(totalEmissiveRadiance);';
for(const k of['points','dashed'])if(L[k])L[k].fragmentShader=L[k].fragmentShader.replace('outgoingLight = diffuseColor.rgb;','outgoingLight = toLin(diffuseColor.rgb);');
// fog is light too: mixed in before tone mapping, not after
const fog=C.fog_fragment.replace('fogColor, fogFactor','toLin(fogColor), fogFactor');C.fog_fragment='';
C.tonemapping_fragment=fog+'\n\tgl_FragColor.rgb=clamp(gl_FragColor.rgb,vec3(0.),vec3(40.));\n'+C.tonemapping_fragment;

// the sky's own shader ends in a display curve; undo most of it so the blue stays deep, and keep the sun's disc from drowning every reflection
if(THREE.Sky){const S=THREE.Sky.SkyShader;S.fragmentShader=S.fragmentShader.replace('gl_FragColor = vec4( retColor, 1.0 );','retColor=min(pow(max(retColor,vec3(0.)),vec3(1.75))*vec3(.86,.95,1.08),vec3(14.));gl_FragColor=vec4(retColor,1.);')}
const VS='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3));geo.setAttribute('uv',new THREE.Float32BufferAttribute([0,0,2,0,0,2],2));
const cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1),quad=new THREE.Mesh(geo),qs=new THREE.Scene();quad.frustumCulled=false;qs.add(quad);
const pass=(fs,uniforms,o)=>new THREE.ShaderMaterial(Object.assign({uniforms,vertexShader:VS,fragmentShader:fs,depthTest:false,depthWrite:false,toneMapped:false},o));
function draw(R,m,to,clear){quad.material=m;R.setRenderTarget(to);const a=R.autoClear;R.autoClear=!!clear;R.render(qs,cam);R.autoClear=a}
const V2=THREE.Vector2,V3=THREE.Vector3,V4=THREE.Vector4;

// ---- 2. bloom: the light that spills round anything brighter than white. Averaged down a chain of ever smaller pictures and gathered back up, so brighter means wider as well as stronger
const DOWN=`uniform sampler2D t;uniform vec2 px;uniform float thr,exo;varying vec2 vUv;
 vec3 s(vec2 o){return min(texture2D(t,vUv+o*px).rgb,vec3(40.));}
 #ifdef FIRST
 vec3 w4(vec3 a,vec3 b,vec3 c,vec3 d){vec4 l=1./(1.+exo*vec4(max(a.r,max(a.g,a.b)),max(b.r,max(b.g,b.b)),max(c.r,max(c.g,c.b)),max(d.r,max(d.g,d.b))));return(a*l.x+b*l.y+c*l.z+d*l.w)/(l.x+l.y+l.z+l.w);}
 #else
 vec3 w4(vec3 a,vec3 b,vec3 c,vec3 d){return(a+b+c+d)*.25;}
 #endif
 void main(){vec3 a=s(vec2(-2.,2.)),b=s(vec2(0.,2.)),c=s(vec2(2.,2.)),d=s(vec2(-2.,0.)),e=s(vec2(0.)),f=s(vec2(2.,0.)),g=s(vec2(-2.,-2.)),h=s(vec2(0.,-2.)),i=s(vec2(2.,-2.)),j=s(vec2(-1.,1.)),k=s(vec2(1.,1.)),l=s(vec2(-1.,-1.)),m=s(vec2(1.,-1.));
  vec3 r=w4(j,k,l,m)*.5+(w4(a,b,d,e)+w4(b,c,e,f)+w4(d,e,g,h)+w4(e,f,h,i))*.125;
 #ifdef FIRST
  float q=max(r.r,max(r.g,r.b))*exo,v=clamp(q-thr*.6,0.,thr*.8);v=v*v/(thr*1.6+1e-4);r*=max(v,q-thr)/max(q,1e-4);
 #endif
  gl_FragColor=vec4(r,1.);}`;
const UP=`uniform sampler2D t;uniform vec2 px;uniform float w;varying vec2 vUv;void main(){vec4 d=vec4(1.,1.,-1.,0.)*px.xyxy;vec3 c=texture2D(t,vUv).rgb*4.;
 c+=(texture2D(t,vUv+d.xw).rgb+texture2D(t,vUv-d.xw).rgb+texture2D(t,vUv+d.wy).rgb+texture2D(t,vUv-d.wy).rgb)*2.;c+=texture2D(t,vUv+d.xy).rgb+texture2D(t,vUv-d.xy).rgb+texture2D(t,vUv+d.zy).rgb+texture2D(t,vUv-d.zy).rgb;gl_FragColor=vec4(c*w/16.,1.);}`;

// ---- 3. the last step: haze, speed blur, bloom, sun glare, exposure, white balance, highlights and shadows, ACES, contrast, colour, vignette, grain
const FINAL=`uniform sampler2D tDiffuse,tBloom,tVol,tDepth;uniform float uT,uSpd,uSat,uCon,uVig,uCA,uGr,uExp,uBloom,uHiL,uShL,uVolOn,uDrop,uDT,uAsp;uniform vec3 uSh,uHi,uSunC,uHz,uWB;uniform vec4 uSun;uniform vec2 uNF;varying vec2 vUv;
 float far(vec2 p){float z=texture2D(tDepth,p).r*2.-1.;return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));}
 float sky(vec2 p){return step(.99999,texture2D(tDepth,clamp(p,.002,.998)).r);}
 float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 vec3 aces(vec3 c){mat3 A=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);
  c=A*(c/.6);c=(c*(c+.0245786)-.000090537)/(c*(.983729*c+.4329510)+.238081);return clamp(B*c,0.,1.);}
 // drops on the lens or visor: each sits, shrinks as the wind takes it, and shows the scene upside down like a small lens
 vec2 drops(vec2 u){vec2 o=vec2(0.);for(int i=0;i<3;i++){float k=float(i),s=7.+k*8.;vec2 p=u*vec2(uAsp,1.)*s+k*3.7;p.y+=uDT*.02*s;vec2 g=floor(p);float h=hash(g*.37+k),t=uDT*(.22+.25*h)+h*9.,n=floor(t);t-=n;float a=hash(g*.71+n*.13+k),b=hash(g*.53+n*.29+k*2.);
  vec2 d=fract(p)-.5-vec2(a-.5,b-.5)*.5;d.y*=.85;float R=(.06+.13*a*b)*(1.-t*t)*step(1.-uDrop*.62,hash(g*.19+n*.41+k*5.)),q=length(d)/max(R,1e-3);if(R>.01&&q<1.)o-=d/s*(.9+q*q*1.3)*(1.-smoothstep(.45,1.,q))*2.2;}return o;}
 void main(){vec2 c=vUv-.5;float r=length(c);
  if(uDrop>.01){vec2 o=drops(vUv);c=clamp(c+o*vec2(1./uAsp,1.),-.498,.498);}
  if(uHz.x>0.){float b=(vUv.y-uHz.y+.016)/.034;b=uHz.x*exp(-b*b);if(b>.00005){vec2 o=b*vec2(sin(vUv.y*260.+uHz.z*9.+sin(vUv.x*61.+uHz.z*2.)*2.2),.6*sin(vUv.x*190.+uHz.z*7.+vUv.y*300.));c+=o*smoothstep(180.,600.,min(far(vUv),far(vUv+o)));}}
  vec3 col=vec3(0.);float tw=0.;
  if(uSpd<.02){col=vec3(texture2D(tDiffuse,.5+c*(1.+uCA*r*4.)).r,texture2D(tDiffuse,.5+c).g,texture2D(tDiffuse,.5+c*(1.-uCA*r*4.)).b);tw=1.;}
  else{float jt=hash(vUv*917.+uT)-.5;for(int i=0;i<8;i++){float f=(float(i)+jt)/7.;vec2 o=c*(1.-uSpd*.024*f*smoothstep(.28,.72,r));float w=1.-f*.6;
   col+=vec3(texture2D(tDiffuse,.5+o*(1.+uCA*r*4.)).r,texture2D(tDiffuse,.5+o).g,texture2D(tDiffuse,.5+o*(1.-uCA*r*4.)).b)*w;tw+=w;}}
  col/=tw;if(uVolOn>0.){vec4 v=texture2D(tVol,.5+c);col=col*v.a+v.rgb;}
  col+=texture2D(tBloom,vUv).rgb*uBloom;
  if(uSun.z>0.){vec2 s=uSun.xy;float v=.2*(sky(s)+sky(s+vec2(.007,.012))+sky(s+vec2(-.007,.012))+sky(s+vec2(.007,-.012))+sky(s+vec2(-.007,-.012)));
   if(v>0.){vec2 d=(vUv-s)*vec2(uSun.w,1.);float l=length(d),a=atan(d.y,d.x),ray=pow(.5+.5*cos(a*6.+.5),24.)*exp(-l*5.)+.5*pow(.5+.5*cos(a*14.+1.3),16.)*exp(-l*9.);
    vec3 g=uSunC*(exp(-l*2.6)*.09+exp(-l*9.)*.45+ray*.35);for(int i=0;i<3;i++){float f=float(i);vec2 p=(vUv-(.5+(.5-s)*(.35+f*.55)))*vec2(uSun.w,1.);g+=mix(uSunC,vec3(.4,.8,1.),f*.4)*.02*(1.-smoothstep(.035+f*.02,.05+f*.022,length(p)));}
    col+=g*v*uSun.z/uExp;}}
  col*=uExp*uWB;
  // highlights and shadows: gains by brightness, before tone mapping, so nothing clips
  float l=dot(col,vec3(.2126,.7152,.0722)),e=log2(max(l,1e-4)/.18);col*=exp2(uShL*(1.-smoothstep(-5.,0.,e))+uHiL*smoothstep(0.,4.,e));
  col=pow(aces(col),vec3(1./2.2));
  l=dot(col,vec3(.2126,.7152,.0722));col=mix(vec3(l),col,uSat);col=clamp((col-.45)*uCon+.45,0.,1.);
  col*=mix(uSh,uHi,smoothstep(.12,.75,l));
  col*=1.-uVig*smoothstep(.35,.85,r*1.25);col+=(hash(vUv*1000.+uT)-.5)*uGr;gl_FragColor=vec4(col,1.);}`;

function Pipeline(R,scene,camera){
  const half=o=>new THREE.WebGLRenderTarget(4,4,Object.assign({type:THREE.HalfFloatType,format:THREE.RGBAFormat,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false,stencilBuffer:false,generateMipmaps:false},o));
  const T=this,LV=6,B=[];for(let i=0;i<LV;i++)B.push(half());
  const d0=pass(DOWN,{t:{value:null},px:{value:new V2()},thr:{value:1},exo:{value:1}},{defines:{FIRST:''}}),d1=pass(DOWN,{t:{value:null},px:{value:new V2()},thr:{value:1},exo:{value:1}}),
    up=pass(UP,{t:{value:null},px:{value:new V2()},w:{value:1}},{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,blendEquation:THREE.AddEquation,transparent:true});
  const U=T.uniforms={tDiffuse:{value:null},tBloom:{value:null},tVol:{value:null},tDepth:{value:null},uVolOn:{value:0},uT:{value:0},uSpd:{value:0},uSat:{value:1},uCon:{value:1},uSh:{value:new V3(1,1,1)},uHi:{value:new V3(1,1,1)},uVig:{value:.3},uCA:{value:.0014},uGr:{value:.02},
    uSun:{value:new V4(0,0,0,1.78)},uSunC:{value:new V3(1,.9,.7)},uHz:{value:new V3(0,.5,0)},uNF:{value:new V2(.2,4000)},uExp:{value:1},uBloom:{value:1},uHiL:{value:0},uShL:{value:0},uWB:{value:new V3(1,1,1)},uDrop:{value:0},uDT:{value:0},uAsp:{value:1.78}};
  const fin=pass(FINAL,U);T.bloom={strength:1,threshold:1.1,radius:.85};T.rt=null;T.before=[];T.mid=[];let w0=0,h0=0,n0=-1;
  T.half=half;T.pass=pass;T.draw=(m,to,c)=>draw(R,m,to,c);
  T.setSize=(w,h,samples)=>{w=Math.max(2,Math.round(w));h=Math.max(2,Math.round(h));if(w===w0&&h===h0&&samples===n0)return;w0=w;h0=h;
    if(samples!==n0||!T.rt){if(T.rt)T.rt.dispose();const o={type:THREE.HalfFloatType,format:THREE.RGBAFormat,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,stencilBuffer:false,generateMipmaps:false};
      T.rt=samples>1?new THREE.WebGLMultisampleRenderTarget(w,h,o):new THREE.WebGLRenderTarget(w,h,o);if(samples>1)T.rt.samples=samples;T.rt.depthBuffer=true;T.rt.depthTexture=new THREE.DepthTexture(w,h,THREE.UnsignedIntType);n0=samples}
    else T.rt.setSize(w,h);T.w=w;T.h=h;let x=w,y=h;for(const b of B){x=Math.max(2,x>>1);y=Math.max(2,y>>1);b.setSize(x,y)}if(T.onSize)T.onSize(w,h)};
  T.render=()=>{const old=R.getRenderTarget();for(const f of T.before)f();R.setRenderTarget(T.rt);R.render(scene,camera);
    U.tDiffuse.value=T.rt.texture;U.tDepth.value=T.rt.depthTexture;U.uExp.value=R.toneMappingExposure*(T.exposure||1);for(const f of T.mid)f();
    let src=T.rt.texture,sw=T.w,sh=T.h;for(let i=0;i<LV;i++){const m=i?d1:d0;m.uniforms.t.value=src;m.uniforms.px.value.set(1/sw,1/sh);m.uniforms.thr.value=T.bloom.threshold;m.uniforms.exo.value=U.uExp.value;draw(R,m,B[i]);src=B[i].texture;sw=B[i].width;sh=B[i].height}
    for(let i=LV-1;i>0;i--){up.uniforms.t.value=B[i].texture;up.uniforms.px.value.set(1/B[i].width,1/B[i].height);up.uniforms.w.value=T.bloom.radius;draw(R,up,B[i-1])}
    U.tBloom.value=B[0].texture;U.uBloom.value=T.bloom.strength/LV;draw(R,fin,null);R.setRenderTarget(old)};
}
window.GFX={Pipeline,emi:(m,k)=>{m.defines=Object.assign({},m.defines,{EMI:k.toFixed(2)});return m},ok:R=>!!(R.capabilities.isWebGL2&&R.extensions.get('EXT_color_buffer_float'))};
})();
