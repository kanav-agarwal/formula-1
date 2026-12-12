import asyncio,sys,json
from playwright.async_api import async_playwright
from common import *
JS_HIT="""()=>{const r=[];for(const sel of ['[data-go=race]','[data-go=practice]','[data-go=settings]','#calL','#calR']){const e=document.querySelector(sel);const b=e.getBoundingClientRect();const x=b.left+b.width/2,y=b.top+b.height/2;const h=document.elementFromPoint(x,y);r.push([sel,Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height),h&&(h===e||e.contains(h))?'ok':'COVERED by '+(h&&(h.className||h.id||h.tagName))])}return r}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for (w,h) in [(844,390),(390,844),(480,270),(667,375),(1280,720)]:
            touch=w<900
            pg=await newpage(b,w,h,touch)
            await setup(pg,2500,track='ca-1978',tod='day',steer='touch',assist='full',laps=3,gridN=21,rules='standard',slot='mid')
            await pg.screenshot(path=f'{SH}/home_{w}x{h}.png')
            print(w,h,'home',await pg.evaluate(JS_HIT))
            await pg.evaluate("document.querySelector('[data-go=race]').click()");await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{SH}/racemenu_{w}x{h}.png')
            print(' start btn',await pg.evaluate("()=>{const e=document.querySelector('[data-start=race]'),b=e.getBoundingClientRect();const h=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return [Math.round(b.top),Math.round(b.bottom),innerHeight,h===e||e.contains(h)]}"))
            await pg.evaluate("document.querySelector('[data-start=race]').click()");await pg.wait_for_timeout(500)
            await pg.evaluate("()=>{__t.play(12);__ev('radio(\"Box, box. Box this lap for Hards. This is the optimum lap and a long message to wrap.\",2)');__ev('rc(\"Yellow flag · Turn 3 · test\",\"flag\")');__ev('rc(\"Track limits · VER · strike 1\",\"warn\")')}")
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f'{SH}/race_{w}x{h}.png')
            print(' btns',await pg.evaluate("()=>[...document.querySelectorAll('#topBtns button,.pad')].filter(e=>e.offsetParent).map(e=>{const b=e.getBoundingClientRect();return [e.id,Math.round(b.left),Math.round(b.top),Math.round(b.right),Math.round(b.bottom)]})"))
            await pg.evaluate("document.querySelector('#menuBtn').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))");await pg.wait_for_timeout(400)
            await pg.screenshot(path=f'{SH}/pause_{w}x{h}.png')
            print(' pause',await pg.evaluate("()=>[...document.querySelectorAll('#p-main button')].filter(e=>!e.hidden).map(e=>{const b=e.getBoundingClientRect();const h=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return [e.id,Math.round(b.top),Math.round(b.bottom),h===e||e.contains(h)]})"),'H',h)
            print(' errs',pg.errs[:5])
            await pg.context.close()
        await b.close()
asyncio.run(main())
