# 사마귀 마을 — 사운드 문서 v2 (음향 담당)

- 엔진: `audio/sound.js` (`window.SND`). 의존성 없음.
- 샘플: `audio/smp/*.mp3` 109개, 모두 모노이고 합계 2.2 MB.
- 출처: `audio/CREDITS.md`에 파일별 원본 URL이 있습니다.
- 테스트 페이지: `audio/demo.html` (http://localhost:8766/audio/demo.html)
- v1 API는 그대로 동작합니다. 추가된 것: `mood(name, night)`, `scene({land:'harbor'…})`, `preload()`, 새 이벤트 9개.

## 1. 방향 (v2)

"전자음 같다"는 의견을 반영해 **실제로 녹음한 악기 소리**로 바꿨습니다. 느리고 포근한 힐링 게임에 맞게 만들었습니다.

- **악기:** 피아노(스타인웨이, 부드러운 세기), 칼림바(음비라), 마림바, 글로켄슈필(오르골·첼레스타 느낌), 비브라폰, 활로 켠 비브라폰,
  하프, 활로 켠 프살터리(현악 패드), 알토 리코더, 오카리나, 하모니카, 스트럼스틱(기타 느낌), 단짠(베트남 지터), 핸드차임, 발라폰, 실로폰.
  타악기는 셰이커, 우드블록, 클라베, 슬릿드럼, 프레임드럼, 탬버린, 썰매방울, 트라이앵글, 핑거심벌, 다르부카, 봉고, 카바사, 윈드차임, 오션드럼, 래칫, 귀로, 장난감 기차 호루라기, 핸드벨입니다.
- **작은 샘플러:** 악기마다 3~8개의 루트 샘플이 있고, 가장 가까운 샘플을 피치시프트해서 씁니다(최대 약 ±7반음).
  VCSL 샘플은 이름표와 실제 음높이가 한 옥타브 다르거나 수십 센트 어긋난 경우가 있습니다. 그래서 **모든 샘플의 실제 음높이를 FFT로 재서** `SMP` 표에 넣었고, 모든 음이 정확하게 납니다.
- **생성형 음악:** 무드(장소)마다 템포(60–80 bpm), 박자(4/4 또는 3/4), 조, 음계, 악기 팔레트, 반주 스타일, 코드 진행 묶음이 다릅니다.
  - 형식: 인트로 → A A′ B A″(각 8마디) → 숨 고르기 2마디. 34마디마다 진행, 모티프, 리드/응답 악기, 조, 템포(±3%)를 새로 뽑습니다.
  - 프레이즈 안에서는 리드 악기가 부르고(1–2마디), 다른 악기가 대답하고(3마디), 리드가 종지합니다(4마디). 쉼표와 여백을 많이 두었습니다.
  - 프레이즈 끝에는 차임이나 글로켄으로 반짝이는 대답을 넣습니다. 악기들은 역할별로 좌우에 배치되고, 큰 홀 리버브(3.2초)를 씁니다.
  - 밤 편곡(`night=true`)에서는 템포가 느려지고 밀도가 낮아지며 타악기가 빠지고 음역이 내려갑니다.
- **효과음과 알림:** 나무 두드림, 물방울, 종이·잎 바스락, 차임·벨로 만든 보상음입니다. 결과음은 음악과 부딪히지 않게 펜타토닉 음으로 만들었습니다.
  이슬을 연속으로 모으면 칼림바가 펜타토닉으로 한 음씩 올라갑니다. 부를 때마다 피치와 음량이 조금씩 달라집니다.
- **아이에게 맞게:** 날카롭거나 놀라게 하는 소리는 없습니다. 불꽃놀이는 프레임드럼으로 만든 "퐁", 오류는 마림바 두 음 "음~"입니다.
- **대체 소리(폴백):** 샘플 파일을 못 불러오면(file://, 오프라인, 차단) 같은 이벤트를 v1의 합성음으로 냅니다. 예외도 나지 않고 무음도 되지 않습니다(테스트로 확인).

## 2. 출처와 라이선스

| 소스 | 라이선스 | 쓴 곳 |
|---|---|---|
| Versilian Community Sample Library (VCSL), Versilian Studios — https://github.com/sgossner/VCSL (파일은 raw.githubusercontent.com/sgossner/VCSL/master/… 에서 받음) | **CC0 1.0** (LICENSE: https://raw.githubusercontent.com/sgossner/VCSL/master/LICENSE) | `audio/smp/` 109개 전부. 파일별 원본 경로는 `audio/CREDITS.md` |
| 파일 찾기용 색인: https://raw.githubusercontent.com/felixroos/dough-samples/main/vcsl.json | (색인만 사용, 오디오 아님) | — |
| 직접 합성 (`sound.js`) | 프로젝트 자체 저작 | 환경음 베드, 새·귀뚜라미·개구리·갈매기, 물·종이·잎 디테일, 목소리, 폴백 |

CC-BY 자료는 쓰지 않았으므로 README에 따로 크레딧을 넣을 의무는 없습니다. 그래도 넣고 싶다면 "Instrument samples: VCSL by Versilian Studios (CC0)" 한 줄이면 됩니다.

**실제 자연 녹음(환경음)은 아직 못 넣었습니다.** 이 작업 환경의 네트워크에서 kenney.nl, freesound.org, opengameart.org, upload.wikimedia.org가 막혀 있었습니다.
그래서 환경음은 개선한 합성음에 VCSL 녹음(오션드럼 파도, 윈드차임, 썰매방울, 핸드벨 배 종, 우드블록 딱따구리)을 섞어 만들었습니다.
나중에 CC0 녹음을 구하면 이렇게 하면 됩니다:
1. 끊김 없는 모노 루프로 만들어 `audio/smp/amb_<zone>.mp3`에 넣습니다. 예: `ffmpeg -i in.wav -ac 1 -af "afade=t=in:d=2,afade=t=out:st=58:d=2" -t 60 -q:a 6 amb_sea.mp3`. 끝과 시작을 교차페이드해 두면 좋습니다.
2. `sound.js`의 `AMB_FILES`에 zone 이름을 추가합니다.

그러면 그 zone의 합성 베드를 녹음으로 크로스페이드하고, 랜덤 이벤트(새, 파도 등)는 그 위에 계속 납니다.

## 3. API (`window.SND`)

| 호출 | 설명 |
|---|---|
| `init()` | AudioContext 생성/재개. 여러 번 불러도 안전하고, 첫 클릭/키 입력 때 자동으로 불립니다. 이때 효과음용 샘플과 현재 무드의 악기를 불러옵니다. |
| `setVolumes({master,music,ambient,sfx})` | 0~1. 기본값 `.8 / .4 / .5 / .7` |
| `music(on)` `ambient(on)` `sfx(on)` | 켜기/끄기(페이드). init 전에 불러도 상태를 기억합니다. |
| `mood(name, night?)` | 음악 크로스페이드(약 3초). 악기를 불러오는 동안 최대 3초 기다렸다가 진짜 샘플로 시작합니다. |
| `zone(name \| [names])` | 환경음 레이어. 여러 개를 겹칠 수 있고 3초 크로스페이드합니다. |
| `scene({land, night, rain, festival})` | **권장.** 1초마다 불러도 됩니다. land 키에 따라 무드와 존을 자동으로 고르고, 2초 히스테리시스가 있습니다. land는 문자열 키이며, 예전 숫자 0/1/2도 받습니다. |
| `play(name, {x,z,vol,pitch,delay,pan})` | 효과음. x,z를 주면 거리 감쇠와 좌우 패닝을 적용하고, 너무 멀면 재생하지 않습니다. |
| `voice(kind, size, opts)` | 사마귀 옹알이: `happy curious sleepy surprised sad laugh`, size 0(아기)~2(큰 종) |
| `listener(x,z,yaw,zoom)` | 청취자 = 카메라 타깃 |
| `preload()` | 샘플 전부 미리 불러오기 → `{loaded, failed}` (선택) |
| `state()` | `{vol,on,mood,night,zones,ctx,voices,samples,sampleFails}` |
| `pauseWhenHidden(bool)` | 기본 true |
| `list` | `{sfx, moods, zones, voices, lands}` |
| `_renderTest(name)` / `_renderAll()` | 오프라인 렌더로 레벨 검사(`peak, stDb, rmsDb, clip, silent`) |

동시 효과음은 최대 14개이고, 같은 이벤트는 35ms 간격에 0.3초당 4번까지만 납니다. 끝난 노드는 disconnect합니다. 모든 공개 함수는 예외를 던지지 않습니다.

## 4. 음악 무드 (19개) — `mood(name)`

| 무드 | bpm/박자 | 리드 → 응답 | 반주 / 패드 / 타악 | 느낌 |
|---|---|---|---|---|
| `day` 본섬 낮 | 74, 4/4 | 칼림바·글로켄·피아노 → 마림바·비브라폰 | 하프/피아노 아르페지오, 셰이커 | 햇살 산책 |
| `night` 밤 | 60, 4/4 | 피아노·비브라폰 → 하프 | 피아노 블록 코드, 프살터리 패드 | 자장가 |
| `playground` | 80, 4/4 | 실로폰·마림바 → 칼림바 | 마림바 바운스, 우드블록·클라베 | 통통 |
| `mountain` (=`falls`) | 70, 3/4 | 리코더·하프 → 비브라폰 | 하프 아르페지오, 활 비브라폰 패드 | 폭포 산 왈츠 |
| `rain` | 64, 4/4 | 피아노 → 비브라폰 | 재즈풍 7th 코드, 아주 작은 브러시 | 창가의 비 |
| `festival` | 80, 4/4 | 마림바·오카리나·글로켄 | 스트럼, 프레임드럼·탬버린 | 작은 축제 |
| `harbor` 항구 | 66, 3/4 | 하모니카 ↔ 오카리나 | 스트럼 왈츠, 프레임드럼·오션드럼 | 부드러운 뱃노래 |
| `firefly` 반딧불 숲 | 62, 4/4 리디안 | 칼림바 → 글로켄 | 하프, 프살터리 패드 | 반짝반짝 |
| `sunflower` 해바라기 | 78, 4/4 | 리코더·오카리나 → 칼림바 | 스트럼 | 들판 소풍 |
| `lotus` 연꽃 호수 | 62, 펜타토닉 | 단짠 → 비브라폰·차임 | 하프, 활 비브라폰, 핑거심벌 | 고요한 물 |
| `bamboo` 대나무 | 66, 펜타토닉(단조 느낌) | 오카리나·리코더 → 단짠 | 단짠 아르페지오, 슬릿드럼 | 동양풍 |
| `oasis` 사막 오아시스 | 68, 히자즈 계열 | 오카리나 → 하프·발라폰 | 하프, 다르부카(작게) | 따뜻한 모래 |
| `jungle` 정글 | 76, 펜타토닉 | 발라폰·마림바 → 칼림바 | 봉고·셰이커·슬릿드럼 | 초록 숲 |
| `maple` 단풍 골짜기 | 68, 3/4 | 피아노 → 하프·리코더 | 하프 왈츠 | 가을 |
| `snow` 눈 마을 | 64, 3/4 | 글로켄·피아노·차임 | 피아노 아르페지오, 패드, 썰매방울 | 겨울 벨 |
| `mushroom` 버섯 숲 | 72, 리디안 | 칼림바·마림바 → 실로폰 | 비브라폰, 우드블록 | 아기자기 |
| `observatory` 천문대 | 60, 리디안 | 비브라폰·글로켄 → 차임 | 피아노, 활 비브라폰 패드 | 꿈결 |
| `maze` 꽃 미로 | 74, 3/4 | 리코더 → 실로폰 | 마림바 왈츠, 우드블록 | 장난스러움 |
| `balloon` 풍선 광장 | 78, 4/4 | 오카리나 → 글로켄 | 스트럼/마림바, 트라이앵글 | 둥실둥실 |

별칭: `falls`→`mountain`, `forest`→`firefly`, `main`→`day`.

## 5. 환경음 존 (15개) — `zone()`

`sea`(파도+오션드럼), `harbor`(갈매기·배 종·밧줄 삐걱), `meadow`(새·바람·꿀벌), `forest`(잎·새·딱따구리), `night`(귀뚜라미·부엉이·개구리),
`pond`(개구리·물방울), `waterfall`, `stream`(시냇물), `wind`(잎 바람·윈드차임), `jungle`(새·벌레·이국적인 새소리), `snow`(조용한 바람·먼 썰매방울),
`desert`(따뜻한 바람·차임), `playground`(먼 옹알이), `rain`, `fire`(모닥불 베드. 캠프파이어 근처에서 쓰면 좋음)

### `scene({land})` 자동 매핑
| land 키 | 무드 | 존 (밤에는 meadow/forest/wind/jungle/desert → night) |
|---|---|---|
| (없음/0/`main`) | day (밤: night, 비: rain) | sea, meadow |
| `playground` (=1) | playground (밤: night) | sea, playground |
| `falls` (=2) | mountain | waterfall, forest |
| `harbor` | harbor | sea, harbor |
| `firefly` | firefly | forest, stream |
| `sunflower` | sunflower (밤: night) | meadow, wind |
| `lotus` | lotus | pond |
| `bamboo` | bamboo | wind, stream |
| `oasis` | oasis | desert, stream |
| `jungle` | jungle | jungle |
| `maple` | maple | wind, stream |
| `snow` | snow | snow |
| `mushroom` | mushroom | forest, pond |
| `observatory` | observatory | wind |
| `maze` | maze (밤: night) | meadow |
| `balloon` | balloon (밤: night) | meadow, playground |

`night:true`일 때 night 무드로 바뀌지 않는 섬은 같은 무드의 밤 편곡을 씁니다. `rain:true`이면 rain 존을 더하고, 본섬에서는 rain 무드를 씁니다. `festival:true`이면 festival 무드를 씁니다.

## 6. 이벤트 (44개) — `play(name)`

| 이벤트 | 소리 | 언제 / 기존 코드 |
|---|---|---|
| `ui_tap` | 작은 우드블록 | 일반 버튼, 주민 선택 (`play('pick')`) |
| `ui_tab` | 마림바 한 음 | 탭 전환, 낮/밤, 옷 색 (`play('tab')`) |
| `ui_open` / `ui_close` | 칼림바 두 음 올라감/내려감 | 카드·패널·라이트박스 열고 닫기 |
| `buy` | 글로켄 두 음 + 차임 | 구매: 알, 옷, 시설 업그레이드 (`play('buy')`) |
| `build_hammer` | 나무 두드림 | 건설 단계 (`tickBuilds`의 `play('pluck')`) |
| `build_done` | 하프 올림 + 차임 | 시설 완성 |
| `levelup` | 마림바 상행 + 글로켄 | 주민/시설 레벨업 |
| `dew_collect` | 물방울 + 칼림바(연속이면 음이 올라감) | 이슬 방울 탭 (`play('catch')`) |
| `coin_rain` | 윈드차임 + 글로켄 | 큰 보상, 미션 보상, 오프라인 수익 |
| `hatch` | 톡톡 + 칼림바 아르페지오 | 부화 |
| `molt` | 활 비브라폰 + 하프 글리산도 | 탈피 |
| `photo` | 부드러운 셔터 + 글로켄 | 사진 (`play('shot')`) |
| `door` | 나무 노크 + 핸드벨 | 카페/도서관/유치원 입장 |
| `eat` / `drink` | 냠냠 / 꼴깍 | 먹이, 피크닉 / 카페 |
| `splash` | 오션드럼 물결 + 물방울 | 낚시찌, 온천 입수 |
| `reel` | 래칫 | 물고기 낚음 |
| `kick` | 프레임드럼 쿵 | 축구공 |
| `swing_creak` | 바람 + 귀로 아주 살짝 | 그네 왕복 |
| `slide_whoosh` | 휙 + 하프 하행 | 미끄럼틀 |
| `boing` | 통 | 트램펄린 |
| `merry_go` | 글로켄 오르골 (좌→우) | 뱅뱅이 |
| `sand_dig` | 셰이커 | 모래놀이 |
| `page_turn` | 종이 바스락 | 책 |
| `snore` / `yawn` / `giggle` / `cheer` | 옹알이 계열 | 낮잠 / 하품 / 장난 / 골·환호 |
| `sparkle` | 글로켄 반짝 + 차임 | 옷 입기, 도감 새 종 |
| `fire_crackle` / `water_pour` / `spa_bubble` | 타닥 / 물 붓기 / 보글 | 캠프파이어 / 꽃밭 / 온천 (반복) |
| `firework` | 휘익~퐁 + 글로켄 + 윈드차임 | 축제, 큰 이정표 |
| `error` | 마림바 "음~" 두 음 | 이슬 부족, 비활성 버튼 (`play('no')`) |
| **`letter`** | 핸드벨 + 종이 + 칼림바 | 편지/우편 도착 |
| **`stamp`** | 프레임드럼 "쿵" + 차임 | 출석(일일) 도장 |
| **`pet`** | 그르릉 같은 짹 + 글로켄 반짝 | 주민 쓰다듬기 |
| **`wish_done`** | 차임 아르페지오 + 윈드차임 | 소원/의뢰 완료 |
| **`visitor`** | 멀리서 배 고동 + 갈매기 | 방문객(배) 도착 |
| **`tree_grow`** | 잎 바스락 + 칼림바 상행 | 나무·식물 자람 |
| **`land_open`** | 패드 + 하프 글리산도 + 차임 + 윈드차임 | 새 섬 열림 (`a=='land'`) |
| **`map_open`** | 종이 펼침 + 마림바 | 지도 열기 |
| **`weather_rain_start`** | 바스락 + 첫 빗방울 + 비브라폰 하행 | 비 시작 (`scene({rain:true})`와 함께) |

`voice(kind, m.stage, {x,z})`는 `emote()` 때 씁니다: ♥, 레벨업, 골 → happy / ? → curious / 낮잠 → sleepy / 놀람 → surprised / 장화 낚임 → sad / 장난 → laugh.

## 7. 통합 가이드 (v1과 같음 + 추가분)

1. `<script src="audio/sound.js"></script>`를 three.js 스크립트들 뒤에 넣습니다. 샘플 경로는 스크립트 위치를 기준으로 자동 계산됩니다(`audio/smp/`).
2. 기존 `play(k)`를 매핑 버전으로 바꿉니다:
   ```js
   const SFXMAP={catch:'dew_collect',feed:'eat',buy:'buy',hatch:'hatch',molt:'molt',tab:'ui_tab',pick:'ui_tap',no:'error',fun:'giggle',shot:'photo',pluck:'build_hammer'};
   function play(k,v=.55,pos){if(!sfxOn||!window.SND)return;SND.play(SFXMAP[k]||k,Object.assign({vol:v/.55},pos||{}))}
   ```
3. `snd`/`bgm` 버튼은 `SND.init(); SND.ambient(snd)` / `SND.init(); SND.music(bgm)`로 바꿉니다. 옛 `bgmBar/startWaves/bird/chirp`는 지웁니다.
4. `tick()`에서 매 프레임 `SND.listener(T.x,T.z,Math.atan2(camera.position.x-T.x,camera.position.z-T.z),camera.position.distanceTo(T))`를 부르고,
   1초마다 `SND.scene({night:dk<.5, land:<현재 섬 키>, rain:isRaining, festival:festUntil>Date.now()})`를 부릅니다.
5. 새 이벤트를 각 기능에 연결합니다: 편지 → `letter`, 출석 도장 → `stamp`, 쓰다듬기 → `pet`(+ `voice('happy',m.stage)`), 소원 완료 → `wish_done`,
   방문 배 → `visitor`, 나무 성장 → `tree_grow`, 섬 열림 → `land_open`, 지도 → `map_open`, 비 시작 → `weather_rain_start`.
   의미를 바로잡을 곳: 시설 완성 → `build_done`, 레벨업 → `levelup`, 미션 보상 → `coin_rain`.
6. 활동 소리는 v1과 같이 `idlePose`/활동 switch에서 확률로 냅니다(예: `if(Math.random()<dt*.6)SND.play('fire_crackle',{x,z})`).
   캠프파이어 근처라면 존 `fire`를 더해도 좋습니다.
7. (선택) 로딩 화면이 있으면 `SND.preload()`를 불러 샘플 2.2 MB를 미리 받아 둡니다. 안 불러도 무드가 바뀔 때마다 필요한 악기만 불러옵니다.

## 8. 검증 (headless Chromium, OfflineAudioContext)

- `demo.html`: 콘솔 오류/경고 0건, 실패한 요청 0건. 샘플 109개 모두 로드했고, 모든 버튼, 무드 19개, 존 15개, 장면 전환(항구/눈/오아시스/본섬, 밤 반딧불)을 확인했습니다.
- 샘플 차단 테스트: 모든 `smp/` 요청을 막아도 페이지 예외 0건. 효과음 44개가 모두 재생되고 음악·환경음도 합성 폴백으로 무음이 아닙니다.
- 레벨(모든 버스 1.0, 단기 RMS = 가장 큰 300ms 구간):
  - 효과음 peak 0.15–0.62, 클리핑 0, 무음 0. 목표: UI 약 -26 dB, 보상 약 -20 dB, 행동 약 -25 dB, 알림 -19 ~ -23 dB.
  - 음악 19개 -18.5 ~ -14 dB, peak 0.42 ~ 0.64.
  - 환경음 -31.5 ~ -21.5 dB. 바다/폭포/비는 크고, 숲·바람·눈은 작습니다.
  - 목소리 -28 ~ -19 dB.
- 다시 검사하려면 콘솔에서 `await SND._renderAll()`을 실행하세요. 방법은 `.claude/skills/game-sound/SKILL.md`에 있습니다.
