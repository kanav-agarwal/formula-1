# frames through one lap: python tests/tlapshots.py ids [gfx] [cam] [n] -> shots/lap_<id>_<k>.png and a contact sheet shots/lapsheet_<id>.png
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
from PIL import Image
G=sys.argv[2] if len(sys.argv)>2 else 'bal';CAM=sys.argv[3] if len(sys.argv)>3 else 'chase';NS=int(sys.argv[4]) if len(sys.argv)>4 else 9
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for T in sys.argv[1].split(','):
            pg=await newpage(b,960,540);await setup(pg,track=T,gfx=G,cam=CAM,traffic='off',form=False)
            await start(pg,'practice');await pg.wait_for_timeout(800)
            L=await pg.evaluate("()=>__ev('N*DS')");fr=[]
            for k in range(NS):
                tgt=(k+.5)*L/NS
                for _ in range(80):
                    d=await pg.evaluate("()=>__ev('car.idx*DS')")
                    if d>=tgt-30 and d<tgt+200:break
                    await pg.evaluate("()=>__t.play(1.5)")
                await pg.evaluate("()=>__ev('camInit=false')");await pg.wait_for_timeout(900);f=f'{R}/shots/lap_{T}_{k}.png';await pg.screenshot(path=f);fr.append(f)
            M=Image.new('RGB',(480*3,270*((NS+2)//3)))
            for k,f in enumerate(fr):M.paste(Image.open(f).convert('RGB').resize((480,270)),((k%3)*480,(k//3)*270))
            M.save(f'{R}/shots/lapsheet_{T}.png');print(T,pg.errs[:3],flush=True);await pg.close()
        await b.close()
asyncio.run(main())
