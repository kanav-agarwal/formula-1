// offline cache: opening the game fetches the newest version; the saved copy is used offline or when the network takes over 4 s.
// Circuit surroundings (env/*.js, several MB) live in their own cache that survives game updates; each file is versioned by
// content hash, downloaded in the background after install, and only re-downloaded when it changes.
const C='vegas-f1-20261228115333',E='f1-env',FILES=['./','./index.html','./manifest.webmanifest','./icon-f1-192.png','./icon-f1-512.png','./apple-touch-icon-f1.png'],ENV=["./env/ae-2009.js?v=faf48104de", "./env/at-1969.js?v=864f8492db", "./env/au-1953.js?v=9064023beb", "./env/az-2016.js?v=90dee08ead", "./env/be-1925.js?v=360904a397", "./env/bh-2002.js?v=ed0bd63f37", "./env/br-1940.js?v=03d6092580", "./env/ca-1978.js?v=52a5482523", "./env/cn-2004.js?v=53d7ea5f02", "./env/es-1991.js?v=6b75e597c2", "./env/es-2026.js?v=ad09be390e", "./env/gb-1948.js?v=34eb50b451", "./env/hu-1986.js?v=197914e273", "./env/it-1922.js?v=bcfae19766", "./env/jp-1962.js?v=7dea25b419", "./env/mc-1929.js?v=d5431e1553", "./env/mx-1962.js?v=7e9e6e138d", "./env/nl-1948.js?v=dda2cbad73", "./env/qa-2004.js?v=0647215ab1", "./env/sa-2021.js?v=5323b39fef", "./env/sg-2008.js?v=497d22c74a", "./env/us-2012.js?v=de85b50816", "./env/us-2022.js?v=c28031710f"];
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
