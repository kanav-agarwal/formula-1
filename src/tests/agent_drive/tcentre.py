# the middle of the screen: one message at a time. Stages crowded moments and prints who wins the spot. python tcentre.py id -> shots/centre_<n>.png
import sys;from h import *
S=[('box called, banner, slow corner',"car.box=true;car.next='H';banner('Overtake Mode','Extra energy this lap')",'far'),('pit entry near, banner',"car.box=true;banner('Overtake Mode','x')",'near'),('pit entry near, blue flag, penalty',"car.box=true;car.blue=ai[0];banner('Penalty: 5 s','Speeding')",'near'),
 ('yellow and banner',"addYellow((car.idx+60)%N,true,30,false,'test');banner('Overtake Mode','x')",'far'),('yellow and penalty',"banner('Penalty: 5 s','Speeding')",'far'),('quiet',"yellows=[];B=null;car.blue=null;car.box=false",'far')]
async def main(b):
    t=sys.argv[1];pg=await load(b,t,'race',{'cam':'chase','pitdrv':'self'});w,h=map(int,os.environ.get('VP','1280x720').split('x'));await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(300);await pg.evaluate("()=>__t.drive(30,{ap:true})")
    for i,(n,js,pl) in enumerate(S):
        r=await pg.evaluate("([js,w])=>__t.ev(`(()=>{putCar(car,(PE0-Math.round(${w==='near'?200:900}/DS)+N)%N,0,50);car.v=50;${js};CENS.k='';const L=[];const o=cenDraw;hud(1/60);return CENS.k})()`)",[js,pl])
        await pg.evaluate("()=>{__t.ev('camInit=false');window.__FREEZE=false;window.__DRAW=true}");await pg.wait_for_timeout(350);await pg.evaluate("()=>{window.__FREEZE=true}");await pg.screenshot(path=R+f'/shots/centre_{w}_{i}.png');print(n,'->',r,flush=True)
    print(pg.errs[:3])
run(main)
