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
- Blender 종별 사마귀 8종, 그래픽 개선(외곽선·하늘·물·바람·소리), GitHub 저장소
- 유리 UI, 시설 짓기 연출(기초→기둥→지붕), 땅 경계 셰이더

## In progress
- 세계 사마귀 8종 추가(비율 매개변수 생성기) → 16종
- 이야기(이슬 할머니, 무당벌레 우체부, 세계 항구 섬), 다시 찾게 만드는 콘텐츠(우편함, 출석, 소원·하트, 날씨, 자리 비운 동안 요약)

## Pending / next
- 일꾼 결과물 통합: audio/sound.js, models/fac_*.json(문 크기 = 사마귀 키 기준, 주민이 문으로 드나들기)
- 점수표 평가, QA 캡처, 커밋·푸시·아티팩트 재배포

## Known defects
- 초록 계열 3종(왕·항라·넓적배)은 멀리서 보면 아직 비슷함 → 무늬와 비율 대비 더 키우기
