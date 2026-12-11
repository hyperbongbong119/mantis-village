// ================= raise: my room & terrarium =================
const TERRA_AT=V(0,5,330);
const TITEMS=[
 ['branch','나뭇가지',0,'허물 벗을 때 매달릴 곳이에요. 꼭 넣어 줘요!'],['plant','큰 잎 식물',300,'잎 뒤에 숨기를 좋아해요.'],
 ['moss','이끼 돌',600,'습기를 머금어 촉촉하게 해 줘요.'],['flower','작은 꽃',900,'꽃을 보러 날아오는 곤충을 기다리는 곳이에요.'],
 ['bark','나무껍질 굴',1500,'조용히 쉬고 싶을 때 들어가요.'],['vine','덩굴 사다리',2500,'천장까지 올라갈 수 있어요.']];
const TSUB=[['soil','흙',0,0x8a6240],['moss','이끼',400,0x5f9a46],['sand','모래',400,0xe6cf98],['leaf','낙엽',800,0xb77a3e]];
const terra={on:false,g:null,M:null,mid:0,t:0,st:'idle',flies:[],drops:[],goal:null,
 init(){S.terra=Object.assign({mid:0,sub:'soil',on:{branch:1},own:{branch:1,soil:1}},S.terra||{})},
 build(){if(this.g){scene.remove(this.g)}const g=new THREE.Group();g.position.copy(TERRA_AT);scene.add(g);this.g=g;
  if(GL.room_terrarium){const r=GL.room_terrarium.clone(true);r.traverse(o=>{if(!o.isMesh)return;const n=(o.material&&o.material.name)||'';
    if(/Glass/i.test(n)){o.material=new THREE.MeshBasicMaterial({color:0xdff4ff,transparent:true,opacity:.16,depthWrite:false});o.castShadow=false;o.userData.noOutline=1}
    else if(/Glow/i.test(n))o.material=basic(0xfff1b0);else{o.material=toon(o.material.color?o.material.color.getHex():0xffffff);o.castShadow=o.receiveShadow=true}});
   g.add(r);this.room=r;const lid=r.getObjectByName('lid');if(lid)lid.rotation.x=-1.1}
  else{const gl=new THREE.MeshBasicMaterial({color:0xdff4ff,transparent:true,opacity:.16,depthWrite:false});g.add(box(8.4,.3,4.4,toon(0xc9955a),0,-.3,0));
   for(const[x,z,w,d]of[[0,-1.22,3.3,.05],[0,1.22,3.3,.05],[-1.63,0,.05,2.4],[1.63,0,.05,2.4]]){const m=box(w,3,d,gl,x,1.5,z);m.castShadow=false;g.add(m)}}
  this.inner=new THREE.Group();g.add(this.inner);this.fill()},
 fill(){const I=this.inner;while(I.children.length)I.remove(I.children[0]);const T=S.terra,sub=TSUB.find(s=>s[0]==T.sub)||TSUB[0];
  I.add(box(3.2,.22,2.4,toon(sub[3]),0,.11,0));if(T.sub=='leaf')for(let i=0;i<26;i++){const l=ball(.12,toon([0xb77a3e,0xd09a4e,0x9a6432][i%3]),R(-1.5,1.5),.24,R(-1.1,1.1),1.4,.12,.8,8);l.rotation.y=R(0,6);I.add(l)}
  if(T.sub=='moss')for(let i=0;i<10;i++)I.add(ball(.18,toon(0x4f8a3a),R(-1.4,1.4),.2,R(-1,1),1.3,.4,1,8));
  this.spots={floor:V(-.2,.22,.3)};
  if(T.on.branch){I.add(seg(V(-1.3,.22,-.6),V(.9,2.5,-.2),.06,toon(0x8a6240)),seg(V(.1,1.3,-.4),V(1.2,1.9,.3),.04,toon(0x8a6240)));this.spots.branch=V(.6,2.2,-.25)}
  if(T.on.plant){for(let i=0;i<6;i++){const a=i/6*6.28;I.add(seg(V(1.1,.22,-.7),V(1.1+Math.cos(a)*.45,1.1+i*.12,-.7+Math.sin(a)*.45),.02,toon(0x4f8a3a)),ball(.32,toon(i%2?0x4fae45:0x3f9a3a),1.1+Math.cos(a)*.6,1.15+i*.12,-.7+Math.sin(a)*.6,1,.12,.65,10))}this.spots.plant=V(1.1,1.8,-.4)}
  if(T.on.moss){I.add(ball(.42,toon(0x9a9a92,{flatShading:true}),-1.1,.35,.6,1.2,.7,1,7),ball(.4,toon(0x5f9a46),-1.1,.55,.6,1.15,.35,.95,10))}
  if(T.on.flower){const C=[0xff9ad5,0xffd23f,0xffffff];for(let i=0;i<4;i++){const x=-.4+i*.35,z=.8;I.add(seg(V(x,.22,z),V(x,.75+i%2*.15,z),.015,toon(0x4f9a3a)));for(let j=0;j<5;j++){const q=j/5*6.28;I.add(ball(.06,toon(C[i%3]),x+Math.cos(q)*.07,.78+i%2*.15,z+Math.sin(q)*.07,1,.5,1,8))}}}
  if(T.on.bark){const b=new THREE.Mesh(new THREE.CylinderGeometry(.45,.45,1.1,12,1,true,0,Math.PI),toon(0x7a5232,{side:THREE.DoubleSide}));b.rotation.z=Math.PI/2;b.position.set(.2,.22,-.8);I.add(b)}
  if(T.on.vine){for(let i=0;i<8;i++)I.add(ball(.14,toon(0x5aa046),1.5,.4+i*.33,-1.0+Math.sin(i)*.15,.5,1,1.2,8));this.spots.vine=V(1.4,2.6,-.9)}
  I.traverse(o=>{if(o.isMesh)o.castShadow=true})},
 pet(){if(this.M){this.inner.remove(this.M.root);this.M=null}const m=S.ms.find(q=>q.id==S.terra.mid)||S.ms[0];if(!m)return;S.terra.mid=m.id;
  const M=buildMantis(m.sp,m.stage,m.o);M.root.position.copy(this.spots.floor);M.root.rotation.y=-.4;this.inner.add(M.root);this.M=M;this.m=m;this.at='floor';this.st='idle';this.t=0;this.next=3},
 open(id){if(this.on)return;if(id)S.terra.mid=id;fade(()=>{this.on=true;this.save={t:controls.target.clone(),p:camera.position.clone(),mn:controls.minDistance,mx:controls.maxDistance};camGoal=null;
   if(!this.g)this.build();this.g.visible=true;this.pet();controls.target.copy(TERRA_AT).add(V(0,1.5,0));camera.position.copy(TERRA_AT).add(V(1.6,3.4,8.2));controls.minDistance=3.5;controls.maxDistance=13;controls.update();
   document.body.classList.add('inroom');this.ui();play('tab');if(!S.terra.seen){S.terra.seen=1;queueCard('x','terra:tip')}})},
 close(){if(!this.on)return;fade(()=>{this.on=false;this.g.visible=false;controls.target.copy(this.save.t);camera.position.copy(this.save.p);controls.minDistance=this.save.mn;controls.maxDistance=this.save.mx;controls.update();
   document.body.classList.remove('inroom');const u=$('terraui');if(u)u.classList.remove('on');play('tab');save()})},
 ui(){let u=$('terraui');if(!u){u=document.createElement('div');u.id='terraui';$('view').appendChild(u);u.addEventListener('click',ev=>{const b=ev.target.closest('[data-t]');if(b)this.act(b.dataset.t,b.dataset.v)})}
  const T=S.terra,m=this.m;u.innerHTML=`<div class="th"><b>내 방 사육장</b><span class="mut">${m?esc(m.name)+' · '+SP[m.sp].n:''}</span><button class="x" data-t="x" aria-label="닫기">×</button></div>
  <div class="trow"><span>누가 놀러 올까?</span><div class="tch">${S.ms.slice(0,30).map(q=>`<button class="${q.id==T.mid?'on':''}" data-t="who" data-v="${q.id}">${esc(q.name)}</button>`).join('')}</div></div>
  <div class="trow"><span>바닥재</span><div class="tch">${TSUB.map(([k,n,c])=>`<button class="${T.sub==k?'on':''}" data-t="sub" data-v="${k}" ${T.own[k]||S.dew>=c?'':'disabled'}>${n}${T.own[k]?'':' · '+fmt(c)}</button>`).join('')}</div></div>
  <div class="trow"><span>꾸미기</span><div class="tch">${TITEMS.map(([k,n,c])=>`<button class="${T.on[k]?'on':''}" data-t="item" data-v="${k}" ${T.own[k]||S.dew>=c?'':'disabled'}>${n}${T.own[k]?'':' · '+fmt(c)}</button>`).join('')}</div></div>
  <div class="trow act"><button class="btn" data-t="mist">분무하기</button><button class="btn" data-t="feed">초파리 주기</button><button class="btn gh" data-t="tip">돌보기 수첩</button></div>`;u.classList.add('on')},
 act(a,v){const T=S.terra;
  if(a=='x')return this.close();
  if(a=='who'){T.mid=+v;this.pet();this.ui();play('pick');return}
  if(a=='sub'||a=='item'){const L=a=='sub'?TSUB:TITEMS,it=L.find(q=>q[0]==v);if(!T.own[v]){if(S.dew<it[2]){play('no');return}S.dew-=it[2];T.own[v]=1}
   if(a=='sub')T.sub=v;else T.on[v]=!T.on[v];this.fill();if(this.M){this.at='floor';this.M.root.position.copy(this.spots.floor);this.inner.add(this.M.root)}this.ui();play('place_item',.6);if(a=='item'&&T.on[v])toast(`<b>${it[1]}</b> ${it[3]}`);save();return}
  if(a=='mist'){this.mist();return}
  if(a=='feed'){this.feed();return}
  if(a=='tip'){showCard('x','terra:tip');return}},
 mist(){play('mist',.6);for(let i=0;i<26;i++){const d=new THREE.Mesh(new THREE.SphereGeometry(.035,5,4),new THREE.MeshBasicMaterial({color:0xbfe8ff,transparent:true,opacity:.85}));
   d.position.copy(TERRA_AT).add(V(R(-1.5,1.5),R(2.2,2.9),R(-1,1)));scene.add(d);this.drops.push({d,v:-R(.6,1.4),y0:TERRA_AT.y+R(.25,1.2)})}
  const today=TODAY();if(S.terra.mistD!=today){S.terra.mistD=today;S.terra.mistN=0}S.terra.mistN++;
  setTimeout(()=>{if(this.M&&this.on){this.st='drink';this.t=0;this.say(pick(['꿀꺽꿀꺽~','시원해요!','촉촉해요']))}},900);
  if(S.terra.mistN==1&&this.m){const gift=Math.max(30,Math.round(income()*30));S.dew+=gift;logD(this.m,'mist','분무기로 물을 뿌려 주니 물방울을 마셨어요.');toast(`오늘 첫 분무! 이슬 ${fmt(gift)}`)}
  if(this.m)wishDone('pet',this.m.id)},
 feed(){if(this.flies.length)return;play('pick',.4);for(let i=0;i<3;i++){const f=new THREE.Group();f.add(ball(.035,toon(0x3a2a1a),0,0,0,1.4,1,1,6),ball(.03,toon(0xff4a3a),.04,.01,0,1,1,1,6));
   const w=ball(.04,new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.6}),-.01,.03,0,1,.2,1.4,6);f.add(w);f.position.copy(TERRA_AT).add(V(R(-1,1),R(1,2.4),R(-.8,.8)));scene.add(f);
   this.flies.push({f,ph:R(0,6),c:V(f.position.x,f.position.y,f.position.z)})}this.say('앗, 뭐가 날아다녀요!')},
 say(txt){if(!this.M)return;const v=this.M.head.getWorldPosition(new THREE.Vector3()).add(V(0,.5,0));pop(v,txt,'big')},
 tick(now,dt){for(let i=this.drops.length-1;i>=0;i--){const q=this.drops[i];q.d.position.y+=q.v*dt*2;if(q.d.position.y<q.y0){scene.remove(q.d);this.drops.splice(i,1)}}
  if(!this.on||!this.M)return;this.t+=dt;const M=this.M,P=M.root.position;
  this.flies.forEach(q=>{q.ph+=dt*3;q.f.position.set(q.c.x+Math.cos(q.ph)*.35,q.c.y+Math.sin(q.ph*1.7)*.2,q.c.z+Math.sin(q.ph)*.35)});
  if(this.flies.length&&this.st!='hunt'){this.st='hunt';this.t=0}
  if(this.st=='hunt'){const q=this.flies[0];const w=P.clone().add(TERRA_AT);M.head.lookAt?.(q.f.position);const k=Math.min(1,this.t/1.4);M.arms[0].rotation.z=k<.8?k*.6:1.6;M.arms[1].rotation.z=M.arms[0].rotation.z;
   if(this.t>1.4){scene.remove(q.f);this.flies.shift();this.t=0;this.say('냠!');play('eat',.5);M.arms.forEach(a=>a.rotation.z=0);if(!this.flies.length){this.st='idle';this.next=3;if(this.m){this.m.g=Math.min(99,this.m.g+3);logD(this.m,'feed','초파리를 맛있게 먹었어요.');S.st.tfeed=(S.st.tfeed||0)+1}}}return}
  if(this.st=='drink'){M.head.rotation.z=-.3+Math.sin(this.t*6)*.06;if(this.t>2.5){M.head.rotation.z=0;this.st='idle';this.next=2}return}
  if(this.st=='idle'){M.root.rotation.z=Math.sin(now/700)*.03;M.head.rotation.y=Math.sin(now/1300)*.4;if(this.t>this.next){const ks=Object.keys(this.spots).filter(k=>k!=this.at);const k=pick(ks);this.goal={k,from:P.clone(),to:this.spots[k].clone(),t:0};this.st='move';this.t=0}}
  if(this.st=='move'){const g=this.goal;g.t+=dt/2.6;const k=Math.min(1,g.t),s=k*k*(3-2*k);P.lerpVectors(g.from,g.to,s);P.y+=Math.sin(s*Math.PI)*.25;
   M.root.rotation.y=Math.atan2(-(g.to.z-g.from.z),g.to.x-g.from.x);M.legs.forEach(L=>L.g.rotation.y=Math.sin(now/90+L.ph)*.4);
   if(k>=1){this.at=g.k;this.st='idle';this.t=0;this.next=R(5,10);M.legs.forEach(L=>L.g.rotation.y=0);if(g.k=='branch'&&this.m)this.say('높은 곳이 좋아요!')}}}};
const TTIP='<h4>사마귀 돌보기 수첩</h4><div class="fun"><strong>진짜 사마귀를 키운다면</strong><ul><li>사육장 높이는 사마귀 몸길이의 <b>3배</b> 넘게 해 줘요. 허물을 벗을 때 거꾸로 매달릴 공간이 필요해요.</li><li><b>나뭇가지</b>를 꼭 넣어 줘요. 붙잡고 매달릴 곳이 있어야 허물을 잘 벗어요.</li><li>하루에 한두 번 벽에 물을 뿌려 줘요. 사마귀는 벽에 맺힌 물방울을 마셔요. 너무 축축하면 곰팡이가 생기니 조금씩!</li><li>한 통에 <b>한 마리</b>만 키워요. 같이 두면 서로 다투거나 잡아먹을 수 있어요.</li><li>아기 사마귀는 초파리처럼 작은 곤충을, 크면 더 큰 곤충을 먹어요. 움직이는 먹이를 좋아해요.</li></ul></div><p class="mut">게임 속 사육장에서는 마을 주민 누구나 놀러 올 수 있어요.</p>';
function terraCard(id){return id=='terra:tip'?['돌보기 수첩',TTIP]:['','']}

// ================= raise: observation diary =================
const DK={born:'🥚',molt:'🌿',adult:'🦋',lay:'🫧',exu:'📎',feed:'🍽️',mist:'💧',memo:'✏️'};
function diaryCard(id){const m=S.ms.find(q=>q.id==+id.slice(6));if(!m)return['',''];const d=(S.diary&&S.diary[m.id])||[],memo=(S.memo&&S.memo[m.id])||'';
 const cm=[0,3.5,5.5][m.stage]*(SP[m.sp].sc||1)*(1+m.g/400);
 const born=m.born?new Date(m.born):null,fmtD=t=>{const x=new Date(t);return `${x.getMonth()+1}월 ${x.getDate()}일`};
 return['관찰 일기',`<div class="letter diary"><div class="lhd"><span class="lpic">${img(m.sp,m.stage,m.o)}</span><div><b>${esc(m.name)}의 관찰 일기</b><br><span class="mut">${SP[m.sp].n} · ${STG[m.stage]}${m.gen>1?` · ${m.gen}세대`:''}${m.mom?` · 엄마 ${esc(m.mom)}`:''}</span></div></div>
  <ul class="dl"><li>${born?fmtD(born)+'에 태어났어요':'처음부터 마을에 살던 사마귀예요'}</li><li>키: 약 <b>${(cm||2).toFixed(1)}cm</b> · 허물 ${S.st&&m.exu?`${m.exu}개 붙임`:'아직 안 붙임'} · 하트 ${'♥'.repeat(heartLv(m))||'-'}</li></ul>
  <div class="dent">${d.slice().reverse().slice(0,14).map(q=>`<p><span>${DK[q.k]||'•'} ${fmtD(q.t)}</span> ${esc(q.txt)}</p>`).join('')||'<p class="mut">아직 기록이 없어요. 허물을 벗거나 사육장에서 돌봐 주면 일기가 쌓여요.</p>'}</div>
  <label class="memo">오늘의 관찰 한 줄<textarea id="memo" data-mid="${m.id}" maxlength="140" placeholder="예) 오늘은 나뭇가지 꼭대기까지 올라갔다!">${esc(memo)}</textarea></label>
  <div class="lvrow"><button class="btn sm" data-act="memosave" data-id="${m.id}">일기에 적기</button><button class="btn sm gh" data-act="terra" data-id="${m.id}">사육장에 데려가기</button></div></div>`]}
function memoSave(id){const t=($('memo')||{}).value||'';const m=S.ms.find(q=>q.id==id);if(!m||!t.trim())return;S.memo=S.memo||{};S.memo[id]='';logD(m,'memo',t.trim().slice(0,140));play('diary_write',.6);toast('관찰 일기에 적었어요.');save();drawCard()}
