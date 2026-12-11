// node fac_preview.js <model> <cx,cz> <out.png> [frontYawDeg]
// extra page params via env PQ, e.g. PQ='&gy=-4.6&cy=0&hide=glass_front&ck=.3&gc=8fe0e8&gr=12'
// Needs: playwright (NODE_PATH=<dir with node_modules>), three@0.147.0 in THREE_DIR (default <NODE_PATH>/three),
// the repo served at http://localhost:8766/ (python3 -m http.server 8766 from repo root).
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
const [model,pos,out,fy]=process.argv.slice(2);const [cx,cz]=(pos||'0,1').split(',');
const THREE_DIR=process.env.THREE_DIR||path.join((process.env.NODE_PATH||'').split(':')[0],'three');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:2100,height:480}});const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.147.0/**',r=>{const u=r.request().url().split('three@0.147.0/')[1];r.fulfill({path:path.join(THREE_DIR,u),contentType:'application/javascript'})});
 await p.goto(`http://localhost:8766/assets-src/fac_preview.html?m=${model}&cx=${cx}&cz=${cz}&fy=${fy||0}&t=${Date.now()}${process.env.PQ||''}`);
 await p.waitForFunction(()=>window.RESULT,null,{timeout:120000});const res=await p.evaluate(()=>window.RESULT);
 const el=await p.$('#out');await el.screenshot({path:out});console.log(JSON.stringify(res),errs.length?JSON.stringify(errs.slice(0,5)):'');await b.close()})();
