# game-progress (director log)

## Intent & constraints
- 아이(10살)가 실제로 키우기 어려운 사마귀를 게임에서 키운다. 펭귄의 섬과 비슷한 방치형 키우기 시스템을 쓰되, 외형은 모두 독창적으로 만든다.
- 그림체: 귀여운 툰 셰이딩 + 외곽선, 파스텔. 단일 파일 index.html (three.js 0.147 UMD, CDN). 아티팩트와 GitHub에 함께 배포.
- 외부 생성 API 키: TRIPO/GEMINI/ELEVENLABS 모두 없음(MISSING). 그래서 3D는 Blender 스크립트, 소리는 Web Audio 합성으로 직접 만든다.
- 정해진 수준: 사용자가 "고퀄리티", "디테일"을 요청 → 프리미엄 기준(점수표 평균 2.3 이상).

## Team (lead + 2 workers, file ownership)
- lead: index.html, tools/mantis_gen.py, docs/DESIGN.md, docs/STORY.md, 통합, 검증
- sound worker: audio/, sfx/ 새 파일, docs/SOUND.md, .claude/skills/game-sound
- asset worker: models/fac_*.json, assets-src/, docs/ASSETS.md, docs/assets/, .claude/skills/game-structures

## Done
- Blender 종별 사마귀 16종(세계 8종 추가, 비율 매개변수 생성기), 그래픽 개선, 유리 UI, 시설 짓기 연출, 땅 경계 셰이더
- 글씨: Jua/Gowun Dodum/Gaegu, keep-all, 편지는 줄 공책
- 땅 15개(새 테마 섬 13개), 세계 지도(M), 넓은 바다, 카메라 이동·WASD 산책, 느린 힐링 속도
- 해안 바위·바다 기둥·물고기 그림자·먼 안개·새 떼, 일하는 사마귀(광부·정원사·낚시꾼·짐꾼 등)
- 이야기 15장, 이슬나무, 우편함과 무당벌레 우체부, 땅 편지, 출석, 날씨, 손님과 도장, 소원과 하트, 숨은 물건 찾기, 자리 비운 동안 요약
- 주민 집어서 옮기기(물·잠긴 땅이면 스스로 돌아감)
- 소리 v2(audio/sound.js, VCSL 악기 샘플), 시설 모델 5종(문 열림)
- 문서: docs/DESIGN.md, docs/STORY.md, docs/SOUND.md, docs/ASSETS.md

## Pending / next
- 실제 녹음 환경음: kenney.nl, freesound 등 접속이 네트워크 정책으로 막혀 있어 합성 환경음 사용 중
- 시설 장애물 미세 조정(유치원, 온천)

## Known defects
- (해결) 초록 3종 구별: 왕=크고 길쭉·연갈색 날개, 항라=작고 연두노랑·큰 눈무늬, 넓적배=에메랄드·넓은 배·흰 날개점
