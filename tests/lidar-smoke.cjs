const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{let b=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});try{
let m=JSON.parse(fs.readFileSync('site/lidar/manifest.json'));if(!m.samples.length)throw Error('No point samples');
let p=await b.newPage({viewport:{width:393,height:873},deviceScaleFactor:1,isMobile:true,hasTouch:true}),errors=[];p.on('pageerror',e=>errors.push(String(e)));
await p.goto('http://127.0.0.1:8765/lidar.html',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>document.getElementById('status').textContent.includes('Punktwolke bereit'),{},{timeout:60000});
assert.equal(Number((await p.locator('#visible').textContent()).replace(/\D/g,'')),m.samples[0].sample_count);
await p.locator('#ground').click();assert.equal(Number((await p.locator('#visible').textContent()).replace(/\D/g,'')),m.samples[0].sample_classes['2']||0);
await p.locator('#all').click();await p.locator('#color').selectOption('height');await p.locator('#top').click();
if(m.samples.length>1){await p.locator('#tile').selectOption(m.samples[1].id);await p.waitForFunction(()=>document.getElementById('status').textContent.includes('Punktwolke bereit'),{},{timeout:60000});assert.equal(Number((await p.locator('#visible').textContent()).replace(/\D/g,'')),m.samples[1].sample_count);}
await p.screenshot({path:'browser-results/mobile-lidar.png',fullPage:true});assert.deepEqual(errors,[]);console.log('LiDAR WebGL test: real sample counts, class filter and switching verified');
}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
