'use strict';
(async function(){
const $=id=>document.getElementById(id),canvas=$('gl'),status=$('status');
const fail=e=>{status.textContent=String(e.message||e);status.classList.add('error');};
try{
 const gl=canvas.getContext('webgl',{alpha:false,antialias:true,preserveDrawingBuffer:false,powerPreference:'low-power'});
 if(!gl)throw Error('WebGL nicht verfügbar. Bitte den 2D-Atlas verwenden.');
 function shader(type,source){let s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;}
 const vs=shader(gl.VERTEX_SHADER,'attribute vec3 p;attribute vec3 n;attribute vec2 uv;uniform mat4 mvp;uniform float ex;varying vec3 normal;varying vec2 tex;void main(){gl_Position=mvp*vec4(p.x,p.y*ex,p.z,1.);normal=normalize(vec3(n.x*ex,n.y,n.z*ex));tex=uv;}');
 const fs=shader(gl.FRAGMENT_SHADER,'precision mediump float;varying vec3 normal;varying vec2 tex;uniform sampler2D base;uniform sampler2D hist;uniform float mixval;uniform vec3 sun;uniform float lit;void main(){vec4 a=texture2D(base,tex),b=texture2D(hist,tex);vec3 c=mix(vec3(.32,.39,.33),a.rgb,a.a);c=mix(c,b.rgb,mixval*b.a);float f=mix(1.,.52+.48*max(0.,dot(normalize(normal),sun)),lit);gl_FragColor=vec4(c*f,1.);}');
 const program=gl.createProgram();gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
 gl.useProgram(program);gl.deleteShader(vs);gl.deleteShader(fs);
 const uniforms=Object.fromEntries(['mvp','ex','base','hist','mixval','sun','lit'].map(k=>[k,gl.getUniformLocation(program,k)]));
 const vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);
 for(const [key,n,off] of [['p',3,0],['n',3,12],['uv',2,24]]){let a=gl.getAttribLocation(program,key);gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,n,gl.FLOAT,false,32,off);}
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.enable(gl.DEPTH_TEST);gl.clearColor(.67,.72,.75,1);
 function newTexture(unit){gl.activeTexture(gl.TEXTURE0+unit);let t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([95,116,91,255]));return t;}
 const textures=[newTexture(0),newTexture(1)];gl.uniform1i(uniforms.base,0);gl.uniform1i(uniforms.hist,1);
 const [mr,br,tr]=await Promise.all([fetch('terrain/manifest.json'),fetch('terrain/height.bin'),fetch('textures/manifest.json')]);if(!mr.ok||!br.ok||!tr.ok)throw Error('Gelände- oder Texturdaten fehlen.');
 const [meta,buf,tm]=await Promise.all([mr.json(),br.arrayBuffer(),tr.json()]);
 if(meta.crs!=='EPSG:25832'||meta.encoding!=='uint16-le'||meta.width!==2000||meta.height!==2000||meta.pixel_m!==1||buf.byteLength!==8000000||JSON.stringify(meta.bbox)!==JSON.stringify(tm.bbox))throw Error('Nicht übereinstimmende Geodaten');
 const hash=await crypto.subtle.digest('SHA-256',buf);if(Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('')!==meta.sha256)throw Error('DGM1-Prüfsumme falsch');
 const dem=new Uint16Array(buf),zAt=(x,y)=>Terrain.sample(dem,meta,x,y),params=new URLSearchParams(location.search);
 const pnum=k=>params.has(k)?Number(params.get(k)):NaN;
 const sizes=[125,250,500,1000,2000],requested=pnum('size'),size=sizes.find(v=>v>=requested)||2000;
 let view=Terrain3D.focus(meta.bbox,pnum('e'),pnum('n'),size),model=null,az=.55,pitch=.65,distance=canvas.clientWidth<canvas.clientHeight?2.5:1.8,frame=0,generation=0,histReady=false,lost=false;
 $('size').value=view.size;
 function requestDraw(){if(!frame&&!lost)frame=requestAnimationFrame(draw);}
 function draw(){frame=0;if(!model||lost)return;let r=canvas.getBoundingClientRect(),dpr=Math.min(devicePixelRatio||1,1.5),scale=Math.min(dpr,1600/Math.max(r.width,r.height));let w=Math.max(1,Math.round(r.width*scale)),h=Math.max(1,Math.round(r.height*scale));if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniformMatrix4fv(uniforms.mvp,false,Terrain3D.camera(az,pitch,distance,w/h));gl.uniform1f(uniforms.ex,Number($('ex').value));gl.uniform1f(uniforms.mixval,histReady?Number($('mix').value)/100:0);let a=Number($('az').value)*Math.PI/180,b=Number($('alt').value)*Math.PI/180;gl.uniform3f(uniforms.sun,Math.sin(a)*Math.cos(b),Math.sin(b),-Math.cos(a)*Math.cos(b));gl.uniform1f(uniforms.lit,$('light').checked?1:0);gl.drawElements(gl.TRIANGLES,model.indices.length,gl.UNSIGNED_SHORT,0);$('north').textContent='Blickrichtung '+((Math.round(-az*180/Math.PI)%360+360)%360)+'°';}
 function build(){model=Terrain3D.mesh(view,zAt,Number($('quality').value));gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,model.vertices,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,model.indices,gl.STATIC_DRAW);$('min').textContent=model.min.toFixed(1)+' m';$('max').textContent=model.max.toFixed(1)+' m';$('step').textContent=model.step.toFixed(2)+' m';$('triangles').textContent=(model.indices.length/3).toLocaleString('de-DE');$('meshInfo').textContent=view.size+' m · '+model.n+'² Stützpunkte';$('location').textContent='Mitte E '+Math.round(view.x)+' / N '+Math.round(view.y);$('back').href='index.html?e='+view.x+'&n='+view.y+'&size='+view.size;requestDraw();}
 function image(url){return new Promise((resolve,reject)=>{let im=new Image();im.onload=()=>resolve(im);im.onerror=()=>reject(Error('Textur fehlt: '+url));im.src=url;});}
 function makeCanvas(n){let c=document.createElement('canvas');c.width=c.height=n;return c;}
 function crop(im,b,region,n){let c=makeCanvas(n),s=region.size,w=b[2]-b[0],h=b[3]-b[1];c.getContext('2d').drawImage(im,(region.bbox[0]-b[0])/w*im.width,(b[3]-region.bbox[3])/h*im.height,s/w*im.width,s/h*im.height,0,0,n,n);return c;}
 async function baseImage(key,region){if(key==='dop'&&region.size<=500){let n=1024,c=makeCanvas(n),ctx=c.getContext('2d'),tiles=tm.tiles.filter(t=>Terrain3D.overlap(t.bbox,region.bbox));if(!tiles.length||tiles.length>4)throw Error('Ungültiger Texturausschnitt');for(let t of tiles){let im=await image('textures/'+t.file),a=Terrain3D.overlap(t.bbox,region.bbox),b=t.bbox,s=region.size;ctx.drawImage(im,(a[0]-b[0])/500*im.width,(b[3]-a[3])/500*im.height,(a[2]-a[0])/500*im.width,(a[3]-a[1])/500*im.height,(a[0]-region.bbox[0])/s*n,(region.bbox[3]-a[3])/s*n,(a[2]-a[0])/s*n,(a[3]-a[1])/s*n);}return {canvas:c,info:'Luftbild aus 0,2-m-WMS-Kacheln · Textur '+n+'²'};}let url=key==='dop'?'textures/dop-overview.jpg':key==='historic'?'textures/historic.png':'terrain/'+key+'.png';return {canvas:crop(await image(url),meta.bbox,region,1024),info:key==='dop'?'Luftbildübersicht · 2048² Gesamtmosaik':key==='historic'?'Historische Uraufnahme · '+tm.historic_pixels+'² Gesamtbild':'DGM1-Analysekarte · 1 m Ausgangsraster'};}
 function upload(unit,c){gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,textures[unit]);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,c);}
 async function loadTextures(){let g=++generation,region=view,key=$('texture').value;histReady=false;let blank=makeCanvas(1),ctx=blank.getContext('2d');ctx.fillStyle='#75866c';ctx.fillRect(0,0,1,1);upload(0,blank);requestDraw();status.classList.remove('error');status.textContent='Texturen werden geladen …';try{let [base,old]=await Promise.all([baseImage(key,region),image('textures/historic.png').then(im=>crop(im,meta.bbox,region,1024))]);if(g!==generation||lost)return;upload(0,base.canvas);upload(1,old);histReady=true;$('textureInfo').textContent=base.info;status.textContent='3D-Gelände bereit · Geobasis NRW';requestDraw();}catch(e){if(g===generation)fail(e);}}
 function setView(x,y,s){view=Terrain3D.focus(meta.bbox,x,y,s);$('size').value=view.size;build();loadTextures();}
 $('size').onchange=()=>setView(view.x,view.y,Number($('size').value));$('quality').onchange=build;$('texture').onchange=loadTextures;
 document.querySelectorAll('[data-pan]').forEach(b=>b.onclick=()=>{let [dx,dy]=b.dataset.pan.split(',').map(Number);setView(view.x+dx*view.size/3,view.y+dy*view.size/3,view.size);});
 $('church').onclick=()=>setView(390349,5697604,view.size);$('reset').onclick=()=>{az=.55;pitch=.65;distance=canvas.clientWidth<canvas.clientHeight?2.5:1.8;requestDraw();};$('top').onclick=()=>{az=0;pitch=1.53;distance=1.8;requestDraw();};
 const zoom=f=>{distance=Math.max(.35,Math.min(5,distance*f));requestDraw();};
 $('plus').onclick=()=>zoom(.8);$('minus').onclick=()=>zoom(1.25);
 for(let [key,out,suffix] of [['mix','mixOut',' %'],['ex','exOut','×'],['az','azOut','°'],['alt','altOut','°']])$(key).oninput=()=>{$(out).textContent=$(key).value+suffix;requestDraw();};$('light').onchange=requestDraw;
 let fingers=new Map(),pinch=0;
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);fingers.set(e.pointerId,[e.clientX,e.clientY]);if(fingers.size===2){let [a,b]=[...fingers.values()];pinch=Math.hypot(a[0]-b[0],a[1]-b[1]);}};
 canvas.onpointermove=e=>{if(!fingers.has(e.pointerId))return;let [px,py]=fingers.get(e.pointerId);fingers.set(e.pointerId,[e.clientX,e.clientY]);if(fingers.size===1){az-=(e.clientX-px)*.007;pitch=Math.max(.08,Math.min(1.54,pitch+(e.clientY-py)*.007));requestDraw();}else if(fingers.size===2){let [a,b]=[...fingers.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(d>4&&pinch>4)zoom(pinch/d);pinch=d;}};
 canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{fingers.delete(e.pointerId);pinch=0;};canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(Math.max(-2,Math.min(2,e.deltaY*.001))));},{passive:false});
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;fail(Error('Grafikspeicher verloren. Bitte Seite neu laden oder Sparmodus verwenden.'));});window.addEventListener('resize',requestDraw);
 build();await loadTextures();
}catch(e){fail(e);}
})();
