const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
   const page=await browser.newPage({viewport:{width:393,height:873},deviceScaleFactor:1,isMobile:true,hasTouch:true});
   const errors=[];page.on('pageerror',e=>errors.push(String(e)));
   await page.goto('http://127.0.0.1:8765/3d.html',{waitUntil:'domcontentloaded'});
   await page.waitForFunction(()=>document.getElementById('status').textContent.includes('3D-Gelände bereit'),{},{timeout:60000});
   assert.ok((await page.locator('#min').textContent()).includes('m'));
   assert.ok((await page.locator('#triangles').textContent()).replace(/\D/g,'')>1000);
   await page.locator('#size').selectOption('500');
   await page.waitForFunction(()=>document.getElementById('status').textContent.includes('3D-Gelände bereit')&&document.getElementById('textureInfo').textContent.includes('0,2-m-WMS-Kacheln'),{},{timeout:60000});
   await page.locator('#quality').selectOption('193');
   await page.locator('#mix').fill('65');
   await page.locator('#ex').fill('2');
   await page.locator('#top').click();
   await page.locator('#reset').click();
   await page.locator('#texture').selectOption('relief5');
   await page.waitForFunction(()=>document.getElementById('status').textContent.includes('3D-Gelände bereit')&&document.getElementById('textureInfo').textContent.includes('DGM1-Analysekarte'),{},{timeout:60000});
   await page.waitForTimeout(300);
   fs.mkdirSync('browser-results',{recursive:true});
   await page.screenshot({path:'browser-results/mobile-3d.png',fullPage:true});
   assert.deepEqual(errors,[]);
   console.log('Mobile WebGL smoke: verified terrain, detail textures, relief switch, overlay and camera controls');
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
