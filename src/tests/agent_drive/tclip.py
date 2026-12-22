# the best-overtake replay: python tclip.py ids|all [seconds of racing] [day|night] [w] [h] -> shots/clip_<id>.png (results page, then six moments of the clip) and what was chosen
import sys,io;sys.stdout.reconfigure(encoding='utf-8');from h import *;import h
from tids import ALL
from PIL import Image
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
A=sys.argv+['']*6;SEC=float(A[2] or 90);VW,VH=int(A[4] or 1280),int(A[5] or 720)
async def main(b):
    for t in (ALL if A[1]=='all' else A[1]).split(','):
        pg=await load(b,t,'race',{'gridN':21,'laps':5,'form':False,'gfx':'bal','tod':A[3] or 'day','vsc':False,'fails':False,'slot':'mid','cam':'cockpit'})
        r=await pg.evaluate("""s=>{const T=__t;window.__BOT=1;T.ev('car.pref=0;car.skill=.97;car.lane=0');window.__log=[];const t0=performance.now();T.drive(s,{ap:false});const ms=performance.now()-t0;T.ev("raceState='done';for(const x of document.querySelectorAll('.ov'))x.classList.remove('on');state='results';$('results').classList.add('on');clipShow()");
          return T.ev("CLIP?[REC.cars.length,nm(CLIP.a)+' > '+nm(CLIP.b)+' P'+CLIP.pos,'lap '+CLIP.lap,'score '+CLIP.s.toFixed(1),'side by side '+CLIP.sbs.toFixed(1)+' s',CLIP.l.toFixed(1)+' m',CLIP.f.length+' frames',document.querySelector('#resClip figcaption').innerText.replace(/\\\\n/g,' | ')]:['no clip']").concat(['sim ms per s '+(ms/s).toFixed(0)])}""",SEC)
        print(t,r,flush=True)
        if r[0]=='no clip':await pg.close();continue
        await pg.set_viewport_size({'width':VW,'height':VH});await pg.evaluate("()=>{window.__DRAW=true}");await pg.wait_for_timeout(900);S=[Image.open(io.BytesIO(await pg.screenshot())).convert('RGB').resize((960,540))]
        for x in(-4.6,-2,-.8,0,.8,2.6):
            await pg.evaluate("x=>{window.__CLIPT=x;document.querySelector('#resClip').scrollIntoView({block:'center'})}",x);await pg.wait_for_timeout(260);S.append(Image.open(io.BytesIO(await pg.locator('#resClip').screenshot())).convert('RGB').resize((960,540)))
        M=Image.new('RGB',(1920,810*1));[M.paste(s.resize((480,270)),((k%4)*480,(k//4)*270)) for k,s in enumerate(S)];M.crop((0,0,1920,540)).save(f'{R}/shots/clip_{t}.png');print('  ',pg.errs[:3],flush=True);await pg.close()
run(main)
