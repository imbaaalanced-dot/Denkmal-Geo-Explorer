const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{let b=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});try{
let c=await b.newContext({viewport:{width:393,height:873},deviceScaleFactor:1,isMobile:true,hasTouch:true}),p=await c.newPage(),errors=[];p.on('pageerror',e=>errors.push(String(e)));
await p.goto('http://127.0.0.1:8765/home.html',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>document.getElementById('offlineStatus').textContent.includes('bereit'),{},{timeout:30000});
assert.equal(await p.locator('.tile').count(),6);
await p.locator('#packs .pack').first().getByRole('button',{name:'Speichern',exact:true}).click();
await p.waitForFunction(()=>document.getElementById('offlineStatus').textContent.includes('vollständig gespeichert'),{},{timeout:120000});
await c.setOffline(true);
await p.goto('http://127.0.0.1:8765/region.html',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>document.getElementById('demState').textContent==='5 m bereit'&&document.getElementById('status').textContent.includes('dop bereit')&&document.getElementById('status').textContent.includes('ura bereit'),{},{timeout:30000});
await p.goto('http://127.0.0.1:8765/region3d.html',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>document.getElementById('status').textContent.includes('3D-Gelände bereit'),{},{timeout:30000});
await p.goto('http://127.0.0.1:8765/research.html',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>document.getElementById('total').textContent==='12');
await p.goto('http://127.0.0.1:8765/home.html',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>document.getElementById('offlineStatus').textContent.includes('bereit'));assert.match(await p.locator('#packs .pack').first().textContent(),/Gespeichert/);await p.screenshot({path:'browser-results/mobile-home-offline.png',fullPage:true});
assert.deepEqual(errors,[]);console.log('Offline browser smoke: actual verified regional package, disconnected 2D/3D/source atlas and home');
}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
