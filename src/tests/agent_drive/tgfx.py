# pictures of the graphics in chosen conditions, on the real graphics chip: python tgfx.py name shot [shot...]   shot = id:metres:cam:tod[:wx[:gfx]]  (cam chase|tcam|cockpit) -> shots/gfx_<name>.png, a sheet (3 wide)
# env: SET='{"look":"film"}' extra settings, EV='js' run in the game before each picture, V=40 speed m/s, WH=960x540, SETTLE=ms
import sys,io;from h import *;import h
from PIL import Image,ImageDraw
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'];w,hh=map(int,os.environ.get('WH','960x540').split('x'))
async def one(b,q):
    t,m,cam,tod,wx,gfx=(q.split(':')+['clear','ultra'][len(q.split(':'))-4:])[:6] if len(q.split(':'))<6 else q.split(':')
    pg=await load(b,t,'practice',{'gfx':gfx,'cam':cam,'traffic':'off','form':False,'tod':tod,'wx':wx,**json.loads(os.environ.get('SET','{}'))});log=[];pg.on('console',lambda c:log.append(c.text[:300]) if c.type in('error','warning') else None);await pg.set_viewport_size({'width':w,'height':hh})
    await pg.add_style_tag(content='body *{visibility:hidden !important} canvas#c,canvas:first-of-type{visibility:visible !important}')
    await pg.evaluate("([m,v,ev])=>{window.__DRAW=true;__t.ev(`{const i=Math.round(${m}/DS+N)%N;putCar(car,i,0,${v});car.prev=i}`);if(ev)__t.ev(ev);__t.ev('camInit=false')}",[float(m),float(os.environ.get('V','20')),os.environ.get('EV','')])
    await pg.wait_for_timeout(int(os.environ.get('SETTLE','1500')));await pg.evaluate("()=>__t.ev('camInit=false')");await pg.wait_for_timeout(300)
    im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB');ImageDraw.Draw(im).text((8,6),q,fill=(255,255,0));e=pg.errs[:2]+[x for x in log if 'GPU stall' not in x and 'ERR_' not in x and 'CORS' not in x][:3]
    if e:print(q,e,flush=True)
    await pg.close();return im
async def main(b):
    S=sys.argv[2:];F=[]
    for k in range(0,len(S),3):F+=await asyncio.gather(*[one(b,q) for q in S[k:k+3]])
    c=min(3,len(F)) if len(F)!=4 else 2;M=Image.new('RGB',(w*c,hh*((len(F)+c-1)//c)))
    for k,f in enumerate(F):M.paste(f,((k%c)*w,(k//c)*hh))
    M.save(f'{R}/shots/gfx_{sys.argv[1]}.png')
run(main)
