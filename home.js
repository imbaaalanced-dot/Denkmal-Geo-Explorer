'use strict';
(async function(){
const $=id=>document.getElementById(id),status=$('offlineStatus'),scope=new URL('./',location.href),prefix='dge-offline-100-';
let manifest=null,selected=null,busy=false,installEvent=null;
function msg(t){status.textContent=t;}
function connection(){$('connection').textContent=navigator.onLine?'Online':'Offline';}connection();window.addEventListener('online',connection);window.addEventListener('offline',connection);
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();installEvent=e;$('install').hidden=false;$('installHint').textContent='Als eigenständige Web-App installierbar.';});
$('install').onclick=async()=>{if(!installEvent)return;await installEvent.prompt();let r=await installEvent.userChoice;installEvent=null;$('install').hidden=true;$('installHint').textContent=r.outcome==='accepted'?'Installation vom Browser angenommen.':'Installation im Browser-Menü möglich.';};
window.addEventListener('appinstalled',()=>{$('install').hidden=true;$('installHint').textContent='Web-App installiert.';});
const fmt=n=>(n/1e6).toFixed(1).replace('.',',')+' MB';
function button(t,fn){let b=document.createElement('button');b.textContent=t;b.onclick=fn;return b;}
function text(tag,t){let e=document.createElement(tag);e.textContent=t;return e;}
function cacheName(p){return prefix+manifest.revision+'-'+p.id;}
function fileUrl(f){let u=new URL(f.path,scope);if(u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname)||!/^([a-z0-9._-]+\/)*[a-z0-9._-]+$/i.test(f.path)||f.path.split('/').includes('..'))throw Error('Ungültiger Paketpfad');return u.href;}
async function isSaved(p){if(!await caches.has(cacheName(p)))return false;let c=await caches.open(cacheName(p));return !!await c.match(new URL('__complete__',scope).href);}
async function storage(){try{let e=await navigator.storage.estimate();$('storage').textContent='Browser-Speicher: '+fmt(e.usage||0)+' belegt · '+fmt(e.quota||0)+' Kontingent (Schätzung).';}catch{$('storage').textContent='Speicherkontingent nicht verfügbar.';}}
async function render(){if(!manifest)return;$('packs').replaceChildren();$('blocks').replaceChildren();$('block').replaceChildren();for(let p of manifest.packages.filter(p=>!p.bbox))$('packs').append(await card(p));for(let j=2;j>=0;j--)for(let i=0;i<5;i++){let p=manifest.packages.find(p=>p.id==='detail-'+i+'-'+j),b=button(String.fromCharCode(65+i)+(j+1),()=>{selected=p.id;render();});b.className=(selected===p.id?'active ':'')+(await isSaved(p)?'saved':'');b.disabled=busy;$('blocks').append(b);}if(selected){let p=manifest.packages.find(p=>p.id===selected);$('block').append(await card(p));}await storage();}
async function card(p){let e=document.createElement('div');e.className='pack';let saved=await isSaved(p);e.append(text('h3',p.name),text('p',p.description),text('small',fmt(p.bytes)+' · '+p.files.length+' Dateien · '+(saved?'Gespeichert':'Nicht gespeichert')));let row=document.createElement('div');row.className='actions';let b=button(saved?'Erneut laden':'Speichern',()=>save(p));b.disabled=busy;row.append(b);if(saved){let d=button('Entfernen',async()=>{if(confirm(p.name+' aus Offline-Speicher entfernen?')){await caches.delete(cacheName(p));msg('Paket entfernt.');await render();}});d.disabled=busy;row.append(d);}e.append(row);return e;}
async function save(p){if(busy)return;busy=true;await render();let progress=$('progress');progress.hidden=false;progress.max=p.bytes;progress.value=0;let name=cacheName(p),done=0;try{
for(let id of p.requires||[]){let dep=manifest.packages.find(v=>v.id===id);if(!dep||!await isSaved(dep))throw Error('Bitte zuerst die Regionalübersicht speichern.');}
if(!navigator.onLine)throw Error('Zum Download ist Internet erforderlich.');
try{await navigator.storage.persist?.();}catch{}
let estimate=await navigator.storage.estimate?.();if(estimate?.quota&&estimate.quota-estimate.usage<p.bytes*1.1)throw Error('Nicht genügend freier Browser-Speicher.');
await caches.delete(name);let cache=await caches.open(name);
for(let f of p.files){let u=fileUrl(f),r=await fetch(u,{cache:'no-store'});if(!r.ok)throw Error('Download fehlgeschlagen: '+f.path);let b=await r.arrayBuffer();if(b.byteLength!==f.bytes)throw Error('Dateigröße stimmt nicht: '+f.path);let hash=await crypto.subtle.digest('SHA-256',b);if(Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('')!==f.sha256)throw Error('Prüfsumme falsch: '+f.path);await cache.put(u,new Response(b,{headers:{'Content-Type':r.headers.get('Content-Type')||'application/octet-stream'}}));done+=f.bytes;progress.value=done;msg(p.name+' · '+fmt(done)+' von '+fmt(p.bytes));}
await cache.put(new URL('__complete__',scope).href,new Response(manifest.revision));msg(p.name+' vollständig gespeichert und geprüft.');
}catch(e){if(done>0)await caches.delete(name);msg('Nicht abgeschlossen: '+e.message);}finally{busy=false;progress.hidden=true;await render();}}
$('backup').onclick=()=>{let data={version:1,crs:'EPSG:25832',created:new Date().toISOString(),registers:{}};for(let key of ['dge-notes-v1','dge-region-v1','dge-research-v1']){try{data.registers[key]=JSON.parse(localStorage.getItem(key)||'[]');}catch{data.registers[key]=[];}}let u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=u;a.download='denkmal-geo-forschungssicherung.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);};
try{if(!('serviceWorker' in navigator)||!('caches' in window)||!crypto.subtle)throw Error('Dieser Browser unterstützt den Offline-Modus nicht.');await navigator.serviceWorker.register('./sw.js');await navigator.serviceWorker.ready;let r=await fetch('offline-packs.json');if(!r.ok)throw Error('Paketverzeichnis fehlt');manifest=await r.json();if(manifest.version!=='1.0'||!Array.isArray(manifest.packages))throw Error('Ungültiges Paketverzeichnis');msg('Paketverzeichnis bereit.');await render();}catch(e){msg(e.message);}
})();
