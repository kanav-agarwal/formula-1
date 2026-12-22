# what the driver sees while steering through the pit lane: python tmanview.py id [cam] [tod] -> shots/manview_<id>_<cam>.png (drives with the same hands as tmanpit.py)
import sys,io,re;from h import *;import h
from PIL import Image
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
A=sys.argv+['']*3;CAM=A[2] or 'cockpit';TOD=A[3] or 'day'
src=open(R+'/tests/agent_drive/tmanpit.py',encoding='utf8').read();W=re.search(r'wheel\(m\)\{(.*?)\n  crews\(\)',src,re.S).group(1).rstrip().rstrip(',').rstrip('}')
async def main(b):
    pg=await load(b,A[1],'race',{'gridN':8,'laps':10,'form':False,'vsc':False,'fails':False,'rules':'casual','slot':'pole','assist':'full','pitdrv':'self','gfx':'bal','cam':CAM,'tod':TOD})
    await pg.set_viewport_size({'width':800,'height':450});await pg.evaluate("()=>__t.drive(1)")
    await pg.evaluate("""w=>{const T=__t;T.ev("raceState='race';car.lap=1;car.box=true;car.next='S';{const i=(PE0-60+N)%N;putCar(car,i,0,50);car.prev=i}ai.forEach((c,k)=>{c.box=k<3;const i=(PE0+(k<3?30+k*12:(N>>1)+k*20)+2*N)%N;putCar(c,i,0,30);c.prev=i;c.lap=1;c.next='H'});camInit=false");window.__w=T.ev('(m=>{'+w+'})')}""",W)
    pg.set_default_timeout(20000);fr=[]
    want=[('car.pit&&car.q>4',''),('car.pit&&car.q>=PIT.EM',''),('toBox(car)<70',''),('toBox(car)<28',''),('toBox(car)<12',''),("car.pit==='stop'&&car.pitE>.7",''),("car.pit==='out'&&(car.q-car.boxAt)*DS>5",''),("car.pit==='out'&&car.q>QL1",''),('!car.pit','')]
    for c,_ in want:
        await pg.evaluate("""c=>{const T=__t;for(let k=0;k<900&&!T.ev(c);k++){T.drive(1/24,{ap:false,ctl:()=>{T.ev('P').wheel=__w('good')}});T.ev('updateCrews(1/24)')}}""",c)
        await pg.evaluate("()=>{window.__DRAW=true}");await pg.wait_for_timeout(420);fr.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB'));await pg.evaluate("()=>{window.__DRAW=false}")
    M=Image.new('RGB',(2400,1350))
    for k,f in enumerate(fr):M.paste(f,((k%3)*800,(k//3)*450))
    M.resize((1920,1080)).save(f'{R}/shots/manview_{A[1]}_{CAM}.png');print(A[1],CAM,pg.errs[:2])
run(main)
