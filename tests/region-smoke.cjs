const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{let b=await chromium.launch({headless:true});try{
 const p=await b.newPage({viewport:{width:393,height:873},deviceScaleFactor:1,isMobile:true,hasTouch:true});
 let errors=[];p.on('pageerror',e=>errors.push(String(e)));
 await p.goto('http://127.0.0.1:8765/region.html',{waitUntil:'domcontentloaded'});
 assert.match(await p.locator('#width').textContent(),/10\.00 km/);
 await p.getByRole('button',{name:'Gedern',exact:true}).click();
 assert.match(await p.locator('#width').textContent(),/2\.50 km/);
 await p.locator('#reset').click();await p.locator('#profileMode').click();
 let box=await p.locator('#map').boundingBox();
 await p.touchscreen.tap(box.x+box.width*.3,box.y+box.height*.4);
 await p.touchscreen.tap(box.x+box.width*.6,box.y+box.height*.5);
 if(fs.existsSync('site/region/manifest.json')){
   await p.waitForFunction(()=>document.getElementById('demState').textContent==='5 m bereit',{},{timeout:20000});
   assert.equal(await p.locator('#csv').isEnabled(),true);
   await p.locator('#base').selectOption('elevation');
   await p.waitForFunction(()=>document.getElementById('status').textContent.includes('elevation bereit'),{},{timeout:20000});
 }
 assert.deepEqual(errors,[]);
 fs.mkdirSync('browser-results',{recursive:true});await p.screenshot({path:'browser-results/mobile-region.png',fullPage:true});
 console.log('Regional UI smoke passed; DGM tested if generated.');
}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
