# what the driver sees coming up to the pit entry with a stop called: python tentry.py ids|all [metres before the entry,...] [cam] -> shots/entry_<id>.png
import sys,io;from h import *;import h
from PIL import Image,ImageDraw
from tids import ALL
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
D=[float(x) for x in (sys.argv[2] if len(sys.argv)>2 else '70,25').split(',')];CAM=sys.argv[3] if len(sys.argv)>3 else 'chase'
async def main(b):
    for t in (ALL if sys.argv[1]=='all' else sys.argv[1].split(',')):
        pg=await load(b,t,'race',{'gridN':2,'laps':10,'form':False,'vsc':False,'fails':False,'slot':'pole','assist':'full','pitdrv':'self','gfx':'bal','cam':CAM,'tod':'day'})
        await pg.set_viewport_size({'width':800,'height':450});await pg.evaluate("()=>__t.drive(1)");fr=[]
        for d in D:
            await pg.evaluate("""d=>{__t.ev("raceState='race';car.pit=null;car.lap=1;car.box=true;{const i=(PE0-Math.round("+d+"/DS)+2*N)%N,l=((QX[0]-PX[PE0])*-Math.sin(HD[PE0])+(QZ[0]-PZ[PE0])*Math.cos(HD[PE0]))*(1-ease(("+d+"-40)/110));putCar(car,i,l,20);car.prev=i}ai.forEach(c=>{const i=(PE0+(N>>1))%N;putCar(c,i,0,0);c.prev=i});camInit=false");window.__DRAW=true}""",d)
            await pg.wait_for_timeout(450);fr.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB'));await pg.evaluate("()=>{window.__DRAW=false}")
        M=Image.new('RGB',(480*len(fr),270))
        for k,f in enumerate(fr):M.paste(f.resize((480,270)),(480*k,0))
        ImageDraw.Draw(M).text((200,250),t,fill=(255,255,0));M.save(f'{R}/shots/entry_{t}.png');print(t,pg.errs[:1],flush=True);await pg.close()
run(main)
