import base64,re,time,os,json
R=os.path.dirname(os.path.abspath(__file__))  # folder that holds vegas-f1.html, tracks.js, vend/, fnt/, dist/
src=open(R+'/vegas-f1.html').read()
three=open(R+'/vend/package/build/three.min.js').read()
postfx=open(R+'/postfx.js').read()
ff=''
for w in (400,600,700,900):
    b=base64.b64encode(open(f'{R}/fnt/package/files/titillium-web-latin-{w}-normal.woff2','rb').read()).decode()
    ff+="@font-face{font-family:'Titillium Web';font-style:normal;font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}\n"%(w,b)
fontlinks='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Titillium+Web:wght@400;600;700;900&display=swap" rel="stylesheet">'
assert fontlinks in src
import glob,hashlib,shutil
ENVH={}
for f in sorted(glob.glob(R+'/env/*.js')):ENVH[os.path.basename(f)[:-3]]=hashlib.sha1(open(f,'rb').read()).hexdigest()[:10]
ENVLOADER=open(R+'/envdata.js').read().replace("'env/'+id+'.js'","'env/'+id+'.js?v='+window.F1ENV_H[id]").replace('window.F1ENV_IDS=','window.F1ENV_H=%s;window.F1ENV_IDS='%json.dumps(ENVH))
import json
ver=time.strftime('%Y%m%d%H%M%S')
def build(pwa):
    s=src.replace(fontlinks,'<style>'+ff+'</style>'+('\n<link rel="manifest" href="manifest.webmanifest"><link rel="icon" type="image/png" href="icon-f1-192.png"><link rel="apple-touch-icon" href="apple-touch-icon-f1.png"><meta name="theme-color" content="#07081a">' if pwa else ''))
    a='<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>';assert a in s
    s=s.replace(a,'<script>'+three+'</script>')
    a='src="title.webp"';assert s.count(a)==1  # the picture on the title screen
    s=s.replace(a,'src="data:image/webp;base64,%s"'%base64.b64encode(open(R+'/title.webp','rb').read()).decode())
    a='<script src="postfx.js"></script>';assert a in s
    s=s.replace(a,'<script>'+postfx+'</script>')
    a='<script src="gfx.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/gfx.js',encoding='utf-8').read()+'</script>')
    a='<script src="refl.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/refl.js',encoding='utf-8').read()+'</script>')
    a='<script src="vol.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/vol.js',encoding='utf-8').read()+'</script>')
    a='<script src="inst.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/inst.js',encoding='utf-8').read()+'</script>')
    a='<script src="landmarks.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/landmarks.js',encoding='utf-8').read()+'</script>')
    a='<script src="rain.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/rain.js',encoding='utf-8').read()+'</script>')
    a='<script src="tracks.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/tracks.js').read()+'</script>')
    a='<script src="pits.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/pits.js',encoding='utf-8').read()+'</script>')
    a='<script src="lines.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/lines.js',encoding='utf-8').read()+'</script>')
    a='<script src="fia.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/fia.js',encoding='utf-8').read()+'</script>')
    a='<script src="envdata.js"></script>';assert a in s
    # GitHub build: a loader that pulls in only this circuit's env/<id>.js (versioned by content hash).
    # Artifact build: no surroundings files can be served next to it, so it keeps the generic scenery.
    s=s.replace(a,'<script>'+ENVLOADER.replace('</script>','<\\/script>')+'</script>' if pwa else '')
    a='<script src="texb64.js"></script>';assert a in s
    s=s.replace(a,'<script>'+open(R+'/texb64.js').read()+'</script>')
    # the loading screen is drawn before the game starts: the game's own script waits as plain text and is run once a frame has been painted
    a='<script>\n{\nconst $=id=>';assert s.count(a)==1
    s=s.replace(a,'<script type="text/plain" id="game">\n{\nconst $=id=>')
    s=s.replace('</body>',"""<script>(()=>{let d=0;const go=()=>{if(d++)return;const g=document.getElementById('game'),s=document.createElement('script');s.textContent=g.textContent;g.remove();document.body.append(s)};requestAnimationFrame(()=>requestAnimationFrame(()=>setTimeout(go,0)));setTimeout(go,document.hidden?0:400)})()</script>
</body>""")
    if pwa:
        # updates: the page knows its own version; a newer worker tells it so, and it reloads from the menu only, once per version
        s=s.replace('</body>',"""<script>if('serviceWorker' in navigator&&location.protocol==='https:'&&window.self===window.top)addEventListener('load',()=>{const V='VERSION',S=navigator.serviceWorker;let nv='';
const go=()=>{if(!nv||nv===V||state!=='start')return;try{if(sessionStorage.getItem('f1upd')===nv)return;sessionStorage.setItem('f1upd',nv)}catch(e){return}location.reload()};
S.addEventListener('message',e=>{if(e.data&&e.data.f1v){nv=e.data.f1v;go()}});
S.register('sw.js',{updateViaCache:'none'}).then(r=>{document.addEventListener('visibilitychange',()=>{if(!document.hidden){go();r.update().catch(()=>{})}})}).catch(()=>{});setInterval(go,5000)})</script>
</body>""".replace('VERSION',ver))
    return s
os.makedirs(R+'/dist',exist_ok=True)
shutil.rmtree(R+'/dist/env',ignore_errors=True)
if ENVH:shutil.copytree(R+'/env',R+'/dist/env')
open(R+'/dist/index.html','w').write(build(True))
open(R+'/dist/artifact.html','w').write(build(False))
ENVURLS=['./env/%s.js?v=%s'%(k,v) for k,v in ENVH.items()]
open(R+'/dist/sw.js','w').write("""// offline cache: opening the game fetches the newest version; the saved copy is used offline or when the network takes over 4 s.
// Circuit surroundings (env/*.js, several MB) live in their own cache that survives game updates; each file is versioned by
// content hash, downloaded in the background after install, and only re-downloaded when it changes.
const C='vegas-f1-%s',E='f1-env',FILES=['./','./index.html','./manifest.webmanifest','./icon-f1-192.png','./icon-f1-512.png','./apple-touch-icon-f1.png'],ENV=%s;
const envFill=()=>caches.open(E).then(async c=>{const want=new Set(ENV.map(u=>new URL(u,self.registration.scope).href));
  for(const k of await c.keys())if(!want.has(k.url))await c.delete(k);
  for(const u of ENV){if(await c.match(u))continue;try{const r=await fetch(u);if(r.ok)await c.put(u,r)}catch(e){}}});
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C&&k!==E).map(k=>caches.delete(k)))).then(()=>self.clients.claim()).then(()=>self.clients.matchAll({type:'window'})).then(cs=>cs.forEach(c=>c.postMessage({f1v:C.slice(9)}))));envFill()});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;const u=new URL(e.request.url);if(u.origin!==location.origin)return;
  if(u.pathname.includes('/env/')){e.respondWith(caches.open(E).then(async c=>{const hit=await c.match(e.request);if(hit)return hit;
    const r=await fetch(e.request).catch(()=>null);if(r&&r.ok)c.put(e.request,r.clone());return r||new Response('',{status:503})}));return}
  if(e.request.mode==='navigate'){const net=fetch(e.request.url,{cache:'no-cache'}).then(async r=>{if(!r.ok)return null;const k=r.clone();e.waitUntil(caches.open(C).then(c=>c.put('./index.html',k)).catch(()=>{}));return r}).catch(()=>null);
    e.respondWith((async()=>{const hit=await(await caches.open(C)).match('./index.html');const r=await(hit?Promise.race([net,new Promise(f=>setTimeout(f,4000))]):net);return r||hit||new Response('Offline',{status:503})})());e.waitUntil(net);return}
  e.respondWith(caches.open(C).then(async c=>{const key=e.request;const hit=await c.match(key,{ignoreSearch:true});
    const net=fetch(e.request).then(r=>{if(r&&r.ok)c.put(key,r.clone());return r}).catch(()=>null);
    return hit||(await net)||new Response('Offline',{status:503})}))});
"""%(ver,json.dumps(ENVURLS)))
open(R+'/dist/manifest.webmanifest','w').write('''{"name":"Grand Prix 26","short_name":"F1","start_url":"./","scope":"./","display":"fullscreen","orientation":"landscape","background_color":"#07081a","theme_color":"#07081a",
"icons":[{"src":"icon-f1-192.png","sizes":"192x192","type":"image/png","purpose":"any maskable"},{"src":"icon-f1-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]}''')
# the icons are finished pictures (tools/make_icons.py draws them). Phones keep icons for a long time: give a new design new file names
for f in glob.glob(R+'/dist/*icon*.png'):os.remove(f)
for f in glob.glob(R+'/icons/*.png'):shutil.copy(f,R+'/dist/')
print({f:os.path.getsize(R+'/dist/'+f) for f in os.listdir(R+'/dist') if os.path.isfile(R+'/dist/'+f)},len(ENVH),'circuit surroundings in dist/env')
