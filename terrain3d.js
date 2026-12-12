(function(root){
'use strict';
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function focus(bbox,x,y,size){
  size=clamp(Number(size)||2000,125,Math.min(bbox[2]-bbox[0],bbox[3]-bbox[1]));
  x=clamp(Number.isFinite(x)?x:(bbox[0]+bbox[2])/2,bbox[0]+size/2,bbox[2]-size/2);
  y=clamp(Number.isFinite(y)?y:(bbox[1]+bbox[3])/2,bbox[1]+size/2,bbox[3]-size/2);
  return {x,y,size,bbox:[x-size/2,y-size/2,x+size/2,y+size/2]};
}
function mesh(view,getZ,n=129){
  if(!Number.isInteger(n)||n<2||n>255)throw Error('Invalid mesh resolution');
  const height=view.height||view.size;
  const z=new Float32Array(n*n),good=new Uint8Array(n*n);
  let min=Infinity,max=-Infinity,sum=0,count=0;
  for(let r=0;r<n;r++)for(let c=0;c<n;c++){
    const i=r*n+c,h=getZ(view.bbox[0]+c/(n-1)*view.size,view.bbox[3]-r/(n-1)*height);
    if(Number.isFinite(h)){z[i]=h;good[i]=1;min=Math.min(min,h);max=Math.max(max,h);sum+=h;count++;}
  }
  if(!count)throw Error('Keine gültigen Höhenwerte im Ausschnitt');
  const base=sum/count,vertices=new Float32Array(n*n*8),indices=[];
  function derivative(a,b,i,d){return good[a]&&good[b]?(z[b]-z[a])/d:good[b]?(z[b]-z[i])/d*2:good[a]?(z[i]-z[a])/d*2:0;}
  for(let r=0;r<n;r++)for(let c=0;c<n;c++){
    const i=r*n+c,k=i*8,l=r*n+Math.max(0,c-1),rt=r*n+Math.min(n-1,c+1),up=Math.max(0,r-1)*n+c,dn=Math.min(n-1,r+1)*n+c;
    const dx=derivative(l,rt,i,(Math.min(n-1,c+1)-Math.max(0,c-1))*view.size/(n-1));
    const dz=derivative(up,dn,i,(Math.min(n-1,r+1)-Math.max(0,r-1))*height/(n-1));
    vertices.set([c/(n-1)-.5,good[i]?(z[i]-base)/view.size:0,(r/(n-1)-.5)*height/view.size,-dx,1,-dz,c/(n-1),r/(n-1)],k);
    if(r<n-1&&c<n-1){
      let a=i,b=i+1,c0=i+n,d=i+n+1;
      if(good[a]&&good[c0]&&good[b])indices.push(a,c0,b);
      if(good[b]&&good[c0]&&good[d])indices.push(b,c0,d);
    }
  }
  return {vertices,indices:new Uint16Array(indices),min,max,base,count,n,step:view.size/(n-1),stepY:height/(n-1)};
}
function multiply(a,b){let o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o;}
function perspective(fov,aspect,near,far){let f=1/Math.tan(fov/2),d=near-far;return new Float32Array([f/aspect,0,0,0,0,f,0,0,0,0,(far+near)/d,-1,0,0,2*far*near/d,0]);}
function norm(a){let l=Math.hypot(...a);return a.map(v=>v/l);}
function cross(a,b){return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];}
function dot(a,b){return a.reduce((s,v,i)=>s+v*b[i],0);}
function lookAt(eye,target){let z=norm(eye.map((v,i)=>v-target[i])),x=norm(cross([0,1,0],z)),y=cross(z,x);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1]);}
function camera(az,pitch,distance,aspect){let eye=[Math.sin(az)*Math.cos(pitch)*distance,Math.sin(pitch)*distance,Math.cos(az)*Math.cos(pitch)*distance];return multiply(perspective(Math.PI/4,aspect,.015,25),lookAt(eye,[0,0,0]));}
function project(m,p){let v=[...p,1],q=[0,0,0,0];for(let r=0;r<4;r++)for(let c=0;c<4;c++)q[r]+=m[c*4+r]*v[c];return q[3]>0?[q[0]/q[3],q[1]/q[3],q[2]/q[3]]:null;}
function overlap(a,b){let r=[Math.max(a[0],b[0]),Math.max(a[1],b[1]),Math.min(a[2],b[2]),Math.min(a[3],b[3])];return r[2]>r[0]&&r[3]>r[1]?r:null;}
function regionalFocus(b,x,y,size){size=clamp(Number(size)||10000,125,b[2]-b[0]);let height=size*.6;x=clamp(Number.isFinite(x)?x:(b[0]+b[2])/2,b[0]+size/2,b[2]-size/2);y=clamp(Number.isFinite(y)?y:(b[1]+b[3])/2,b[1]+height/2,b[3]-height/2);return {x,y,size,height,bbox:[x-size/2,y-height/2,x+size/2,y+height/2]};}
const api={focus,regionalFocus,mesh,camera,project,overlap};if(typeof module!=='undefined')module.exports=api;else root.Terrain3D=api;
})(typeof globalThis!=='undefined'?globalThis:this);
