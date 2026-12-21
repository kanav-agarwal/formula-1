# sound and game stop when the page is hidden (phone locked, app switched): python tbg.py [id]
import sys;from h import *
async def main(b):
    t=sys.argv[1] if len(sys.argv)>1 else 'gb-1948';pg=await load(b,t,'practice',{'eng':True,'sound':True})
    js="()=>__t.ev(`JSON.stringify([state,audio.ac&&audio.ac.state])`)"
    await pg.evaluate("()=>{window.__FREEZE=false}");await pg.mouse.click(160,90);await pg.wait_for_timeout(800);print('playing',await pg.evaluate(js))
    await pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))}");await pg.wait_for_timeout(300);print('hidden',await pg.evaluate(js))
    await pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))}");await pg.wait_for_timeout(300);print('back',await pg.evaluate(js),pg.errs)
run(main)
