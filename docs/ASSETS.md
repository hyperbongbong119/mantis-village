# 사마귀 마을 — 시설 3D 에셋 (에셋 담당)

블렌더 스크립트로 만든 시설 모델 5종. 모두 `models/fac_<id>.json`(glTF + 버퍼를 한 파일에 넣은 것)이며
게임처럼 **MeshToonMaterial(4단 그라디언트) + OutlineEffect** 로 미리보기를 확인했다.

| 파일 | 시설 | 삼각형 | 크기 | 높이 | 미리보기 |
|---|---|---:|---:|---:|---|
| `models/fac_cafe.json` | 버섯 카페 | 5,950 | 178 KB | 3.57 | `docs/assets/fac_cafe.png` |
| `models/fac_library.json` | 솔방울 도서관 | 5,976 | 208 KB | 4.76 | `docs/assets/fac_library.png` |
| `models/fac_icecream.json` | 이슬 아이스크림 가게 | 5,084 | 157 KB | 4.45 | `docs/assets/fac_icecream.png` |
| `models/fac_nursery.json` | 꼬마 유치원 | 4,306 | 139 KB | 3.50 | `docs/assets/fac_nursery.png` |
| `models/fac_spa.json` | 폭포 온천 | 5,272 | 158 KB | 3.09 | `docs/assets/fac_spa.png` |
| `models/room_terrarium.json` | 내 방 + 사육장 | 5,372 | 166 KB | — | `docs/assets/room_terrarium.png` |
| `models/ride_boat.json` | 호두 유람선 | 3,768 | 108 KB | 2.95 | `docs/assets/ride_boat.png` |

예산: 건물당 삼각형 6,000개 이하, json 250 KB 이하 → 모두 통과.
미리보기 PNG는 4칸: 정면 · 게임 카메라 같은 3/4 위 · 옆면 · 문 열린 클로즈업.
분홍 캡슐 = 어른 사마귀(1.35), 분홍 고리 = 필요한 문 높이 1.50.

## 검증 결과 (`fac_gen.py` 가 자동으로 검사)

| 시설 | 문 아래 실제 여유 높이 | 뒤집힌 면 | 떠 있는 부품 | 문 앞 막힘 |
|---|---:|---|---|---|
| cafe | 1.62 | 없음 | 없음 | 없음 |
| library | 1.63 | 없음 | 없음 | 없음 |
| icecream | 1.72 | 없음 | 없음 | 없음 |
| nursery | 1.74 | 없음 | 없음 | 없음 |
| spa | 1.71 | 없음 | 없음 | 없음 |

- 문 여유 높이: 문 폭의 15~85% 지점과, 문 평면에서 앞으로 0.6까지의 지점에서 위로 광선을 쏴서
  문을 뺀 모든 메시에 처음 닿는 높이(가장 낮은 값). 기준 1.35 + 0.15 = 1.50 이상이어야 한다.
- 문 앞 막힘: 문 앞 1 m에서 높이 0.1~1.5로 문 평면을 향해 쏜 광선이 다른 메시에 닿으면 실패.
- 뒤집힌 면: 닫힌 조각마다 부호 있는 부피를 계산해서 음수면 실패(툰 셰이딩에서 까맣게 보이는 면).
- 떠 있는 부품: 연결된 조각들의 바운딩박스 접촉(2 cm 허용)으로 묶었을 때 땅(y ≤ 0.03)과 이어지지 않는 조각이 있으면 실패.

## 스타일 가이드

- 느낌: 말랑한 소프트비닐 장난감 · 동화책. 두툼하고 둥근 모양, 모서리는 모두 베벨(하든 노멀), 파스텔이지만 형광은 금지.
- 장난감 디테일: 문틀 볼트(`Metal`), 판자 홈, 작은 랜턴, 꽃 화분, 아이콘 간판(글자 없음).
- 다른 게임 디자인을 따라 하지 않는다. 사마귀 마을만의 소재(버섯, 솔방울, 이슬, 나뭇잎)를 쓴다.

### 팔레트 (머티리얼 이름 = 역할, 값 = 게임 `toon(0x…)` 와 같은 sRGB hex)

| 이름 | hex | 쓰임 |
|---|---|---|
| Cream / CreamLight / Wall | f6ead2 / fff6e8 / fff1e0 | 버섯 기둥, 벽, 컵 |
| Wood / WoodDark / WoodLight | c08a56 / 8a5a36 / e2b47e | 문, 문틀, 판자, 기둥 |
| CapRed / Dot / Gill | e8473c / fffaf0 / f3d9b8 | 버섯 갓, 점, 갓 아래 주름 |
| Scale / ScaleTip | 94613c / d6a271 | 솔방울 비늘(안쪽 / 끝) |
| Stone / StoneDark / Moss | cdc8bf / 9e978e / 8fcf6a | 바닥돌, 바위, 이끼 |
| Leaf / LeafDark | 6cc04a / 3f9a52 | 잎, 덤불 |
| Glow | ffe28a | 창문, 랜턴 — **밤에 빛나게 할 머티리얼** |
| Inside | 5a3a24 | 문 뒤의 어두운 실내(문을 열면 보임) |
| Awning1 / Awning2 | ff6f9f / ffffff | 줄무늬 차양, 사탕 기둥 |
| Water / Foam | 8fe0e8 / e9fbff | 온천물, 폭포, 물거품 |
| Roof / RoofDark | ff9ad5 / e57bb8 | 유치원 지붕 |
| Pink, PinkLight, Mint, Yellow, Sky, Coral, Lilac, Red, Blue, Board, Chalk, Cone, ConeDark, Scoop1~3, Cherry, Book* | | 소품 |

블렌더 Base Color에는 이 hex를 **선형값으로 바꿔서** 넣는다(sRGB→linear).
게임은 `ColorManagement.legacyMode=false` 이고 `color.getHex(SRGBColorSpace)` 로 읽으므로 hex가 그대로 돌아온다.

### 크기 기준 (캐릭터에서 크기를 정한다 — 보기 좋은 크기가 아니다)

| 항목 | 값 |
|---|---|
| 1 유닛 | 게임 월드 1 유닛 |
| 어른 사마귀 | 머리 꼭대기 1.35 (더듬이 ~1.7), 몸길이 ~1.6 |
| 어린이 / 아기 | 1.1 / 0.8 |
| 문 개구부 | 높이 1.55~1.7, 폭 0.85~1.0, 문턱 y≈0 (실제 0.05 — 바닥판 두께) |
| 의자 / 탁자 / 카운터 | 0.35~0.4 / 0.5~0.6 / 0.75~0.85 |
| 창문 아랫변 | ~0.7~0.9 |
| 지붕·처마 밑 | 사마귀가 지나는 곳은 1.5 이상 |

## 노드 이름 규칙 (건설 애니메이션용)

모든 노드는 최상위(평평한 구조)이며, 원점 = 그 부품이 자라나는 피벗이다.

| 접두사 | 단계 | 예 |
|---|---|---|
| `found_` | 0 기초 (바닥, 기단, 디딤돌) | `found_base`, `found_deck`, `found_pool` |
| `wall_`, `pillar_` | 1 벽·기둥 | `wall_stem`, `pillar_1`, `pillar_beam` |
| `door` | 1 (벽과 같이) — **피벗 = 경첩**, `rotation.y` 음수면 바깥(+z)으로 열림 | `door` |
| `win_` | 1 창문 (Glow 포함) | `win_1`, `win_front` |
| `roof_` | 2 지붕 | `roof_cap`, `roof_scales3`, `roof_awning` |
| `deco_` | 2 (지붕 뒤) 간판·꽃·랜턴·가구 | `deco_sign`, `deco_terrace` |

## 시설별 메모 (로컬 좌표, 원점 = 땅 위 중심, 기존 `buildFac` 와 같음)

문 데이터: 경첩(hinge)은 문틀 -x 쪽, 문은 +x 방향으로 뻗고 문 평면의 바깥 방향(normal)은 모두 **+z**.
"접근점" = 주민이 문으로 걸어올 때 멈출 위치.

### cafe — 버섯 카페
- 구성: 납작한 돌 기단(r 1.24) + 버섯 기둥(r 0.95→0.82, 높이 2.15) + 빨간 갓(r 1.86, 아랫면 y≈1.93, 꼭대기 3.26) + 굴뚝.
- 문: 평면 z=1.0, 중심 x=0, 개구부 폭 0.90 × 높이 1.70(아치, y 0.05~1.75), 경첩 (-0.45, 0.05, 1.0). 접근점 (0, 0, 1.4).
- 창: `win_1/2` 둥근 창, 중심 높이 1.12, 각도 ±55°.
- 테라스(`deco_terrace`): 탁자 중심 (1.9, 0.9), 상판 높이 0.56. 버섯 의자 3개(앉는 높이 0.39)는 기존 슬롯 위치
  T+0.85·(cos a, sin a), a=0/2.1/4.2 → **기존 `slot(...,.38,...,'sit','cup')` 그대로 맞음**.
- 크기: x -1.83~2.97, z -1.84~2.43 (디딤돌 포함). 장애물 `addObs(f.x,f.z,1.1)` 그대로 써도 됨.

### library — 솔방울 도서관
- 구성: 판자 그루터기 몸통(r 1.0, 높이 2.15) 위에 솔방울(비늘 6단, 가장 넓은 곳 r 1.5, 꼭대기 잎 4.76).
  비늘 1~2단 = `wall_scales1/2`, 3~6단 = `roof_scales3..6`.
- 문: 평면 z=1.08, 중심 x=0, 폭 0.92 × 높이 1.70(아치), 경첩 (-0.46, 0.06, 1.08). 접근점 (0, 0, 1.5).
- 벤치(`deco_bench`): x 1.29~2.71, z 0.3, 앉는 면 0.42, 등받이는 -z 쪽 → 슬롯 (1.7,.3)/(2.3,.3) y .42 그대로.
- 책장(`deco_shelf`): 중심 (2.1, -1.1), 폭 0.92 × 높이 1.1(+ 작은 지붕 1.4), 앞면 +z → 서서 읽는 슬롯 (2.1, -.42) 그대로.
- 창: `win_1/2` 몸통(높이 1.12), `win_3/4` 비늘 사이 지붕창.
- 크기: x -1.59~2.71, z -1.57~2.47. 장애물 r 1.4 그대로.

### icecream — 이슬 아이스크림 가게 (앞 = +x)
- 구성: 판자 데크 x -1.35~0.68, z -1.0~1.0 / 카운터 x -0.25~0.5, z ±0.85, **상판 높이 0.85** /
  사탕 기둥 4개 (0.6, ±0.92), (-1.25, ±0.92) / 줄무늬 차양(앞 1.98, 뒤 2.28로 기울어짐) / 지붕 위 큰 콘 간판(최고 4.45).
- 점원 방: 카운터 뒤 x -1.25~-0.3 (뒷벽 + -z 낮은 벽). 점원 슬롯 (-0.85, 0) 이 방 안에 있다.
- 문: 옆문(+z 쪽), 평면 z=0.92, 중심 x=-0.77, 폭 0.84(개구부 0.86) × 높이 1.65(인방 아래 1.72), 경첩 (-1.19, 0.05, 0.92).
  접근점 (-0.77, 0, 1.35) → 문 → 점원 슬롯.
- 손님 슬롯 (1.15, ±0.45) 은 카운터 앞, 처마 밖 → 비어 있음.
- 창: `win_back` (뒷벽, -x 방향, 높이 1.55). 랜턴 2개(`deco_lanterns`)도 Glow.
- 크기: x -1.49~0.83, z -1.05~1.05. 장애물 r 1.0 그대로.

### nursery — 꼬마 유치원
- 구성: 나무 바닥 x -1.66~0.9, z ±1.02 (두께 0.05) / 방 x -1.6~-0.4, z ±0.85, 벽 높이 1.9 /
  박공지붕(용마루 x 방향, 꼭대기 3.1, 처마 ~1.8) 이 앞쪽 열린 베란다(x -0.4~0.9)까지 덮는다 / 베란다 기둥 (0.78, ±0.95).
- **바뀐 점**: 원래 상자 집(x -1.5~0.3)은 아이 슬롯 (-0.1, 0) 과 겹쳤다. 이제 방을 뒤로 물리고(x 중심 -1.0)
  아이 의자 3개(앉는 높이 0.165)는 지붕 아래 베란다에 있다 → 슬롯 (.3,±.7), (-.1,0) y .16 그대로 맞음.
- 문: +z 벽, 평면 z=0.90, 중심 x=-1.0, 폭 0.90 × 높이 1.68(y 0.05~1.73), 경첩 (-1.45, 0.05, 0.90). 접근점 (-1.0, 0, 1.35).
- 칠판(`deco_board`): x≈1.6 이젤, 칠판 면은 -x(선생님 쪽). 선생님 슬롯 (1.25, 0) 그대로.
- 창: `win_front`(방 앞벽, +x 방향, 아이들 쪽), `win_side`(-z).
- 크기: x -2.05~2.0, z ±1.29. 장애물은 방 중심으로 옮기기 권장: 로컬 (-1.0, 0) r 0.9.

### spa — 폭포 온천
- 구성: 온천물 원판 r 1.5, 수면 y 0.2 (`found_pool`) / 테두리 돌 r≈1.62(+z 쪽 입구 틈) /
  뒤쪽(-z) 폭포 바위 x -2.1~1.5, z -2.65~-1.4, 높이 ~2.2 + 물줄기 / 탈의실 오두막 x 1.65~2.85, z -1.55~-0.55, 지붕 꼭대기 2.9.
- 슬롯 (-.6,.1), (.4,-.5), (.5,.6) 는 물 안 → 비어 있음. 김 스프라이트(`ex.st`, y .3~1.7)는 그대로 쓰면 된다.
- 문: 오두막 +z 면, 평면 z=-0.53, 중심 x=2.25, 폭 0.88 × 높이 1.65(y 0.05~1.70), 경첩 (1.81, 0.05, -0.53). 접근점 (2.25, 0, -0.1).
- 창: `win_hut` (오두막 -x 면, 온천 쪽). 돌 등(`deco_lamp`)도 Glow.
- 크기: x -2.25~3.28, z -2.65~2.41. 장애물: 온천 (0,0) r 1.5 + 오두막 로컬 (2.25,-1.05) r 0.75 + 바위 로컬 (-0.25,-1.95) r 1.0 권장.

### room_terrarium — 내 방 + 사육장 (`assets-src/room_gen.py`, 예산 15k / 400 KB)
- 원점 = **사육장 바닥 윗면 중심** (`floor_base` 윗면이 y=0), +z = 앞 유리 / 카메라 쪽.
- **사육장 안쪽 공간: x ±1.6, z ±1.2, y 0~3.0 (3.2 × 2.4 × 3.0) — 완전히 비어 있음** (생성기가 안쪽에 다른 노드의 꼭짓점이 0개인지 검사).
  바닥재·나뭇가지·식물은 게임 코드에서 y=0 위에 놓으면 된다.
- 유리(머티리얼 `Glass`, 0xdff4ff, 두께 0.05, 각각 별도 노드, 피벗 = 판의 아래 가운데):
  `glass_front` (z +1.225) · `glass_back` (z -1.225) · `glass_l` (x -1.625) · `glass_r` (x +1.625), 높이 0~3.0.
  `glass_front.visible=false` 로 숨기면 안이 바로 보인다. 투명 처리 예:
  `if(m.name=='Glass'){mat.transparent=true;mat.opacity=.28;mat.depthWrite=false}` (미리보기도 이렇게 그림).
- `tank_frame`: 모서리 기둥 4개(±1.66, ±1.26) + 위 테두리(y 3.0~3.1). `lid`: 망 뚜껑 y 3.1~3.2(손잡이 3.31),
  **피벗 = 뒤쪽 모서리 (0, 3.1, -1.32)** → `lid.rotation.x = -1.1` 로 열 수 있음.
- `desk`: 상판 y -0.4~-0.15, x -4.0~4.4, z -2.45~2.0, 오른쪽 서랍장. 방 바닥 윗면 y=-4.6 (`room_floor`).
  즉 아이 책상 높이 ≈ 4.45 (사마귀 1.35 기준 동화책 비율).
- 방: `room_floor` (x -8~7, z -3~6.6), `room_wall_back` (z -3), `room_wall_left` (x -8), 벽 높이 13.5(위는 화면 밖).
  `window`(낮 하늘 `Daylight`, 구름·해) 는 사육장 바로 뒤 x -2.5~3.1, y 1.7~6.5. `curtain_l/r`, `curtain_rod`.
- `shelf`: 왼쪽 벽 선반(y 3.6) + 책 5권 + 화분. `rug`: 둥근 줄무늬 러그 중심 (0.5, -4.6, 3.5) r 2.95.
- 소품: `deco_lamp`(책상 스탠드, Glow 전구), `deco_spray`(분무기 — 사마귀 물 주기), `deco_desk`(연필꽂이, 공책).
- 전체 범위: x -8~7, y -4.8~8.9, z -3~6.6.

### ride_boat — 호두 껍데기 유람선 (예산 8k / 250 KB)
- 원점 = 선체 중심의 **수면** (y=0), 뱃머리 +x. 선체 길이 3.6 (x ±1.8) × 폭 1.58, 용골 y -0.55, 테두리 y 0.4.
  꼬리 덩굴·뱃머리 끝 포함 전체 범위 x -2.05~1.97, y -0.55~2.95, z ±0.87(구명 튜브 포함).
- 노드: `hull`(호두 무늬 주름 + 짙은 이음선 테두리, 안쪽은 밝은 색) · `deck`(판자, 윗면 y -0.055) ·
  `seat_0`(앞, x 0.5) · `seat_1`(뒤, x -0.5) · `pillar_poles`(가운데 줄 기둥 x ±1.15) · `roof_leaf`(나뭇잎 차양, 아랫면 ≈1.82) ·
  `mast`(x -1.15, 꼭대기 2.88) · `flag` · `deco_lantern`(뱃머리 Glow) · `deco_ring`(양옆 구명 튜브) · `deco_stem`(고물 꼭지).
- **좌석**: 벤치 길이 1.0(z ±0.5), 뱃머리를 향함(등받이는 -x 쪽). `seat_N` 피벗 = 방석 윗면 가운데 **(±0.5, 0.40, 0)**,
  갑판에서 0.455 위. 사마귀를 피벗에 앉히고 `ry=0`(+x 바라봄).
- **`flag`**: 피벗 = 돛대에 붙은 쪽 (-1.15, 2.6, 0), 천은 -x(뒤)로 날림 → `flag.rotation.y = Math.sin(t*3)*.25` 로 흔들기.
- 앉은 사마귀(앉은키 ~1.0)의 머리 ≈ 1.4 < 차양 1.82. 서 있는 어른(1.35)도 갑판에서 차양까지 여유 있음.

## 게임에 넣는 법 (개발자용 — index.html 은 에셋 담당이 건드리지 않았음)

```js
// 1) MODELS 목록 끝에 추가 (GL['fac_cafe'] 등으로 로드됨)
'fac_cafe','fac_library','fac_icecream','fac_nursery','fac_spa'

// 2) 머티리얼 변환: 이름별로 하나씩, 색은 그대로 toon. Glow는 밤에 켜기 위해 따로 모아 둔다.
const FACM={},FGLOW=[];
function facMat(m){const n=(m.name||'').replace(/\.\d+$/,'');if(FACM[n])return FACM[n];
 const hex=m.color.getHex(THREE.SRGBColorSpace||'srgb');
 const t=n=='Glow'?new THREE.MeshToonMaterial({color:hex,gradientMap:grad,emissive:0xffb347,emissiveIntensity:0}):toon(hex);
 if(n=='Glow')FGLOW.push(t);return FACM[n]=t}

// 3) buildFac(f) 의 `return{g,sl,ex};` 바로 앞에: 모델이 있으면 절차 생성 메시를 빼고 모델 노드를 넣는다.
//    slot()/addObs()/ex(온천 김 등)은 그대로 유지된다.
 const FM=GL['fac_'+f.id];
 if(FM){const keep=new Set();Object.values(ex).forEach(v=>(Array.isArray(v)?v:[v]).forEach(o=>o&&o.isObject3D&&keep.add(o)));
  g.children.slice().forEach(c=>{if(!keep.has(c))g.remove(c)});
  FM.children.forEach(c0=>{const c=c0.clone(true);c.traverse(q=>{if(q.isMesh){q.castShadow=q.receiveShadow=true;q.material=facMat(q.material)}});g.add(c)});
  ex.door=g.getObjectByName('door')}

// 4) animateBuild: 높이로 추측하던 단계를 노드 이름으로 정한다 (이름 없는 자식은 예전 방식).
const PRE={found:0,wall:1,pillar:1,door:1,win:1,roof:2,deco:2};
 items.forEach((it,i)=>{const m=/^(found|wall|pillar|door|win|roof|deco)/.exec(it.o.name);
  const ph=m?PRE[m[1]]:(it.lo<.12&&it.hi<.45?0:(it.lo>H*.45?2:1));
  it.ph=ph;it.t0=ph*1.4+(m&&m[1]=='deco'?.6:0)+(i/N)*1.2;it.o.scale.setScalar(.0001);it.o.visible=true});
// 각 노드는 자기 피벗에서 커진다: 지붕은 갓 아래, 문은 경첩, 기둥은 바닥에서.

// 5) 문 열기 (주민이 문 접근점에 도착/출발할 때, k = 0..1)
 if(X.ex.door)X.ex.door.rotation.y=-1.2*k;   // 음수 = 바깥(+z)으로 열림. 0 = 닫힘

// 6) 밤에 창문 켜기: applyDay(k) 안에서 (k=1 낮, 0 밤)
 FGLOW.forEach(m=>m.emissiveIntensity=(1-k)*.9);

// 7) (선택) 장애물 보정 — 회전된 로컬 좌표를 월드로
const lw=(f,x,z)=>{const c=Math.cos(f.ry),s=Math.sin(f.ry);return[f.x+x*c+z*s,f.z-x*s+z*c]};
// nursery: addObs(...lw(f,-1.0,0),.9) 로 바꾸기
// spa: addObs(...lw(f,2.25,-1.05),.75); addObs(...lw(f,-.25,-1.95),1.0) 추가
```

주의: `lvDeco`(레벨 5 이상)가 반지름 1.9에 놓는 가로등·꽃은 카페 테라스, 도서관 벤치, 온천 오두막과 겹칠 수 있다.
모델을 쓰는 시설은 반지름을 2.6 정도로 늘리거나 각도를 조정하는 것을 권장한다.

## 다시 만들기

```bash
BL=<blender-python>   # bpy 5.3 (예: scratchpad/bl/bin/python)
$BL -I assets-src/fac_gen.py -- /tmp/fac_gltf models            # 5종 모두
$BL -I assets-src/fac_gen.py -- /tmp/fac_gltf models spa        # 하나만
# 각 시설마다 REPORT 한 줄 출력: 노드별 삼각형, inverted/floating/door 검사 결과, KB
python3 -m http.server 8766 &                                   # 저장소 루트에서
NODE_PATH=<playwright 위치> THREE_DIR=<three@0.147 위치> node assets-src/fac_preview.js fac_cafe 0,1.08 docs/assets/fac_cafe.png 0
#   인자: 모델  캡슐x,z(문 앞)  출력  정면방향(도, 0=+z에서 봄)
```

| 시설 | 미리보기 인자 |
|---|---|
| cafe | `fac_cafe 0,1.08 … 0` |
| library | `fac_library 0,1.16 … 0` |
| icecream | `fac_icecream -0.77,1.0 … 60` |
| nursery | `fac_nursery -1.0,1.0 … 25` |
| spa | `fac_spa 2.25,-.35 … 15` |

방·배: `$BL -I assets-src/room_gen.py -- /tmp/room_gltf models [room boat]`, 미리보기:
`PQ='&gy=-4.8&gr=14&hide=glass_front&ck=.22' node assets-src/fac_preview.js room_terrarium 0,0 docs/assets/room_terrarium.png 0`,
`PQ='&gc=8fe0e8&cy=-0.08&hide=roof_leaf&ck=.45' node assets-src/fac_preview.js ride_boat 0,0 docs/assets/ride_boat.png 50`
(PQ: gy 바닥 높이, gc 바닥색, gr 바닥 반지름, cy 캡슐 바닥 높이, hide 4번째 칸에서 숨길 노드, ck 클로즈업 거리).

소스: `assets-src/fac_lib.py`(도형·검사·내보내기), `assets-src/fac_gen.py`(시설 5종), `assets-src/room_gen.py`(방·배),
`assets-src/fac_preview.html` + `fac_preview.js`(게임과 같은 툰+외곽선 렌더).
