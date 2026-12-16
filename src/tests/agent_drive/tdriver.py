# driver choice: menu at three sizes, persistence, no duplicate seat, and one assisted lap per team: python tdriver.py [track]
import sys;from h import *
async def main(b):
    t=sys.argv[1] if len(sys.argv)>1 else 'gb-1948'
    pg=await b.new_page(viewport={'width':1280,'height':720});E=[];pg.on('pageerror',lambda e:E.append(str(e)))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'));pg.set_default_timeout(60000)
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.evaluate("t=>localStorage.setItem('lvf1set',JSON.stringify({track:t,gfx:'perf',tod:'day',steer:'touch',assist:'full',voice:false,eng:false}))",t);await pg.reload();await pg.wait_for_timeout(2500)
    await pg.screenshot(path=R+'/shots/drv_home.png');print('default',await pg.inner_text('#meBtn'))
    await pg.click('[data-go=driver]');await pg.click('.dc[data-c=HAM]');await pg.wait_for_timeout(1200);await pg.screenshot(path=R+'/shots/drv_pick.png')
    for n,w,h in(('phone',390,844),('land',844,390)):
        await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(900);await pg.screenshot(path=R+f'/shots/drv_{n}.png')
    await pg.set_viewport_size({'width':1280,'height':720});await pg.click('#drvGo');print('back on',await pg.evaluate("document.querySelector('#start .view.on').id"))
    await pg.click('[data-go=race]');await pg.click('#v-race [data-drv]');await pg.click('#v-driver .back');print('back on',await pg.evaluate("document.querySelector('#start .view.on').id"));await pg.screenshot(path=R+'/shots/drv_race.png')
    await pg.reload();await pg.wait_for_timeout(2000);print('after reload',(await pg.inner_text('#meBtn')).replace('\n',' '),E);await pg.close()
    for d in ['HAM','VER','PER']:
        pg=await load(b,t,'race',{'gridN':21,'laps':3,'driver':d,'form':False,'fails':False});print(d,await pg.evaluate("()=>__t.ev(`JSON.stringify([ai.length,ai.filter(c=>c.code===car.code).length,new Set([car,...ai].map(c=>c.code)).size,[car,...ai].filter(c=>c.team===car.team).map(nm),car.boxAt])`)"),pg.errs);await pg.close()
    for d in ['ANT','LEC','NOR','VER','GAS','LAW','BEA','BOR','SAI','PER','ALO']:
        pg=await load(b,t,'practice',{'traffic':'off','driver':d});print(d,await pg.evaluate("()=>{const T=__t;T.drive(225,{});return [T.ev('car.team'),...T.laps.map(l=>+l.t.toFixed(2))]}"),pg.errs,flush=True);await pg.close()
run(main)
