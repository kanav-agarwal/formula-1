# what each circuit looks like from the car: python tvibe.py ids|all [n] [cam] [tod|real] [name] -> shots/vibe_<name>_<id>.png, n views spread over the lap
# (jumps from spot to spot on the real graphics chip, so it takes seconds). VIBE_AT=1200,1500 gives exact metres instead. Prints buildings, triangles and page errors.
import sys,io;from h import *;import h
from PIL import Image
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
A=sys.argv+['']*5;NV=int(A[2] or 9);CAM=A[3] or 'chase';TOD=A[4] or 'real';NAME=A[5] or 'now'
async def main(b):
    from tids import ALL
    for t in (ALL if A[1]=='all' else A[1]).split(','):
        T=[x for x in json.loads(open(R+'/tracks.js',encoding='utf8').read().split('=',1)[1].rstrip().rstrip(';')) if x['id']==t][0]
        pg=await load(b,t,'practice',{'gfx':'bal','cam':CAM,'traffic':'off','form':False,'tod':T['tod'] if TOD=='real' else TOD});await pg.set_viewport_size({'width':640,'height':360})
        await pg.add_style_tag(content='body *{visibility:hidden !important} canvas#c,canvas:first-of-type{visibility:visible !important}')
        L=await pg.evaluate("()=>__t.ev('N*DS')");at=[float(x) for x in os.environ['VIBE_AT'].split(',')] if os.environ.get('VIBE_AT') else [(k+.5)*L/NV for k in range(NV)];fr=[]
        for m in at:
            await pg.evaluate(f"()=>{{window.__DRAW=true;__t.ev(`{{const i=Math.round({m}/DS+N)%N;putCar(car,i,0,20);car.prev=i}};camInit=false`)}}");await pg.wait_for_timeout(450);await pg.evaluate("()=>__t.ev('camInit=false')");await pg.wait_for_timeout(200)
            fr.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB'));await pg.evaluate("()=>{window.__DRAW=false}")
        c=3;M=Image.new('RGB',(640*c,360*((len(fr)+c-1)//c)))
        for k,f in enumerate(fr):M.paste(f,((k%c)*640,(k//c)*360))
        M.save(f'{R}/shots/vibe_{NAME}_{t}.png');print(t,await pg.evaluate("()=>JSON.stringify([window.__ENV||0,__t.ev('R3.info.render.triangles')])"),pg.errs[:2],flush=True);await pg.close()
run(main)
