import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as THREE from '../vendor/three.module.js';
const svg=readFileSync(new URL('../assets/animos-mark.svg',import.meta.url),'utf8');
const pathTag=svg.match(/<path\s+([^>]+)>/s)?.[1] ?? svg.match(/<path\s+([^>]+)\/>/s)?.[1];
assert.ok(pathTag,'SVG must include path');
const allPaths=(svg.match(/<path\s/g)||[]).length;
assert.equal(allPaths,1,'One path only');
const d=pathTag.match(/\bd="([^"]+)"/)?.[1];
assert.ok(d);
assert.equal((d.match(/M\s/g)||[]).length,1,'One move only');
assert.equal((d.match(/C\s/g)||[]).length>0,true,'Curve commands required');
const toks=d.match(/[MC]|-?\d+(?:\.\d+)?/g);
let idx=0,at=null;const curve=new THREE.CurvePath();
const to3=(x,y)=>new THREE.Vector3((x-256)*.017,(256-y)*.017,0.35*Math.sin((x-62)*.014));
while(idx<toks.length){const t=toks[idx++];if(t==='M')at=[Number(toks[idx++]),Number(toks[idx++])];else if(t==='C'){
 const a=[+toks[idx++],+toks[idx++]], b=[+toks[idx++],+toks[idx++]], c=[+toks[idx++],+toks[idx++]];
 curve.add(new THREE.CubicBezierCurve3(to3(...at),to3(...a),to3(...b),to3(...c)));at=c;
 }else throw Error('Unsupported path command '+t);
}
const geom=new THREE.TubeGeometry(curve,480,.07,9,false);
assert.ok(geom.getAttribute('position').count>4000);
assert.ok(geom.index.count>20000);
const min=curve.getPointAt(0),max=curve.getPointAt(1);
assert.ok(Number.isFinite(min.x)&&Number.isFinite(max.y));
assert.ok(curve.getLength()>5);
for(let i=0;i<101;i++){const point=curve.getPointAt(i/100);assert.ok(Number.isFinite(point.x+point.y+point.z));}
console.log(JSON.stringify({result:'PASS',revision:THREE.REVISION,pathCount:1,moveCount:1,segments:curve.curves.length,vertices:geom.getAttribute('position').count,triangles:geom.index.count/3,pathLength:curve.getLength().toFixed(3)},null,2));
geom.dispose();
