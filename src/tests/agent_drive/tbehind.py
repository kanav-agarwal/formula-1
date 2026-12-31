# the cue for a car behind or alongside, and for a defending move used: python tbehind.py [id] -> what the middle shows, shots/behind_<n>.png; then how often it shows and changes in a real race (needs a circuit with defending zones: not Monaco)
import sys;from h import *;import h
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
S=[('nobody near',-200,0,0),('right behind',-14,0,0),('behind, on the left',-12,-3,0),('move used',-14,2,1),('alongside, right',-2,3.2,0)]
async def main(b):
    t=sys.argv[1] if len(sys.argv)>1 else 'it-1922'
    pg=await load(b,t,'race',{'cam':'cockpit','gfx':'bal','gridN':4,'tod':'day','form':False});await pg.set_viewport_size({'width':844,'height':390});await pg.evaluate("()=>__t.drive(3)")
    for k,(n,d,dl,m) in enumerate(S):
        await pg.evaluate("""([d,dl,m])=>__t.ev(`raceState='race';raceT=(window.__rt=(window.__rt||60)+5);{const z=DZN[0],i=(z.bp-150+N)%N;putCar(car,i,0,70);car.lap=2;car.blue=null;ai.forEach((c,q)=>{putCar(c,(i+Math.round((q?-300-q*20:${d})/DS)+N)%N,q?0:${dl},70);c.lap=2});B=null;rcLog.length=0;CENS.k='';if(${m})car.dm={k:DZI[i],lap:2,dir:1,lo:0,hi:0,uLo:0,uHi:0,n:1,home:0,done:false,bl:null};else car.dm=null};camInit=false`)""",[d,dl,m])
        r=await pg.evaluate("()=>__t.ev(`JSON.stringify(behindHint())`)");await pg.evaluate("()=>{window.__FREEZE=false;window.__DRAW=true}");await pg.wait_for_timeout(250);await pg.evaluate("()=>{window.__FREEZE=true}");await pg.screenshot(path=R+f'/shots/behind_{k}.png')
        print(n,'=>',r,'shown:',await pg.evaluate("()=>__t.ev('CENS.k')"),flush=True)
    print(pg.errs[:2]);await pg.close()
    pg=await load(b,t,'race',{'gridN':21,'laps':3,'slot':'mid','form':False})
    r=await pg.evaluate("""()=>{window.__BOT=true;const T=__t;T.ev('car.pref=0;car.skill=.95;car.lane=0');let n=0,on=0,ch=0,last='',hold=0;T.drive(150,{rec:()=>{if(n++%6)return;const h=T.ev('behindHint()'),x=h?h[0]:'';if(h)on++;if(/Hold/.test(x))hold++;if(x!==last)ch++;last=x}});return{shown_pct:Math.round(on/(n/6)*100),changes:ch,hold}}""")
    print('race, 150 s:',r,pg.errs[:2])
run(main)
