# Renders the game's sound offline (no speakers needed) and draws spectrograms -> shots/snd_<scene>.png and shots/snd_<scene>.wav
# usage: tsound.py [scene,scene..]   scenes: lap (gears up, brake, corner), flyby (you stand still, a rival passes), race (a real start in traffic), radio (lap with the engineer talking)
import asyncio,sys,os,base64,wave
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import newpage,setup,ARGS,R
from playwright.async_api import async_playwright
JS=r"""async scene=>{const ev=window.__t.ev,SR=44100,D={lap:22,flyby:8,race:24,radio:9}[scene],ac=new OfflineAudioContext(2,SR*D,SR);
 ev("window.requestAnimationFrame=()=>0");ev("for(const k in audio)delete audio[k]");window.__ac=ac;
 const t0=performance.now();ev("buildAudio(window.__ac)");const build=performance.now()-t0;
 ev("state='play';SET.sound=true;SET.vol=75;RADIO=null");if(scene!=='race')ev("ai.forEach(c=>{c.gone=true});raceState='race';car.pit=null;car.lat=0;shake=0;wallT=0");
 const log=[],H=1/60;let st={v:0,hold:0},cost=0,mx=0;
 const rst=scene==='race'?null:ev("(()=>{const i=Math.round(N*.3);putCar(car,i,0,0);car.out=false;initRace(car,'M');return i})()");
 if(scene==='flyby')ev("ai[0].gone=false;ai[0].out=false;ai[0].pit=null;PITCAM=true;window.__h=HD[car.idx];car.out=true;car.v=0;thrK=0");
 const tick=t=>{ev("time+=1/60");
  if(scene==='lap'||scene==='radio'){let thr=1,brk=0;const c=window.__t.car;if(scene==='lap'){if(t<1.5){thr=0}else if(t<12){thr=1}else if(t<14.2){thr=0;brk=1}else if(t<16.5){thr=.35}else thr=1}
    if(t>1.5||scene==='radio'){const v=scene==='radio'&&t<.05?55:c.v;c.v=Math.max(22,v+(brk?-38:thr>.9?(v<40?13:13*(1-Math.pow(v/97,2))):0)*H)}else c.v=0;ev(`thrK=${thr};brakeK=${brk};car.lk=${scene==="lap"&&t>12.5&&t<13.4?.2:0}`);
    if(scene==='radio'){ev(`audio.talkTo=1e9;if(${t}>2&&!window.__r){window.__r=1;radioBeep2=0;}`.replace('radioBeep2=0;','radioBeep();radioNet(true)'));if(t>6&&!window.__q){window.__q=1;ev("radioNet(false)")}}}
  if(scene==='flyby')ev(`(()=>{const c=ai[0],h=window.__h,d=-300+${t}*83,L=camera.position;c.h=h;c.v=83;c.gear=8;c.x=L.x+Math.cos(h)*d-Math.sin(h)*6;c.z=L.z+Math.sin(h)*d+Math.cos(h)*6})()`);
  if(scene==='race')ev("P.gas=1;(()=>{const c=car,la=Math.round((8+c.v*0.55)/2),j=(c.idx+la)%N,d=Math.atan2(PZ[j]-c.z,PX[j]-c.x);let e=d-c.h;while(e>Math.PI)e-=2*Math.PI;while(e<-Math.PI)e+=2*Math.PI;P.wheel=clamp(e*6,-1,1)})();step(1/120);step(1/120);timing(1/60);sync(1/60,time)");
  const a=performance.now();ev("sndTick(1/60)");const b=performance.now()-a;cost+=b;mx=Math.max(mx,b);
  if(Math.round(t*60)%15===0)log.push([+t.toFixed(2),Math.round(window.__t.car.v*3.6),window.__t.car.gear,Math.round(ev("audio.rpm")||0),ev("audio.riv.filter(v=>v.c).length")])};
 for(let k=1;k<D*60-1;k++){const t=k/60;ac.suspend(t).then(()=>{try{tick(t)}catch(e){console.error(e.stack)}ac.resume()})}
 const r=await ac.startRendering(),L=r.getChannelData(0),Rr=r.getChannelData(1),o=new Int16Array(L.length*2);let pk=0;for(let i=0;i<L.length;i++){pk=Math.max(pk,Math.abs(L[i]),Math.abs(Rr[i]));o[2*i]=Math.max(-1,Math.min(1,L[i]))*32767;o[2*i+1]=Math.max(-1,Math.min(1,Rr[i]))*32767}
 const u=new Uint8Array(o.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return{b:btoa(s),pk,build,log,cost:cost/(D*60),mx}}"""
def spec(x,sr,path,log):
    n=2048;h=sr//100;w=np.hanning(n);F=np.array([np.abs(np.fft.rfft(x[i:i+n]*w)) for i in range(0,len(x)-n,h)]).T
    f=np.fft.rfftfreq(n,1/sr);ys=np.geomspace(60,12000,420);I=np.array([F[np.argmin(abs(f-y))] for y in ys[::-1]]);db=20*np.log10(I/ (F.max()+1e-9)+1e-6);v=np.clip((db+75)/75,0,1)
    im=Image.fromarray((np.dstack([v**.8,v**2,(1-v)*v*2])*255).clip(0,255).astype('uint8')).resize((1500,420));d=ImageDraw.Draw(im)
    for y in(100,200,300,600,1000,2000,4000,8000):
        yy=int(420*(1-np.log(y/60)/np.log(200)));d.line([(0,yy),(12,yy)],fill='white');d.text((14,yy-5),str(y),fill='white')
    for q in log[::4]:
        X=int(q[0]*sr/len(x)*1500);d.text((X,2),f'{q[1]}\ng{q[2]}\n{q[3]}',fill='cyan')
    im.save(path)
async def main(sc):
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-angle=d3d11","--enable-gpu","--ignore-gpu-blocklist"])
        for s in sc:
            pg=await newpage(b,page='dbg_drive.html');await setup(pg,1500,assist='full',sound=True,ai=True,aiN=19,gridN=19,voice=False,eng=False,start='grid')
            await pg.evaluate("document.querySelector('[data-go=race]').click()");await pg.wait_for_timeout(300);await pg.evaluate("document.querySelector('[data-start=race]').click()");await pg.wait_for_timeout(1500)
            r=await pg.evaluate(JS,s);raw=base64.b64decode(r['b']);o=f'{R}/shots/snd_{s}'
            with wave.open(o+'.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes(raw)
            x=np.frombuffer(raw,'<i2').reshape(-1,2)/32768;m=x.mean(1);spec(m,44100,o+'.png',r['log'])
            print(f"== {s}: peak {r['pk']:.2f} build {r['build']:.0f} ms, tick {r['cost']:.3f} ms avg {r['mx']:.1f} max")
            for k in range(0,len(m)//44100):
                seg=x[k*44100:(k+1)*44100];L=r['log'][min(len(r['log'])-1,k*4)];rm=np.sqrt((seg**2).mean(0))+1e-9;M=np.abs(np.fft.rfft(seg.mean(1)*np.hanning(44100)));band=lambda a,c:10*np.log10((M[a:c]**2).sum()+1e-9)
                tot=band(40,16000);print(f"{k:3d}s v{L[1]:4d} g{L[2]} rpm{L[3]:6d} riv{L[4]} L{20*np.log10(rm[0]):6.1f} R{20*np.log10(rm[1]):6.1f} dB | <250 {band(40,250)-tot:5.1f} 250-1k {band(250,1000)-tot:5.1f} 1-3k {band(1000,3000)-tot:5.1f} 3-8k {band(3000,8000)-tot:5.1f} peak {40+int(np.argmax(M[40:5000]))} Hz")
            print([e for e in pg.errs if 'GL' not in e and 'Audio' not in e][:6]);await pg.close()
        await b.close()
asyncio.run(main((sys.argv[1] if len(sys.argv)>1 else 'lap,flyby,race,radio').split(',')))
