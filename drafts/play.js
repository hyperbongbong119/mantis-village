// ================= play: camouflage hide-and-seek =================
const CAMO={
 6:{p:'flower',n:'꽃 속',t:'난초사마귀는 꽃잎처럼 생긴 다리와 분홍빛 몸으로 꽃인 척해요. 꽃인 줄 알고 날아온 벌이나 나비를 잡아먹어요.'},
 13:{p:'leaves',n:'낙엽 더미',t:'죽은잎사마귀는 마른 잎처럼 갈색이고 잎맥 같은 무늬까지 있어요. 낙엽 사이에 가만히 있으면 정말 찾기 어려워요.'},
 5:{p:'leaves',n:'낙엽 더미',t:'유령사마귀는 쭈글쭈글한 마른 잎 모양이에요. 낙엽 더미 속에 숨으면 감쪽같아요.'},
 8:{p:'twigs',n:'마른 가지',t:'나뭇가지사마귀는 가늘고 긴 몸으로 마른 가지 흉내를 내요. 바람이 불면 가지처럼 몸을 살랑살랑 흔들기도 해요.'},
 0:{p:'grass',n:'마른 풀숲',t:'좀사마귀는 갈색 몸 덕분에 마른 풀숲과 땅 위에서 잘 보이지 않아요.'},
 1:{p:'tall',n:'풀숲',t:'왕사마귀는 초록 몸으로 풀숲에 숨어서, 먹이가 가까이 올 때까지 꼼짝 않고 기다려요.'},
 12:{p:'grass',n:'마른 풀숲',t:'엉겅퀴사마귀는 잿빛 초록 몸과 얼룩무늬 덕분에 메마른 덤불에서 잘 보이지 않아요.'}};
const camo={objs:[],
 roll(){const day=TODAY();if(S.camo&&S.camo.day==day)return;const rn=srand(day+'camo'),pool=Object.keys(CAMO).map(Number).filter(sp=>sp<=1||S.seen[sp]);
  const spots=HIDE.filter(h=>landOpen(h.l));const list=[];for(let i=0;i<3&&spots.length;i++){const sp=pool[Math.floor(rn()*pool.length)],h=spots[Math.floor(rn()*spots.length)],a=rn()*6.28;
   list.push({sp,l:h.l,x:h.x+Math.cos(a)*1,z:h.z+Math.sin(a)*1,ry:rn()*6.28,ok:0})}S.camo={day,list}},
 build(){this.objs.forEach(o=>scene.remove(o.g));this.objs=[];if(!S.camo)return;S.camo.list.forEach((c,i)=>{if(c.ok)return;if(c.l>0&&!landOpen(c.l))return;
  const x=c.x,z=c.z,y=c.l==0?groundY(x,z):0,g=new THREE.Group();g.position.set(x,y,z);g.rotation.y=c.ry;scene.add(g);
  const M=buildMantis(c.sp,2,null);M.root.scale.setScalar(.82);g.add(M.root);M.root.traverse(o=>o.userData={obj:'camo:'+i});
  const pr=new THREE.Group();g.add(pr);camoProp(CAMO[c.sp].p,pr,M);pr.traverse(o=>o.userData={obj:'camoP:'+i});
  this.objs.push({g,M,pr,i,t:R(0,9),tw:0})})},
 tick(now,dt){const T=controls.target;this.objs.forEach(o=>{if(o.g.position.distanceTo(T)>40)return;o.t+=dt;const M=o.M;
  M.root.rotation.z=Math.sin(o.t*.9)*.03;if(o.tw>0){o.tw-=dt;M.root.rotation.x=Math.sin(o.t*30)*.06*o.tw}else M.root.rotation.x=0;
  if(o.found){o.ft+=dt;M.root.position.y=Math.max(0,Math.sin(Math.min(1,o.ft*2)*Math.PI)*.6);M.root.position.x+=dt*.8;const k=Math.max(0,1-(o.ft-1.6)/1.2);o.g.scale.setScalar(k);if(k<=0){scene.remove(o.g);o.dead=1}}});
  this.objs=this.objs.filter(o=>!o.dead)},
 hit(i,prop){const o=this.objs.find(q=>q.i==i);if(!o||o.found)return;const c=S.camo.list[i];
  if(prop){o.tw=1.2;play('pick',.35,{x:o.g.position.x,z:o.g.position.z});toast(pick(['어? 방금 뭔가 살짝 움직였어요… 더 자세히 봐요!','바스락… 여기 누가 숨어 있는 것 같아요!','가만히 보면 보일지도 몰라요.']));return}
  o.found=1;o.ft=0;c.ok=1;S.st.camo=(S.st.camo||0)+1;S.camoF=S.camoF||{};const first=!S.camoF[c.sp];S.camoF[c.sp]=(S.camoF[c.sp]||0)+1;
  const P=o.g.position;dustAt(P.x,P.y+.3,P.z,6,0xfff3b0);play('camo_found',.6,{x:P.x,z:P.z});const gift=Math.max(50,Math.round(income()*60));S.dew+=gift;
  queueCard('x','camo:'+i);toast(`찾았다! 숨어 있던 <b>${SP[c.sp].n}</b>에게 이슬 ${fmt(gift)}을 받았어요.`);save();render()},
 left(){return S.camo?S.camo.list.filter(c=>!c.ok&&(c.l==0||landOpen(c.l))).length:0}};
function camoProp(k,g,M){const rn=Math.random;
 if(k=='flower'){for(let i=0;i<7;i++){const a=i/7*6.28,r=.35+rn()*.25,f=new THREE.Group();f.position.set(Math.cos(a)*r,.18+rn()*.25,Math.sin(a)*r);
   for(let j=0;j<5;j++){const q=j/5*6.28;f.add(ball(.09,toon(0xffc4dc),Math.cos(q)*.09,0,Math.sin(q)*.09,1,.35,.7,8))}f.add(ball(.05,toon(0xffe27a),0,.02,0,1,.6,1,8));
   f.add(seg(V(0,-.3,0),V(0,0,0),.012,toon(0x5aa046)));g.add(f)}for(let i=0;i<5;i++){const a=rn()*6.28;g.add(ball(.16,toon(0x6fbf4a),Math.cos(a)*.5,.04,Math.sin(a)*.5,1.6,.15,.7,8))}}
 if(k=='leaves'){const C=[0xb07a3e,0xc8924a,0x9a6432,0xd9a65a,0x8a5a2e];for(let i=0;i<24;i++){const a=rn()*6.28,r=Math.sqrt(rn())*.75;const l=ball(.16,toon(C[i%5]),Math.cos(a)*r,.03+rn()*.14,Math.sin(a)*r,1.5,.12,.8,8);l.rotation.set(rn()*.6,rn()*6,rn()*.6);g.add(l)}
  M.root.position.y=-.05}
 if(k=='twigs'){for(let i=0;i<10;i++){const a=rn()*6.28,b=V(Math.cos(a)*.6,.02,Math.sin(a)*.6),t=V(-Math.cos(a)*.3,.3+rn()*.5,-Math.sin(a)*.3);g.add(seg(b,t,.025,toon(i%2?0x8a6a4a:0x9c7d5a)))}
  M.root.rotation.z=.15}
 if(k=='grass'||k=='tall'){const C=k=='tall'?[0x5aa046,0x6cbf52,0x4f8f3e]:[0xc9a96a,0xb89458,0xd8bf84],h=k=='tall'?1.3:.9;
  for(let i=0;i<30;i++){const a=rn()*6.28,r=.15+Math.sqrt(rn())*.6,c=new THREE.Mesh(new THREE.ConeGeometry(.045,h*(.6+rn()*.5),4),toon(C[i%3]));c.position.set(Math.cos(a)*r,h*.3,Math.sin(a)*r);c.rotation.set(rn()*.3-.15,0,rn()*.3-.15);g.add(c)}}}
function camoCard(id){const i=+id.slice(5),c=S.camo&&S.camo.list[i];if(!c)return['',''];const C=CAMO[c.sp],n=S.camoF?.[c.sp]||1;
 return['숨바꼭질',`<div class="big">${img(c.sp,2)}</div><h4>${SP[c.sp].n}를 찾았어요!</h4><p class="txt">${C.n}에 숨어 있었어요. ${C.t}</p><div class="fun"><strong>이런 걸 '위장'이라고 해요</strong>몸 색과 모양을 주변과 비슷하게 해서 눈에 띄지 않게 숨는 거예요. 적에게 들키지 않고, 먹이에게도 들키지 않아요.</div><p class="mut">${SP[c.sp].n}를 ${n}번 찾았어요. 오늘 남은 숨은 사마귀: ${camo.left()}마리</p>`]}

// ================= play: fishing =================
const FISH=[
 {id:'crucian',n:'붕어',w:'pond',r:1,c:0xb9a25a,s:1,f:'연못과 저수지에 살아요. 아무거나 잘 먹는 튼튼한 물고기예요.'},
 {id:'medaka',n:'송사리',w:'pond',r:1,c:0xd8d0a8,s:.55,f:'몸길이가 3~4cm쯤 되는 작은 물고기예요. 무리 지어 물 위쪽을 헤엄쳐요.'},
 {id:'loach',n:'미꾸라지',w:'pond',r:2,c:0x8a7a52,s:1,long:1,f:'몸이 길고 미끈해요. 물속 산소가 모자라면 물 위로 올라와 공기를 삼켜 숨을 쉬기도 해요.'},
 {id:'chub',n:'피라미',w:'pond',r:2,c:0xc8d4dc,s:.8,stripe:0x6a9adf,f:'맑은 냇물에 살아요. 알 낳을 때가 되면 수컷 몸에 알록달록한 색이 나타나요.'},
 {id:'carp',n:'잉어',w:'lotus',r:2,c:0xd89a3a,s:1.3,f:'입가에 수염이 두 쌍 있어요. 오래 사는 물고기라서 수십 년을 살기도 해요.'},
 {id:'koi',n:'비단잉어',w:'lotus',r:3,c:0xffffff,s:1.3,spot:0xf05a28,f:'잉어를 오랫동안 길러서 빨강, 하양, 검정 무늬를 예쁘게 만든 물고기예요.'},
 {id:'goldfish',n:'금붕어',w:'lotus',r:3,c:0xff7a2a,s:.75,f:'붕어를 오랫동안 길러서 만든 물고기예요. 꼬리가 화려한 종류도 많아요.'},
 {id:'catfish',n:'메기',w:'lotus',r:2,c:0x5a5a4a,s:1.2,whisk:1,f:'긴 수염으로 어두운 물속에서도 먹이를 찾아요. 주로 밤에 움직여요.'},
 {id:'mackerel',n:'고등어',w:'sea',r:1,c:0x4f8fb0,s:1,stripe:0x1f4f6a,f:'등에 푸른 물결무늬가 있어요. 큰 무리를 지어 바다를 빠르게 헤엄쳐요.'},
 {id:'goby',n:'망둥어',w:'sea',r:1,c:0x9a8a6a,s:.8,f:'갯벌과 바닷가에 살아요. 배지느러미가 붙어서 빨판처럼 생겼어요.'},
 {id:'greenling',n:'쥐노래미',w:'sea',r:2,c:0x8a6a3a,s:1,f:'바위 사이에 살아요. 알을 낳으면 아빠 물고기가 알을 지켜요.'},
 {id:'puffer',n:'복어',w:'sea',r:3,c:0xf0d070,s:.9,puff:1,f:'위험하면 물을 들이마셔 몸을 공처럼 부풀려요. 독이 있어서 함부로 먹으면 안 돼요.'}];
function fishSVG(f,size=64,known=true){const c='#'+f.c.toString(16).padStart(6,'0'),L=f.long?1.5:1,h=f.puff?18:f.long?7:11;
 let s=`<svg viewBox="0 0 64 40" width="${size}" height="${size*.625}"><g ${known?'':'opacity=".25" filter="grayscale(1)"'}>`;
 s+=`<path d="M${50} 20 L62 ${f.long?16:11} L62 ${f.long?24:29} Z" fill="${known?c:'#9aa'}" stroke="#244" stroke-width="1.2"/>`;
 s+=`<ellipse cx="${30}" cy="20" rx="${22*L>26?26:22*L}" ry="${h}" fill="${known?c:'#9aa'}" stroke="#244" stroke-width="1.4"/>`;
 if(known&&f.stripe)s+=`<path d="M14 20 Q30 ${20-h*.5} 48 20" stroke="#${f.stripe.toString(16).padStart(6,'0')}" stroke-width="2.5" fill="none"/>`;
 if(known&&f.spot)s+=`<circle cx="26" cy="15" r="5" fill="#${f.spot.toString(16).padStart(6,'0')}"/><circle cx="38" cy="22" r="4" fill="#${f.spot.toString(16).padStart(6,'0')}"/>`;
 if(f.whisk)s+=`<path d="M10 22 Q2 26 0 34 M10 20 Q2 18 0 12" stroke="#244" stroke-width="1.2" fill="none"/>`;
 s+=`<circle cx="15" cy="17" r="3" fill="#fff" stroke="#244"/><circle cx="14.4" cy="17" r="1.5" fill="#123"/></g></svg>`;return s}
const fishG={on:false,st:'idle',W:null,t:0,bite:0,
 water(W){if(!W)return'pond';const k=W.l?LANDS[W.l].key:'';return k=='harbor'?'sea':k=='lotus'?'lotus':'pond'},
 open(W){this.W=W;this.on=true;this.st='idle';let el=$('fishg');if(!el){el=document.createElement('div');el.id='fishg';$('view').appendChild(el);el.addEventListener('click',ev=>{const b=ev.target.closest('[data-f]');if(b)this.act(b.dataset.f)})}
  el.classList.add('on');this.draw();play('tab')},
 close(){this.on=false;const el=$('fishg');if(el)el.classList.remove('on');clearTimeout(this.tm)},
 draw(msg){const el=$('fishg');if(!el)return;const w=this.water(this.W),pool=FISH.filter(f=>f.w==w),got=S.fish||{};
  const where={pond:'마을 연못',lotus:'연꽃 호수',sea:'세계 항구 바다'}[w];
  el.innerHTML=`<div class="fc"><div class="mh"><b>낚시</b><span class="mut">${where}</span><button class="x" data-f="x" aria-label="닫기">×</button></div>
   <div class="pond ${w}"><div class="bob ${this.st}"></div><div class="rip ${this.st}"></div>${this.st=='got'&&this.cf?`<div class="catch">${fishSVG(this.cf,150)}</div>`:''}</div>
   <p class="fmsg">${msg||({idle:'낚싯대를 던져 볼까요? 찌가 쏙 들어가면 바로 당겨요!',wait:'조용히 기다려요… 찌를 잘 보세요.',bite:'지금이에요! 당겨요!',got:'',miss:''})[this.st]}</p>
   <div class="lvrow" style="justify-content:center">${this.st=='wait'||this.st=='bite'?'<button class="btn big" data-f="pull">당기기!</button>':'<button class="btn big" data-f="cast">던지기</button>'}</div>
   <h3>물고기 도감 <span class="mut">${pool.filter(f=>got[f.id]).length}/${pool.length} (전체 ${FISH.filter(f=>got[f.id]).length}/${FISH.length})</span></h3>
   <div class="fbook">${pool.map(f=>`<div class="${got[f.id]?'':'no'}">${fishSVG(f,56,!!got[f.id])}<span>${got[f.id]?f.n+(got[f.id]>1?' ×'+got[f.id]:''):'???'}</span></div>`).join('')}</div></div>`},
 act(a){if(a=='x'){this.close();play('tab');return}
  if(a=='cast'){this.st='wait';this.cf=null;play('fish_cast',.5);this.draw();clearTimeout(this.tm);this.tm=setTimeout(()=>{if(this.st!='wait')return;this.st='bite';this.bt=performance.now();play('fish_bite',.6);this.draw();
    this.tm=setTimeout(()=>{if(this.st=='bite'){this.st='miss';play('fish_miss',.45);this.draw('앗, 물고기가 미끼만 먹고 도망갔어요. 다시 해 볼까요?')}},1600)},R(3000,8000));return}
  if(a=='pull'){if(this.st=='wait'){this.st='idle';clearTimeout(this.tm);this.draw('조금 일렀어요! 찌가 쏙 들어갈 때까지 기다려 봐요.');return}
   if(this.st=='bite'){clearTimeout(this.tm);const w=this.water(this.W),pool=FISH.filter(f=>f.w==w),tot=pool.reduce((a,f)=>a+1/f.r,0);let r=Math.random()*tot,f=pool[0];for(const q of pool){r-=1/q.r;if(r<=0){f=q;break}}
    S.fish=S.fish||{};const first=!S.fish[f.id];S.fish[f.id]=(S.fish[f.id]||0)+1;S.st.fish=(S.st.fish||0)+1;this.cf=f;this.st='got';play('fish_catch',.6);
    const gift=first?Math.max(100,Math.round(income()*120)):0;if(gift)S.dew+=gift;
    this.draw(`<b>${f.n}</b>${first?' (새로 발견!)':''}을(를) 낚았어요! ${f.f}${gift?` <b>이슬 ${fmt(gift)}</b>`:''} 살살 놓아 주었어요.`);
    if(this.W)emote(this.W,pick(['월척이다!','와, 잡았다!','멋져요!']),'h');save()}}}};

// ================= play: helping workers =================
const HELPT={mine:['곡괭이를 같이 들어 줄까요?','반짝이는 돌을 캐냈어요!'],shovel:['삽질을 도와줄까요?','길이 반듯해졌어요!'],hammer:['못을 잡아 줄까요?','새 의자를 만들었어요!'],
 shear:['가지 다듬기를 도와줄까요?','나무가 동글동글 예뻐졌어요!'],water:['물을 같이 줄까요?','꽃이 활짝 피었어요!'],sweep:['같이 쓸어 볼까요?','길이 깨끗해졌어요!'],
 fish:['낚시를 같이 해 볼까요?',''],carry:['상자를 같이 날라 줄까요?','과일 상자를 쌓았어요!'],lamp:['등불을 같이 밝힐까요?','등불이 하나 더 켜졌어요!'],
 look:['같이 구경해 볼까요?','멋진 경치를 함께 봤어요!'],wave:['같이 손 흔들어 볼까요?','친구가 반갑게 인사했어요!']};
function wkKey(W){return W.key}
function helpCard(i){const W=WORKERS[i-1];if(!W)return['',''];S.help=S.help||{};const k=wkKey(W),h=S.help[k]||{n:0,d:''},today=h.d==TODAY();
 return['일하는 사마귀',`<div class="big">${img(W.sp??0,2)}</div><h4>${JOBN[W.job]} 사마귀</h4><p class="txt">${HELPT[W.job][0]} 도와줄 때마다 일하는 곳이 조금씩 예뻐져요.</p>
  <div class="me"><strong>함께 가꾼 횟수</strong> ${h.n}번 ${'🌱'.repeat(Math.min(5,h.n))}<div class="lvrow">${W.job=='fish'?'<button class="btn" data-act="fishgo">낚시하기</button>':today?'<span class="chip ad">오늘은 벌써 도와줬어요. 내일 또 와요!</span>':`<button class="btn" data-act="helpgo" data-i="${i}">도와주기</button>`}</div></div>`]}
function helpGo(i){const W=WORKERS[i-1];if(!W)return;S.help=S.help||{};const k=wkKey(W),h=S.help[k]=S.help[k]||{n:0,d:''};if(h.d==TODAY())return;
 h.d=TODAY();h.n++;S.st.help=(S.st.help||0)+1;W.boost=6;const P=W.root.position;dustAt(P.x,P.y+.3,P.z,6,0xfff3b0);play('help_done',.6,{x:P.x,z:P.z});
 helpDeco(W,h.n-1,true);const gift=Math.max(40,Math.round(income()*45));S.dew+=gift;emote(W,pick(['고마워요!','덕분에 금방 끝났어요!','최고예요!']),'h');
 toast(`${HELPT[W.job][1]} 이슬 ${fmt(gift)}을 받았어요.`);hideCard();save();render()}
const HDECO={water:['flowers'],shear:['topiary'],sweep:['petals'],mine:['gems'],shovel:['snowman'],hammer:['bench'],carry:['fruit'],lamp:['lantern'],look:['flowers'],wave:['flag']};
function helpDeco(W,n,fx){if(n>=5)return;const kind=(HDECO[W.job]||['flowers'])[0],a=W.ry0+1.4+n*1.15,r=1.1+(n%2)*.35,x=W.x0+Math.cos(a)*r,z=W.z0-Math.sin(a)*r,y=W.gy-W.y0+(W.y0||0);
 const g=new THREE.Group();g.position.set(x,W.l==0?groundY(x,z):W.y0||0,z);g.rotation.y=a;scene.add(g);
 if(kind=='flowers'){const C=[0xff7aa8,0xffd23f,0xb78bff,0xff9a5a];for(let i=0;i<5;i++){const q=i/5*6.28;g.add(seg(V(Math.cos(q)*.18,0,Math.sin(q)*.18),V(Math.cos(q)*.18,.28,Math.sin(q)*.18),.012,toon(0x4f9a3a)),ball(.07,toon(C[(i+n)%4]),Math.cos(q)*.18,.3,Math.sin(q)*.18,1,.6,1,8))}}
 if(kind=='topiary')g.add(seg(V(0,0,0),V(0,.3,0),.03,toon(0x7a5a3a)),ball(.28,toon(0x4fae45),0,.5,0,1,1,1,12));
 if(kind=='petals'){for(let i=0;i<7;i++)g.add(ball(.05,toon([0xffc4dc,0xffffff,0xffe27a][i%3]),R(-.4,.4),.02,R(-.4,.4),1,.2,1,6))}
 if(kind=='gems'){for(let i=0;i<4;i++){const c=new THREE.Mesh(new THREE.OctahedronGeometry(.1+i*.02,0),toon([0x9fe8ff,0xd8b8ff,0xffe27a,0xa8ffcf][i],{flatShading:true}));c.position.set(R(-.25,.25),.12,R(-.25,.25));c.rotation.set(R(0,3),R(0,3),0);g.add(c)}glow(g,0,.2,0,.9,0xd8f0ff)}
 if(kind=='snowman')g.add(ball(.22,toon(0xffffff),0,.2,0),ball(.15,toon(0xffffff),0,.5,0),ball(.025,toon(0x222222),.13,.55,.05),ball(.025,toon(0x222222),.13,.55,-.05));
 if(kind=='bench')g.add(box(.7,.06,.24,toon(0xc9955a),0,.3,0),box(.06,.3,.2,toon(0x9a6a3a),-.3,.15,0),box(.06,.3,.2,toon(0x9a6a3a),.3,.15,0));
 if(kind=='fruit')g.add(box(.36,.22,.3,toon(0xc9955a),0,.11,0),ball(.06,toon(0xff5a4a),-.08,.27,0),ball(.06,toon(0xffa83a),.06,.27,.05),ball(.06,toon(0x8ad04a),.04,.27,-.07));
 if(kind=='lantern'){g.add(seg(V(0,0,0),V(0,.7,0),.02,toon(0x5a4a3a)),ball(.1,basic(0xffd27a),0,.78,0,1,1.2,1,10));glow(g,0,.78,0,1.2,0xffd27a)}
 if(kind=='flag')g.add(seg(V(0,0,0),V(0,.8,0),.015,toon(0x8a6a4a)),box(.02,.18,.28,toon([0xff7aa8,0x6fc8ff,0xffd23f][n%3]),0,.7,.14));
 g.traverse(o=>{if(o.isMesh)o.castShadow=true});if(fx){g.scale.setScalar(.01);HDGROW.push({g,t:0})}}
const HDGROW=[];
function helpTick(now,dt){for(let i=HDGROW.length-1;i>=0;i--){const q=HDGROW[i];q.t+=dt;const k=Math.min(1,q.t/.6);q.g.scale.setScalar(k<1?k*(1+.3*Math.sin(k*Math.PI)):1);if(k>=1)HDGROW.splice(i,1)}}

// ================= play: rides (tour boat, hot-air balloon) =================
const ride={on:false,k:'',t:0,dur:60,veh:null,pass:[],last:-1,
 can(k){return k=='boat'?landOpen(3):landOpen(15)},
 start(k){if(this.on||!this.can(k))return;this.k=k;fade(()=>{this.on=true;this.t=0;this.save={t:controls.target.clone(),p:camera.position.clone()};controls.enabled=false;camGoal=null;
   this.veh=k=='boat'?boatMesh():balloonMesh();scene.add(this.veh);
   const ms=S.ms.filter(m=>ent[m.id]);const pick2=[S.ms.find(m=>m.id==sel)||ms[0],ms[Math.floor(Math.random()*ms.length)]].filter(Boolean);
   this.pass=[...new Set(pick2)].slice(0,2).map((m,i)=>{const M=buildMantis(m.sp,m.stage,m.o);M.root.scale.setScalar(.8);const s=this.veh.userData.seats[i];M.root.position.copy(s);M.root.rotation.y=Math.PI/2;this.veh.add(M.root);return M});
   document.body.classList.add('riding');rideChip(k=='boat'?'통통배를 타고 섬들을 한 바퀴 돌아요!':'열기구를 타고 하늘 높이 올라가요!');play(k=='boat'?'ride_start':'balloon_burner',.6);this.place(0)})},
 stop(){if(!this.on)return;fade(()=>{this.on=false;scene.remove(this.veh);this.veh=null;controls.enabled=true;controls.target.copy(this.save.t);camera.position.copy(this.save.p);controls.update();document.body.classList.remove('riding');
   const c=$('rchip');if(c)c.classList.remove('on');play('ride_end',.5);S.st.rides=(S.st.rides||0)+1;save()})},
 place(t){const k=this.k,u=t/this.dur,a=u*6.283+(k=='boat'?Math.atan2(LANDS[3].z,LANDS[3].x):Math.atan2(LANDS[15].z,LANDS[15].x));
  const R0=k=='boat'?64:30,y=k=='boat'?-.7+Math.sin(t*1.7)*.06:Math.min(18,2+t*1.2)-(u>.85?(u-.85)/.15*12:0);
  const x=Math.cos(a)*R0,z=Math.sin(a)*R0,v=this.veh;v.position.set(x,y,z);v.rotation.y=-a-Math.PI/2*(k=='boat'?-1:0)+(k=='boat'?Math.PI:0);if(k=='boat')v.rotation.z=Math.sin(t*1.3)*.03;
  const tx=-Math.sin(a),tz=Math.cos(a);// travel direction
  const cam=k=='boat'?V(x-tx*5.5+Math.cos(a)*2.5,y+3.2,z-tz*5.5+Math.sin(a)*2.5):V(x-tx*6+Math.cos(a)*5,y+5,z-tz*6+Math.sin(a)*5);
  camera.position.copy(cam);controls.target.set(x*(k=='boat'?.55:.2),k=='boat'?.5:0,z*(k=='boat'?.55:.2));
  let best=-1,bd=1e9;LANDS.forEach((L,i)=>{if(!L||!landOpen(i))return;const d=Math.hypot(L.x-x,L.z-z);if(d<bd){bd=d;best=i}});if(Math.hypot(x,z)<bd&&k=='balloon'){best=0}
  if(best!=this.last&&bd<(k=='boat'?24:30)){this.last=best;rideChip(`${best>0?LANDS[best].n:'중앙 섬'}이 보여요! ${best>0?(LANDS[best].what||'').split(/[.,]/)[0]:'우리 마을이에요.'}`)}},
 tick(now,dt){if(!this.on)return;this.t+=dt;if(this.k=='balloon'&&this.veh.userData.fl)this.veh.userData.fl.scale.setScalar(.8+Math.sin(now/90)*.2);
  if(this.veh.userData.flag)this.veh.userData.flag.rotation.y=Math.sin(now/300)*.4;this.pass.forEach((M,i)=>{M.head.rotation.y=Math.sin(now/900+i*2)*.5;M.arms[0].rotation.z=.4+Math.sin(now/400+i)*.3});
  if(this.t>=this.dur){this.stop();return}this.place(this.t)}};
function fade(fn){let f=$('fadev');if(!f){f=document.createElement('div');f.id='fadev';$('view').appendChild(f)}f.classList.add('on');setTimeout(()=>{fn();setTimeout(()=>f.classList.remove('on'),120)},450)}
function rideChip(txt){let c=$('rchip');if(!c){c=document.createElement('div');c.id='rchip';$('view').appendChild(c);c.addEventListener('click',ev=>{if(ev.target.closest('[data-r]'))ride.stop()})}
 c.innerHTML=`<span>${txt}</span><button class="btn sm" data-r="x">내리기</button>`;c.classList.add('on')}
function boatMesh(){const g=new THREE.Group();let seats=[V(-.5,.45,0),V(.5,.45,0)],flag=null;
 if(GL.ride_boat){const m=GL.ride_boat.clone(true);g.add(m);const s0=m.getObjectByName('seat_0'),s1=m.getObjectByName('seat_1');flag=m.getObjectByName('flag');m.updateMatrixWorld(true);
  if(s0&&s1)seats=[s0.getWorldPosition(V(0,0,0)),s1.getWorldPosition(V(0,0,0))];m.traverse(o=>{if(o.isMesh){o.castShadow=true}})}
 else{g.add(ball(1,toon(0x9ad06a),0,.1,0,1.9,.45,.8,16),ball(.95,toon(0xe8f6d8),0,.32,0,1.75,.12,.7,16),box(1,.1,.3,toon(0xc9955a),-.5,.4,0),box(1,.1,.3,toon(0xc9955a),.5,.4,0),seg(V(0,.3,0),V(0,1.8,0),.03,toon(0x8a6a4a)));
  flag=box(.02,.3,.45,toon(0xff7aa8),0,1.6,.22);g.add(flag)}
 g.userData={seats,flag};return g}
function balloonMesh(){const g=new THREE.Group(),C=[0xff7aa8,0xffd23f,0x6fc8ff,0x8be07a];const env=new THREE.Group();env.position.y=3.4;g.add(env);
 for(let i=0;i<8;i++){const p=new THREE.Mesh(new THREE.SphereGeometry(1.8,8,14,i/8*6.283,6.283/8),toon(C[i%4]));p.scale.y=1.15;env.add(p)}
 g.add(box(1.3,.7,1.3,toon(0xb8854a),0,.35,0));for(const[x,z]of[[.6,.6],[-.6,.6],[.6,-.6],[-.6,-.6]])g.add(seg(V(x,.7,z),V(x*1.4,2.2,z*1.4),.015,toon(0x6a5a4a)));
 const fl=ball(.18,basic(0xffb84a),0,1.2,0,1,1.4,1,8);g.add(fl);glow(g,0,1.3,0,1.2,0xffb84a);g.traverse(o=>{if(o.isMesh)o.castShadow=true});
 g.userData={seats:[V(-.3,.55,0),V(.3,.55,0)],fl};return g}
function playInit(){camo.roll();camo.build()}
function playTick(now,dt){camo.tick(now,dt);helpTick(now,dt);ride.tick(now,dt)}
