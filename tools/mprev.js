// node mprev.js <outprefix> <spIdx,...> : renders species close-ups at several angles/stages using the game's own buildMantis
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:900,height:600}});
const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.route('https://cdn.jsdelivr.net/npm/three@0.147.0/**',r=>{const u=r.request().url().split('three@0.147.0/')[1];r.fulfill({path:path.join(__dirname,'node_modules/three',u),contentType:'application/javascript'})});
await p.goto('http://localhost:8766/index.html');await p.waitForFunction(()=>window.__dbg&&Object.keys(__dbg.GL).length>40&&__dbg.GL.m_spiny,null,{timeout:90000});await p.waitForTimeout(1500);
const sps=(process.argv[3]||'0,1,2,3,4,5,6,7').split(',').map(Number);
const shots=await p.evaluate((sps)=>{const {buildMantis,tr,tc,ts,trO}=__dbg;const out=[];tr.setSize(420,360);tc.aspect=420/360;tc.updateProjectionMatrix();
 const views=[[2,-.5,.3,1.3,4.6,-.1,.6],[2,-1.57,0,1.2,4.4,-.1,.6],[2,2.4,.4,1.9,4.4,-.15,.55],[2,-.4,-.6,3.6,2.6,-.2,.45],[2,-.5,1.3,1.15,2.3,.3,1.0]];
 for(const sp of sps){for(const [st,ry,cx,cy,cz,lx,ly] of views){const m=buildMantis(sp,st,null);m.root.rotation.y=ry;ts.add(m.root);tc.position.set(cx,cy,cz);tc.lookAt(lx,ly,0);trO.render(ts,tc);out.push(tr.domElement.toDataURL('image/png'));ts.remove(m.root)}}return out},sps);
shots.forEach((d,i)=>fs.writeFileSync(path.join(__dirname,'mp',`${process.argv[2]}_${i}.png`),Buffer.from(d.split(',')[1],'base64')));
console.log(JSON.stringify(errs.slice(0,5)));await b.close()})();
