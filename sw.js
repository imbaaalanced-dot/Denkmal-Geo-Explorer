'use strict';
const SHELL='dge-shell-v09', MAPS='dge-maps-v09', LIMIT=12;
self.addEventListener('install',e=>e.waitUntil(caches.open(SHELL).then(c=>c.addAll(['./','./index.html','./3d.html','./region.html','./lidar.html','./lidar.js','./research.html','./research.js','./research/catalog.json','./region3d.html','./viewer-region3d.js','./region.js','./terrain.js','./terrain3d.js','./viewer3d.js'])).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('dge-')&&![SHELL,MAPS].includes(k)).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  const u=new URL(e.request.url);
  if(u.origin===self.location.origin&&e.request.mode==='navigate'){
    e.respondWith(fetch(e.request).catch(()=>caches.open(SHELL).then(c=>c.match(u.pathname.endsWith('/research.html')?'./research.html':u.pathname.endsWith('/lidar.html')?'./lidar.html':u.pathname.endsWith('/region3d.html')?'./region3d.html':u.pathname.endsWith('/region.html')?'./region.html':u.pathname.endsWith('/3d.html')?'./3d.html':'./index.html'))));return;
  }
  if(u.origin===self.location.origin&&['terrain.js','terrain3d.js','viewer3d.js','viewer-region3d.js','region.js','lidar.js','research.js','research/catalog.json'].some(n=>u.pathname===new URL('./'+n,self.location.href).pathname)){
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
