'use strict';
const CACHE='dge-wms-v1';
self.addEventListener('install',()=>{self.skipWaiting();});
self.addEventListener('activate',e=>{e.waitUntil(self.clients.claim());});
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url);
 if(e.request.method!=='GET'||u.hostname!=='www.wms.nrw.de'||!/REQUEST=GetMap/i.test(u.search))return;
 e.respondWith(caches.open(CACHE).then(async c=>{
  const hit=await c.match(e.request);
  if(hit)return hit;
  try{
   const res=await fetch(e.request);
   if(res.ok)c.put(e.request,res.clone());
   return res;
  }catch(err){
   const fallback=await c.match(e.request);
   if(fallback)return fallback;
   throw err;
  }
 }));
});
