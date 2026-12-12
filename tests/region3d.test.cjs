const test=require('node:test');
const assert=require('node:assert/strict');
const T=require('../terrain3d.js');
test('regional rectangle preserves full 10 by 6 km extent',()=>{let v=T.regionalFocus([384000,5694000,394000,5700000],NaN,NaN,10000);assert.deepEqual(v.bbox,[384000,5694000,394000,5700000]);assert.equal(v.height,6000);let m=T.mesh(v,()=>100,3);assert.ok(Math.abs(m.vertices[2]+.3)<1e-6);assert.ok(Math.abs(m.vertices.at(-6)-.3)<1e-6);assert.equal(m.step,5000);assert.equal(m.stepY,3000);});
test('rectangular mesh samples north and south accurately',()=>{let v=T.regionalFocus([0,0,10000,6000],5000,3000,10000);let m=T.mesh(v,(x,y)=>y/100,3);assert.equal(m.min,0);assert.equal(m.max,60);assert.ok(Math.abs(m.vertices[5]-.01)<1e-6);});
test('regional focus clamps detail window',()=>{let v=T.regionalFocus([0,0,10000,6000],-100,99999,1000);assert.deepEqual(v.bbox,[0,5400,1000,6000]);});
