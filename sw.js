// offline cache: the game loads from the phone's cache first, then quietly updates when there is a connection
const C='vegas-f1-20261210111544',FILES=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;const u=new URL(e.request.url);if(u.origin!==location.origin)return;
  e.respondWith(caches.open(C).then(async c=>{const key=e.request.mode==='navigate'?'./index.html':e.request;const hit=await c.match(key,{ignoreSearch:true});
    const net=fetch(e.request).then(r=>{if(r&&r.ok)c.put(key,r.clone());return r}).catch(()=>null);
    return hit||(await net)||new Response('Offline',{status:503})}))});
