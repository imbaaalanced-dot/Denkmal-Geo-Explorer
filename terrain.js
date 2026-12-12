(function(root){
'use strict';
function sample(grid,m,x,y){
  let c=Math.floor((x-m.bbox[0])/m.pixel_m),r=Math.floor((m.bbox[3]-y)/m.pixel_m);
  // Treat the closed outer boundary as belonging to its nearest pixel.
  if(x===m.bbox[2])c=m.width-1;if(y===m.bbox[1])r=m.height-1;
  if(c<0||r<0||c>=m.width||r>=m.height)return null;
  let v=grid[r*m.width+c];return v===m.nodata?null:m.offset_m+v*m.scale_m;
}
function slope(grid,m,x,y){
  let s=m.pixel_m,a=sample(grid,m,x-s,y),b=sample(grid,m,x+s,y),c=sample(grid,m,x,y-s),d=sample(grid,m,x,y+s);
  if([a,b,c,d].some(v=>v===null))return null;
  return Math.atan(Math.hypot((b-a)/(2*s),(d-c)/(2*s)))*180/Math.PI;
}
function profile(points,getZ,step=5){
  if(points.length<2)return [];
  const lengths=points.slice(1).map((p,i)=>Math.hypot(p[0]-points[i][0],p[1]-points[i][1]));
  const total=lengths.reduce((a,b)=>a+b,0);if(!total)return [];
  const spacing=Math.max(step,total/2000),out=[];
  let cumulative=0;
  for(let i=0;i<lengths.length;i++){
    let len=lengths[i];if(!len)continue;
    let n=Math.max(1,Math.ceil(len/spacing));
    for(let j=i===0||out.length===0?0:1;j<=n;j++){
      let t=j/n,x=points[i][0]+(points[i+1][0]-points[i][0])*t,y=points[i][1]+(points[i+1][1]-points[i][1])*t;
      out.push({d:cumulative+len*t,x,y,z:getZ(x,y)});
    }
    cumulative+=len;
  }
  return out;
}
function metrics(p){
  let valid=p.filter(v=>v.z!==null);if(!valid.length)return null;
  let up=0,down=0,maxGrade=0;
  for(let i=1;i<p.length;i++){
    let a=p[i-1],b=p[i];if(a.z===null||b.z===null||b.d<=a.d)continue;
    let dz=b.z-a.z;up+=Math.max(0,dz);down+=Math.max(0,-dz);maxGrade=Math.max(maxGrade,Math.abs(dz/(b.d-a.d)*100));
  }
  return {min:Math.min(...valid.map(v=>v.z)),max:Math.max(...valid.map(v=>v.z)),up,down,maxGrade,missing:p.length-valid.length};
}
const api={sample,slope,profile,metrics};if(typeof module!=='undefined')module.exports=api;else root.Terrain=api;
})(typeof globalThis!=='undefined'?globalThis:this);
