# crowded screens: long race control messages, a long radio call and a banner at once. python tmsgs.py id -> shots/msgs_<cam>_<w>.png; the side column must stay off the middle and off the mirrors
import sys;from h import *
import h
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
async def main(b):
    t=sys.argv[1] if len(sys.argv)>1 else 'gb-1948'
    for cam in('cockpit','chase'):
        pg=await load(b,t,'race',{'cam':cam,'gfx':os.environ.get('GFX','bal'),'gridN':21,'tod':'day'})
        await pg.evaluate("()=>__t.drive(14,{ap:true})")
        for w,h_ in((844,390),(667,375),(1280,720)):
            await pg.set_viewport_size({'width':w,'height':h_});await pg.wait_for_timeout(200)
            await pg.evaluate("""()=>{__t.ev(`rcLog.length=0;rc('Incident · VER and ANT · under investigation','note');rc('Penalty · ANT · 10 s · Forcing off the track: VER · reckless','pen');rc('Yellow flag · Turn 12 · car stopped on the racing line','flag');banner('Overtake Mode','Extra energy for the rest of this lap, press the button');RADIO={t:'Norris behind, one point two seconds and closing. He is on fresher tyres, so defend into turn one and save some battery.',pri:1,life:9};camInit=false`);window.__FREEZE=false;window.__DRAW=true}""")
            await pg.wait_for_timeout(500);await pg.evaluate("()=>{window.__FREEZE=true}");await pg.screenshot(path=R+f'/shots/msgs_{cam}_{w}.png');await pg.evaluate("()=>{window.__DRAW=false}")
        print(cam,pg.errs[:2],flush=True);await pg.close()
run(main)
