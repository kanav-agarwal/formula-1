# The picture on the title screen (src/title.webp): the game's own car on a wet street at night.
# python tests/agent_drive/mkdrive.py; python tools/title_shot.py  (needs a GPU) -> shots/title_car.png, shots/title_bg.png, title.webp
# The same view is taken twice, with and without the car: the difference is the car's outline, so everything behind it can be put out of focus.
import sys,os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tests/agent_drive')
from h import *;import h
from PIL import Image,ImageFilter,ImageDraw
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
R=R.replace('\\','/');W,H=1920,1080
TRACK,AT,LAT=os.environ.get('TRK_','us-2023'),float(os.environ.get('AT','.55')),0
CAM=json.loads(os.environ.get('CAM','[5.9,-2.55,0.36,1.5,1.42,0.64,37]'))  # eye forward, right, up; look-at forward, right, up (metres from the car); field of view
async def main(b):
    P=R+'/dbg_drive.html';s=open(P,encoding='utf-8').read();a='camera.lookAt(f[3],f[4],f[5])}'
    if a in s:open(P,'w',encoding='utf-8').write(s.replace(a,'camera.lookAt(f[3],f[4],f[5]);camera.fov=f[6]||50;camera.updateProjectionMatrix()}'))
    pg=await load(b,TRACK,'practice',{'gfx':'ultra','tod':'night','wx':'storm','driver':'LEC','traffic':'off','cam':'chase'});await pg.set_viewport_size({'width':W,'height':H})
    await pg.evaluate("""([at,lat,c])=>{const s=document.createElement('style');s.textContent='#hud,#topBtns,#ctl{display:none!important}';document.head.append(s);
      __t.ev(`hud=()=>{};putCar(car,Math.round(N*${at}),${lat},0);car.v=0;B=null;{const a=Math.cos(car.h),b=Math.sin(car.h),y=car.y||0,p=(f,r)=>[car.x+a*f-b*r,car.z+b*f+a*r],e=p(${c[0]},${c[1]}),l=p(${c[3]},${c[4]});window.CAMFIX=[e[0],y+${c[2]},e[1],l[0],y+${c[5]},l[1],${c[6]}]}`);
      setInterval(()=>__t.ev('car.v=0;WX.plan=[[0,0]];WX.rain=0'),20);window.__DRAW=true}""",[AT,LAT,CAM])
    await pg.wait_for_timeout(5000);await pg.screenshot(path=R+'/shots/title_car.png')
    # the outline: the car alone in front of black, then white, drawn past the game's own picture effects
    m=await pg.evaluate("""()=>__t.ev(`(()=>{const g=meshOf(car),w=3840,h=2160,rt=new THREE.WebGLRenderTarget(w,h),hid=[],bg=scene.background,fog=scene.fog,out=[];let top=g;while(top.parent!==scene)top=top.parent;
      for(const o of scene.children)if(o!==top&&!o.isLight&&o.visible){hid.push(o);o.visible=false}scene.fog=null;const old=R3.getRenderTarget(),px=new Uint8Array(w*h*4),al=new Uint8Array(w*h);
      for(const c of[0,0xffffff]){scene.background=new THREE.Color(c);R3.setRenderTarget(rt);R3.clear();R3.render(scene,camera);R3.readRenderTargetPixels(rt,0,0,w,h,px);for(let i=0;i<w*h;i++)al[i]=c?255-Math.max(0,px[i*4+1]-al[i]):px[i*4+1]}
      R3.setRenderTarget(old);scene.background=bg;scene.fog=fog;for(const o of hid)o.visible=true;const cv=document.createElement('canvas');cv.width=w;cv.height=h;const x=cv.getContext('2d'),d=x.createImageData(w,h);
      for(let y=0;y<h;y++)for(let i=0;i<w;i++){const k=(y*w+i)*4,v=al[(h-1-y)*w+i];d.data[k]=d.data[k+1]=d.data[k+2]=v;d.data[k+3]=255}x.putImageData(d,0,0);return cv.toDataURL()})()`)""")
    import base64;open(R+'/shots/title_mask.png','wb').write(base64.b64decode(m.split(',')[1]))
    await pg.evaluate("()=>__t.ev('meshOf(car).scale.setScalar(1e-4)')");await pg.wait_for_timeout(2500);await pg.screenshot(path=R+'/shots/title_bg.png');print(pg.errs)
if '-g' not in sys.argv:run(main)
import numpy as np
A=np.asarray(Image.open(R+'/shots/title_car.png').convert('RGB'),float)/255;B=np.asarray(Image.open(R+'/shots/title_bg.png').convert('RGB'),float)/255
yy,xx=np.mgrid[0:H,0:W]
road=np.clip((yy-(690-xx*60/W))/14,0,1)[...,None]              # 0 above the edge of the road, 1 on it
car=np.asarray(Image.open(R+'/shots/title_mask.png').convert('L').resize((W,H),Image.BOX).filter(ImageFilter.GaussianBlur(.6)),float)[...,None]/255
def disc(im,r):                                                  # out-of-focus blur: bright lights turn into round spots
    k=np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r+.3;k=k/k.sum();q=np.pad(im**3,((r,r),(r,r),(0,0)),mode='reflect')
    return np.stack([np.clip(np.fft.irfft2(np.fft.rfft2(q[...,c])*np.fft.rfft2(k,q.shape[:2]),q.shape[:2])[2*r:,2*r:],0,1)**(1/3) for c in range(3)],2)
far=disc(B,36)*np.array([.68,.62,.78]);near=disc(A,4);deep=disc(A,11)
mix=np.clip((yy-700)/260,0,1)[...,None];near=A*(1-mix*.75)+near*mix*.75;m2=np.clip((830-yy)/130,0,1)[...,None];near=near*(1-m2)+deep*m2
o=far*(1-road)+near*road;o=o*(1-car*(1-road))+A*car*(1-road)     # the car itself stays sharp
on=car*np.clip((yy<790),0,1)[...,None]*road;o=o*(1-on)+A*on
o=np.clip(o,0,1);o=o*.55+(o*o*(3-2*o))*.45                        # a little more contrast
ink=np.array([7,8,26])/255
v=np.clip((xx/W-.02)/.5,0,1);v=.50+.50*v*v*(3-2*v);v=np.maximum(v,car[...,0]);v=v*(1-.55*np.clip((yy/H-.72)/.28,0,1)**1.2)  # darker behind the title and at the bottom
o=o*v[...,None]+ink*(1-v[...,None])*.8
im=Image.fromarray((np.clip(o,0,1)*255).astype('uint8'));im.save(R+'/shots/title_full.png')
im=im.resize((1440,810),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1,50,2))
for q in range(86,30,-2):
    im.save(R+'/title.webp',quality=q,method=6)
    if os.path.getsize(R+'/title.webp')<=70*1024:break
print('title.webp',q,os.path.getsize(R+'/title.webp'))
