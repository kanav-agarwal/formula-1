// Light in the air: sun shafts, floodlight cones, mist. Runs at half resolution after the scene is drawn, using its depth picture and the sun's shadow map; the last step of the
// picture (gfx.js) lays the result over the frame: colour * a + rgb. Loaded after gfx.js. Off on Performance (there is no HDR frame to work on).
(()=>{
if(!window.GFX)return;
const V2=THREE.Vector2,V3=THREE.Vector3,V4=THREE.Vector4,M4=THREE.Matrix4;
const RAY=`uniform sampler2D tDepth;uniform mat4 iP,cW;uniform vec2 uNF;varying vec2 vUv;
 float zAt(vec2 p){float z=texture2D(tDepth,p).r;if(z>.99998)return 1e5;z=z*2.-1.;return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));}`;
const MARCH=RAY+`
 #include <packing>
 uniform sampler2D tSh;uniform mat4 shM;uniform vec4 shC;uniform vec3 uSD,uSC,uFog,uCam;uniform vec4 uK,uK2;uniform vec4 uS;uniform float uT,uGy;
 uniform vec4 lP[LN],lD[LN];uniform vec3 lC[LN];
 float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
 float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
 float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec2 e=vec2(0.,1.);
  return mix(mix(mix(h3(i),h3(i+e.yxx),f.x),mix(h3(i+e.xyx),h3(i+e.yyx),f.x),f.y),mix(mix(h3(i+e.xxy),h3(i+e.yxy),f.x),mix(h3(i+e.xyy),h3(i+e.yyy),f.x),f.y),f.z);}
 float lit(vec3 p,float o){vec4 q=shM*vec4(p,1.);if(any(greaterThan(abs(q.xy-.5),vec2(.495)))||q.z>=1.)return o;return step(q.z-.0012,unpackRGBAToDepth(texture2D(tSh,q.xy)));}
 void main(){
  vec4 v=iP*vec4(vUv*2.-1.,1.,1.);vec3 r=v.xyz/v.w;float k=length(r)/-r.z;r=normalize(mat3(cW)*r);
  float d=zAt(vUv)*k,sky=step(5e4,d),j=ign(gl_FragCoord.xy);vec3 L=vec3(0.);float a=1.;
  // the sun: uK = strength near, strength far, how much it favours looking into the sun, reach (m)
  if(uK.x>0.){
   float c=dot(r,uSD),g=uK.z,ph=.07+.93*pow((1.-g)*(1.-g)/(1.+g*g-2.*g*c),1.5);
   float o=uS.w;if(uS.z>0.){float s=0.,w=0.,f=1.;for(int i=0;i<RN;i++){float t=(float(i)+j)/float(RN);vec2 p=mix(vUv,uS.xy,t);f=1.-.6*t;s+=f*step(5e4,zAt(clamp(p,.002,.998)));w+=f;}o=mix(o,s/w*uS.w,uS.z);}
   float n=min(d,130.),s=0.;if(shC.x>0.){for(int i=0;i<SN;i++){float t=n*(float(i)+j)/float(SN);s+=lit(uCam+r*t,o);}s/=float(SN);}else s=o;
   L+=uSC*ph*(s*n*uK.x+o*max(0.,min(d,uK.w)-n)*uK.y);
  }
  // mist: thin with height, and in fog drifting in banks. uK2 = density, height (m), share of the fog colour, banks
  if(uK2.x>0.){
   float y0=uCam.y-uGy,ry=r.y;if(abs(ry)<1e-3)ry=1e-3;float D=min(d,2600.),od=uK2.x*uK2.y*exp(-max(y0,0.)/uK2.y)*(1.-exp(-clamp(ry*D/uK2.y,-4.,40.)))/ry;
   if(uK2.w>0.){float b=0.,m=min(d,160.);for(int i=0;i<BN;i++){vec3 p=uCam+r*m*(float(i)+j)/float(BN);b+=n3(p*vec3(.045,.16,.045)+vec3(uT*.35,0.,uT*.12))*exp(-max(p.y-uGy,0.)/7.);}od+=uK2.w*m*max(0.,b/float(BN)-.22);}
   a=exp(-max(od,0.));L+=uFog*uK2.z*(1.-a);
  }
  // lamps: how much of each cone the line of sight crosses, worked out exactly, so there is nothing to flicker
  for(int i=0;i<LN;i++){if(lP[i].w<=0.)continue;vec3 q=uCam-lP[i].xyz;float t0=0.,t1=min(d,400.),cs=lD[i].w,w=1.;
   if(cs>-.5){vec3 D=lD[i].xyz;float dv=dot(r,D),dc=dot(q,D),c2=cs*cs,A=dv*dv-c2,B=dv*dc-dot(r,q)*c2,C=dc*dc-dot(q,q)*c2,h=B*B-A*C;if(h<0.)continue;h=sqrt(h);if(abs(A)<1e-5)A=1e-5;float x0=(-B-h)/A,x1=(-B+h)/A;
    if(A<0.){float s=min(x0,x1);x1=max(x0,x1);x0=s;if(dc+dv*.5*(x0+x1)<0.)continue;t0=max(t0,x0);t1=min(t1,x1);}
    else{float x=dc+dv*x0>0.?x0:x1;if(dv>0.)t0=max(t0,x);else t1=min(t1,x);}
    if(t1<=t0)continue;float tm=clamp(-dot(q,r),t0,t1);vec3 m=q+r*mix(tm,.5*(t0+min(t1,t0+40.)),.5);w=smoothstep(cs,mix(cs,1.,.75),dot(m,D)/max(length(m),.01));}
   if(t1<=t0)continue;float b=dot(q,r),e=sqrt(max(dot(q,q)-b*b,.25)+.35);
   L+=lC[i]*lP[i].w*w*(atan((t1+b)/e)-atan((t0+b)/e))/e*exp(-uK2.x*max(0.,t0));}
  gl_FragColor=vec4(min(L,vec3(20.)),a);}`;
// one 4 x 4 sweep takes out the sampling pattern, without crossing edges in depth
const BLUR=RAY+`uniform sampler2D t;uniform vec2 px;void main(){float z=zAt(vUv),w=0.;vec4 s=vec4(0.);for(int y=0;y<4;y++)for(int x=0;x<4;x++){vec2 p=vUv+(vec2(float(x),float(y))-1.5)*px;float q=zAt(p),k=1./(1e-3+abs(q-z)/max(min(z,q),1.));k=min(k,30.);s+=texture2D(t,p)*k;w+=k;}gl_FragColor=s/w;}`;
// back to full size: of the four nearest half-size pixels, those at the same distance count
const UPS=RAY+`uniform sampler2D t;uniform vec2 px;void main(){vec2 g=vUv/px-.5,i=floor(g),f=g-i;float z=zAt(vUv),w=0.;vec4 s=vec4(0.);for(int y=0;y<2;y++)for(int x=0;x<2;x++){vec2 o=vec2(float(x),float(y)),p=(i+o+.5)*px,b=mix(1.-f,f,o);float q=zAt(p),k=(b.x*b.y+.002)/(.01+abs(q-z)/max(min(z,q),1.));s+=texture2D(t,p)*k;w+=k;}gl_FragColor=s/w;}`;
// T: the pipeline. get(): the scene as it is now (see volState in the game)
window.VOL=function(T,R,camera,get){
  const A=T.half({minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter}),B=T.half({minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter}),F=T.half(),mats={};
  const base={tDepth:{value:null},iP:{value:new M4()},cW:{value:new M4()},uNF:{value:new V2()}},MAXL=14;
  const U=Object.assign({tSh:{value:null},shM:{value:new M4()},shC:{value:new V4()},uSD:{value:new V3()},uSC:{value:new V3()},uFog:{value:new V3()},uCam:{value:new V3()},uK:{value:new V4()},uK2:{value:new V4()},uS:{value:new V4()},uT:{value:0},uGy:{value:0},
    lP:{value:Array.from({length:MAXL},()=>new V4())},lD:{value:Array.from({length:MAXL},()=>new V4(0,-1,0,.7))},lC:{value:Array.from({length:MAXL},()=>new V3())}},base);
  const cut=(o,n)=>Object.assign({},o,{lP:{value:o.lP.value.slice(0,n)},lD:{value:o.lD.value.slice(0,n)},lC:{value:o.lC.value.slice(0,n)}});
  const march=q=>mats[q]||(mats[q]=q==='high'?T.pass(MARCH,U,{defines:{LN:14,SN:22,RN:14,BN:10}}):T.pass(MARCH,cut(U,6),{defines:{LN:6,SN:10,RN:8,BN:5}}));
  const blur=T.pass(BLUR,Object.assign({t:{value:A.texture},px:{value:new V2()}},base)),ups=T.pass(UPS,Object.assign({t:{value:B.texture},px:{value:new V2()}},base));
  const sun=new V3(),lin=(c,o)=>o.set(Math.pow(c.r,2.2),Math.pow(c.g,2.2),Math.pow(c.b,2.2)),fw=new V3(),near=[];let W=0,H=0;
  T.mid.push(()=>{const s=get(),u=T.uniforms;u.uVolOn.value=0;if(!s||!T.rt.depthTexture)return;
    const w=Math.max(2,Math.ceil(T.w/2)),h=Math.max(2,Math.ceil(T.h/2));if(W!==T.w||H!==T.h){W=T.w;H=T.h;A.setSize(w,h);B.setSize(w,h);F.setSize(W,H)}
    base.tDepth.value=T.rt.depthTexture;base.iP.value.copy(camera.projectionMatrixInverse);base.cW.value.copy(camera.matrixWorld);base.uNF.value.set(camera.near,camera.far);
    const cp=U.uCam.value.setFromMatrixPosition(camera.matrixWorld);camera.getWorldDirection(fw);
    U.uK.value.fromArray(s.sun);U.uK2.value.fromArray(s.mist);U.uSD.value.copy(s.dir);U.uSC.value.set(s.dl.color.r,s.dl.color.g,s.dl.color.b).multiplyScalar(s.dl.intensity);lin(s.fog,U.uFog.value);U.uT.value=s.time%5000;U.uGy.value=s.ground;
    const sh=s.dl.shadow,on=s.dl.castShadow&&sh.map;U.shC.value.x=on?1:0;U.tSh.value=on?sh.map.texture:null;if(on)U.shM.value.copy(sh.matrix);
    // where the sun is in the picture; the far shafts fade out as it leaves the frame
    sun.copy(s.dir).multiplyScalar(1000).add(cp).applyMatrix4(camera.matrixWorldInverse);let z=0;if(sun.z<0){sun.applyMatrix4(camera.projectionMatrix);const x=sun.x*.5+.5,y=sun.y*.5+.5,o=Math.max(-x,x-1,-y,y-1,0);z=Math.max(0,1-o/.35);U.uS.value.x=x;U.uS.value.y=y}U.uS.value.z=z;U.uS.value.w=s.open;
    // the lamps that matter most from here; the last ones fade so none pops in or out
    const LN=s.q==='high'?14:6;let n=0;near.length=0;
    if(s.lampK>0)for(const l of s.lamps){const dx=l.x-cp.x,dy=l.y-cp.y,dz=l.z-cp.z,d=Math.hypot(dx,dy,dz);if(d>330)continue;const e=d*(1.35-.65*(dx*fw.x+dy*fw.y+dz*fw.z)/(d+1));if(d>45&&dx*fw.x+dz*fw.z<0)continue;l.e=e;near.push(l)}
    near.sort((a,b)=>a.e-b.e);const lim=Math.min(near.length>LN?near[LN].e:1e9,330);
    const put=(i,l,k)=>{U.lP.value[i].set(l.x,l.y,l.z,(l.k||1)*k);U.lD.value[i].set(l.dx,l.dy,l.dz,l.cs);U.lC.value[i].set(l.c[0],l.c[1],l.c[2])};
    for(const l of s.extra)if(n<LN-2)put(n++,l,1);for(const l of near){if(n>=LN)break;put(n++,l,Math.min(1,Math.max(0,(lim-l.e)/(lim*.3)))*s.lampK)}
    for(let i=n;i<MAXL;i++)U.lP.value[i].w=0;
    if(!n&&!(s.sun[0]>0)&&!(s.mist[0]>0))return;
    blur.uniforms.px.value.set(1/w,1/h);ups.uniforms.px.value.set(1/w,1/h);T.draw(march(s.q),A);T.draw(blur,B);T.draw(ups,F);u.tVol.value=F.texture;u.uVolOn.value=1});
};
})();
