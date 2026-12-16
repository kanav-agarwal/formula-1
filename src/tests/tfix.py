# still views: python tfix.py id name:offset_expr:height:back ... -> shots/fix_<id>_<name>.png
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_drive'));from h import *
async def main(b):
    R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));t=sys.argv[1]
    pg=await load(b,t,'practice',{'traffic':'off','gfx':'perf'})
    await pg.set_viewport_size({'width':900,'height':500});await pg.add_style_tag(content='body>*:not(canvas):not(:has(canvas)){display:none!important} #hud,.hud,#top,#dash{display:none!important}');await pg.evaluate("()=>{for(const e of document.querySelectorAll('body *'))if(e.tagName!=='CANVAS'&&!e.querySelector('canvas'))e.style.visibility='hidden'}")
    for a in sys.argv[2:]:
        n,e,h,bk=a.split(':')
        v=await pg.evaluate("([e,h,b])=>__t.ev(`(()=>{const i=((${e})%N+N)%N,c=Math.cos(HD[i]),s=Math.sin(HD[i]);putCar(car,(i-4+N)%N,0,0);return [PX[i]-c*${b},${h},PZ[i]-s*${b},PX[i]+c*60,0,PZ[i]+s*60]})()`)",[e,h,bk])
        await pg.evaluate("v=>{window.CAMFIX=v}",v);await pg.wait_for_timeout(2500);await pg.screenshot(path=f'{R}/shots/fix_{t}_{n}.png')
    print(t,pg.errs[:2])
run(main)
