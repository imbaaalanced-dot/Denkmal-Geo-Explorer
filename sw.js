'use strict';
const SHELL='dge-shell-v100', MAPS='dge-maps-v100', LIMIT=12;
self.addEventListener('install',e=>e.waitUntil(caches.open(SHELL).then(c=>c.addAll(['./','./home.html','./home.js','./manifest.webmanifest','./icons/icon-192.png','./icons/icon-512.png','./offline-packs.json','./index.html','./3d.html','./region.html','./lidar.html','./lidar.js','./research.html','./research.js','./research/catalog.json','./research/located.geojson','./region3d.html','./viewer-region3d.js','./region.js','./terrain.js','./terrain3d.js','./viewer3d.js'])).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('dge-')&&![SHELL,MAPS].includes(k)&&!k.startsWith('dge-offline-100-')).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  const u=new URL(e.request.url);
  if(u.origin===self.location.origin&&e.request.mode==='navigate'){
    e.respondWith(fetch(e.request).catch(()=>caches.open(SHELL).then(c=>c.match(u.pathname.endsWith('/home.html')?'./home.html':u.pathname.endsWith('/research.html')?'./research.html':u.pathname.endsWith('/lidar.html')?'./lidar.html':u.pathname.endsWith('/region3d.html')?'./region3d.html':u.pathname.endsWith('/region.html')?'./region.html':u.pathname.endsWith('/3d.html')?'./3d.html':'./index.html'))));return;
  }
  if(u.origin===self.location.origin&&['terrain.js','terrain3d.js','viewer3d.js','viewer-region3d.js','region.js','lidar.js','research.js','research/catalog.json','research/located.geojson','home.js','manifest.webmanifest','offline-packs.json','icons/icon-192.png','icons/icon-512.png'].some(n=>u.pathname===new URL('./'+n,self.location.href).pathname)){
    e.respondWith(fetch(e.request).catch(()=>caches.open(SHELL).then(c=>c.match(e.request)).then(r=>r||Response.error())));return;
  }
  if(u.origin===self.location.origin&&['region/','terrain/','textures/','lidar/'].some(p=>u.pathname.startsWith(new URL('./'+p,self.location.href).pathname))){
    e.respondWith((async()=>{
      try{let r=await fetch(e.request);if(r.ok)return r;}catch(_){}
      let shell=await caches.open(SHELL),meta=await shell.match('./offline-packs.json'),revision=null;
      if(meta)try{revision=(await meta.json()).revision;}catch(_){}
      if(revision)for(let k of await caches.keys())if(k.startsWith('dge-offline-100-'+revision+'-')){
        let c=await caches.open(k);if(!await c.match(new URL('./__complete__',self.location.href).href))continue;
        let r=await c.match(e.request);if(r)return r;
      }
      return new Response('Offline-Daten nicht gespeichert',{status:503});
    })());return;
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
