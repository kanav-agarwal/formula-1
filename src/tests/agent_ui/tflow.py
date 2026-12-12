import asyncio,sys,json
from playwright.async_api import async_playwright
from common import *
ST="()=>({state:__t.state,rs:__t.rs,tyre:__t.car.tyre,temp:__t.car.temp,dmg:__t.car.dmg,wear:__t.car.wear,pen:__t.car.pen,strikes:__t.car.strikes,ai:__t.ai.length,B:__ev('B&&(B.a+\" | \"+B.b)'),lapValid:__ev('lapValid'),sec:__ev('best.sec'),track:__t.SET.track,tod:__t.SET.tod,hash:location.hash,views:[...document.querySelectorAll('#start .view.on')].map(e=>e.id),startOn:document.querySelector('#start').classList.contains('on')})"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        pg=await newpage(b,960,540)
        await pg.evaluate("localStorage.clear()")
        await setup(pg,2000,track='ca-1978',tod='day',tyre='S',traffic='off',laps=3,gridN=9,rules='standard')
        await start(pg,'practice')
        print('TT soft, traffic off:',await pg.evaluate(ST))
        await pg.keyboard.press('KeyB');await pg.wait_for_timeout(200)
        print('after B restart:',await pg.evaluate(ST))
        # sectors from another track leak?
        await pg.evaluate("()=>{__ev('best.sec=[11,12,13];saveSec()')}")
        await pg.keyboard.press('Escape');await pg.wait_for_timeout(200)
        await pg.click('#quit');await pg.click('#quit');await pg.wait_for_timeout(300)
        # race then quit then TT
        await start(pg,'race');await pg.wait_for_timeout(300)
        await pg.evaluate("()=>{__t.play(8);__t.car.dmg=.5;__t.car.tyre='H';__t.car.wear=.6;__t.car.pen=5;__t.car.strikes=2}")
        print('in race:',await pg.evaluate(ST))
        await pg.keyboard.press('Escape');await pg.wait_for_timeout(200)
        print('pause tag',await pg.inner_text('#pTag'),'| order head',await pg.inner_text('#pInfoHead'))
        await pg.click('#quit');await pg.click('#quit');await pg.wait_for_timeout(300)
        print('menu:',await pg.evaluate(ST))
        await pg.evaluate("document.querySelector('[data-go=practice]').click()");await pg.wait_for_timeout(200);await pg.evaluate("document.querySelector('[data-start=practice]').click()");await pg.wait_for_timeout(400)
        print('TT after race:',await pg.evaluate(ST))
        await pg.evaluate("()=>__t.play(3)")
        await pg.screenshot(path=SH+'/tt_after_race.png')
        await pg.keyboard.press('Escape');await pg.click('#quit');await pg.click('#quit');await pg.wait_for_timeout(300)
        # settings persistence: flip graphics row in settings
        await pg.evaluate("document.querySelector('[data-go=settings]').click()");await pg.wait_for_timeout(200)
        before=await pg.evaluate("localStorage.getItem('lvf1set')")
        await pg.click('#tabsMenu button[data-t=rules]');await pg.click('#rowsSet .srow[data-k=stewards] .arr[data-d=\"1\"]')
        await pg.click('#tabsMenu button[data-t=display]');await pg.click('#rowsSet .srow[data-k=tod] .arr[data-d=\"1\"]')
        after=json.loads(await pg.evaluate("localStorage.getItem('lvf1set')"))
        print('after flips stewards/rules/tod:',after.get('stewards'),after.get('rules'),after.get('tod'))
        await pg.reload(wait_until='domcontentloaded');await pg.wait_for_function("()=>window.__t");await pg.wait_for_timeout(1500)
        print('after reload SET:',await pg.evaluate("({st:__t.SET.stewards,rules:__t.SET.rules,tod:__t.SET.tod,sec:__ev('best.sec')})"))
        # calendar travel
        await pg.evaluate("document.querySelector('#calStrip .tc[data-id=\"be-1925\"]').click()");await pg.wait_for_timeout(200)
        print('hero after select:',await pg.inner_text('#hGp'),'|',await pg.inner_text('#miRace'))
        await pg.evaluate("document.querySelector('[data-go=race]').click()");await pg.wait_for_timeout(500)
        await pg.wait_for_function("()=>window.__t&&__t.TRK.id==='be-1925'",timeout=90000);await pg.wait_for_timeout(1500)
        print('after travel:',await pg.evaluate(ST),await pg.evaluate("document.querySelector('#v-race .vt').textContent"))
        print('race rows tod:',await pg.evaluate("document.querySelector('#rowsRace [data-k=tod] .sv').textContent"))
        print(pg.errs[:6])
        await b.close()
asyncio.run(main())
