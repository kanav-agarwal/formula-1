import base64,re,time,os
src=open('/home/claude/vegas-f1.html').read()
three=open('/home/claude/vend/package/build/three.min.js').read()
postfx=open('/home/claude/postfx.js').read()
ff=''
for w in (400,600,700,900):
    b=base64.b64encode(open(f'/home/claude/fnt/package/files/titillium-web-latin-{w}-normal.woff2','rb').read()).decode()
    ff+="@font-face{font-family:'Titillium Web';font-style:normal;font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}\n"%(w,b)
fontlinks='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Titillium+Web:wght@400;600;700;900&display=swap" rel="stylesheet">'
assert fontlinks in src
def build(pwa):
    s=src.replace(fontlinks,'<style>'+ff+'</style>'+('\n<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-192.png"><meta name="theme-color" content="#07081a">' if pwa else ''))
    a='<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>';assert a in s
    s=s.replace(a,'<script>'+three+'</script>')
    a='<script src="postfx.js"></script>';assert a in s
    s=s.replace(a,'<script>'+postfx+'</script>')
    a='<script src="tracks.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open('/home/claude/tracks.js').read()+'</script>')
    a='<script src="envdata.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open('/home/claude/envdata.js').read()+'</script>')
    a='<script src="texb64.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open('/home/claude/texb64.js').read()+'</script>')
    if pwa:
        s=s.replace('</body>',"<script>if('serviceWorker' in navigator&&location.protocol==='https:'&&window.self===window.top)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))</script>\n</body>")
    return s
os.makedirs('/home/claude/dist',exist_ok=True)
open('/home/claude/dist/index.html','w').write(build(True))
open('/home/claude/dist/artifact.html','w').write(build(False))
ver=time.strftime('%Y%m%d%H%M%S')
open('/home/claude/dist/sw.js','w').write("""// offline cache: the game loads from the phone's cache first, then quietly updates when there is a connection
const C='vegas-f1-%s',FILES=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;const u=new URL(e.request.url);if(u.origin!==location.origin)return;
  e.respondWith(caches.open(C).then(async c=>{const key=e.request.mode==='navigate'?'./index.html':e.request;const hit=await c.match(key,{ignoreSearch:true});
    const net=fetch(e.request).then(r=>{if(r&&r.ok)c.put(key,r.clone());return r}).catch(()=>null);
    return hit||(await net)||new Response('Offline',{status:503})}))});
"""%ver)
open('/home/claude/dist/manifest.webmanifest','w').write('''{"name":"Las Vegas Grand Prix","short_name":"Vegas GP","start_url":"./","scope":"./","display":"fullscreen","orientation":"landscape","background_color":"#07081a","theme_color":"#07081a",
"icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]}''')
from PIL import Image,ImageDraw,ImageFont
for n in (192,512):
    im=Image.new('RGB',(n,n),'#07081a');d=ImageDraw.Draw(im)
    for y in range(n):
        t=y/n;d.line([(0,y),(n,y)],fill=(int(7+40*t),int(8+10*t),int(26+50*t)))
    k=n/512
    d.polygon([(150*k,380*k),(250*k,120*k),(300*k,120*k),(200*k,380*k)],fill='#ff2e88')
    d.polygon([(230*k,380*k),(330*k,120*k),(360*k,120*k),(260*k,380*k)],fill='#b26bff')
    try:f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(84*k))
    except Exception:f=ImageFont.load_default()
    d.text((n/2,430*k),'VEGAS GP',font=f,fill='#f4f2ff',anchor='mm')
    im.save(f'/home/claude/dist/icon-{n}.png')
print({f:os.path.getsize('/home/claude/dist/'+f) for f in os.listdir('/home/claude/dist')})
