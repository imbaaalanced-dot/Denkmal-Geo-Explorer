'use strict';
const SHELL='dge-shell-v03', MAPS='dge-maps-v03', LIMIT=12;
self.addEventListener('install',e=>e.waitUntil(caches.open(SHELL).then(c=>c.addAll(['./','./index.html','./terrain.js'])).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('dge-')&&![SHELL,MAPS].includes(k)).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  const u=new URL(e.request.url);
  if(u.origin===self.location.origin&&e.request.mode==='navigate'){
    e.respondWith(fetch(e.request).catch(()=>caches.open(SHELL).then(c=>c.match('./index.html'))));return;
  }
  if(u.origin===self.location.origin&&u.pathname===new URL('./terrain.js',self.location.href).pathname){
    e.respondWith(fetch(e.request).catch(()=>caches.open(SHELL).then(c=>c.match(e.request)).then(r=>r||Response.error())));return;
  }
  if(u.origin!=='https://www.wms.nrw.de'||!u.pathname.startsWith('/geobasis/')||e.request.destination!=='image')return;
  e.respondWith((async()=>{
    const c=await caches.open(MAPS), saved=await c.match(e.request);
    if(saved)return saved;
    const r=await fetch(e.request);
    if(r.ok||r.type==='opaque'){try{await c.put(e.request,r.clone());let keys=await c.keys();while(keys.length>LIMIT)await c.delete(keys.shift());}catch(_){}}
    return r;
  })());
});
