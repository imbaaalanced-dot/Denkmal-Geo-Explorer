const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{let b=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});try{
let p=await b.newPage({viewport:{width:393,height:873},deviceScaleFactor:1,isMobile:true,hasTouch:true});let errors=[];p.on('pageerror',e=>errors.push(String(e)));
await p.goto('http://127.0.0.1:8765/region3d.html',{waitUntil:'domcontentloaded'});
await p.waitForFunction(()=>document.getElementById('status').textContent.includes('3D-Gelände bereit'),{},{timeout:60000});
assert.match(await p.locator('#meshInfo').textContent(),/10000 × 6000/);
await p.getByRole('button',{name:'Gedern',exact:true}).click();
await p.waitForFunction(()=>document.getElementById('detailState').textContent.includes('DGM1 aktiv')&&document.getElementById('status').textContent.includes('3D-Gelände bereit'),{},{timeout:60000});
assert.match(await p.locator('#meshInfo').textContent(),/1000 × 600/);
await p.locator('#texture').selectOption('historic');
await p.waitForFunction(()=>document.getElementById('status').textContent.includes('3D-Gelände bereit')&&document.getElementById('textureInfo').textContent.includes('Uraufnahme'),{},{timeout:60000});
await p.locator('#mix').fill('65');await p.locator('#top').click();
fs.mkdirSync('browser-results',{recursive:true});await p.screenshot({path:'browser-results/mobile-region3d.png',fullPage:true});
assert.deepEqual(errors,[]);console.log('Regional WebGL overview, Gedern DGM1 detail and historical texture passed');
}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
