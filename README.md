# 사마귀 마을 (Mantis Village)

사마귀를 직접 키우고 싶은 아이를 위해 만든 PC용 3D 곤충 키우기 게임입니다.
자연 속 섬마을에서 옷을 입은 사마귀 주민들이 카페·놀이터·도서관 같은 시설에서 사람처럼 생활합니다.

## 실행

브라우저에서 바로 실행됩니다. 모델 파일을 불러오므로 로컬 웹 서버가 필요합니다.

```bash
python3 -m http.server 8000
```

그다음 http://localhost:8000 을 엽니다. three.js는 jsDelivr CDN에서 불러옵니다.

## 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 게임 전체 (three.js 0.147) |
| `models/m_*.json` | Blender로 만든 사마귀 8종 모델 (glTF, 버퍼 내장) |
| `models/kk_*`, `models/qn_*`, 그 외 | 나무·꽃·바위 등 자연 에셋 (glTF, 버퍼 내장) |
| `tex/` | 자연 에셋 텍스처 |
| `sfx/` | 효과음 |
| `tools/` | 사마귀 모델 생성·변환 스크립트 |
| `docs/species_sheet.png` | 사마귀 8종 비교 이미지 |
| `prototypes/` | 초기 버전 (2D 정원, 3D 사육장) |

## 사마귀 모델 다시 만들기

`tools/mantis_gen.py`는 Blender Python 모듈(`bpy`)로 종별 사마귀를 만들어 glTF로 내보냅니다.
각 부위(머리·가슴·배·날개·앞다리·다리)는 게임의 애니메이션 기준점에 맞춰 따로 저장됩니다.

```bash
python3 -m venv bl && bl/bin/pip install bpy==5.3.1
bl/bin/python tools/mantis_gen.py -- out            # 8종 전부
bl/bin/python tools/mantis_gen.py -- out orchid     # 한 종만
python3 tools/embed.py out models m_dark m_basic m_spot m_wide m_eye m_leaf m_orchid m_devil
```

종 키: `dark` 좀사마귀, `basic` 왕사마귀, `spot` 항라사마귀, `wide` 넓적배사마귀, `eye` 꽃사마귀, `leaf` 유령사마귀, `orchid` 난초사마귀, `devil` 악마꽃사마귀.

## 에셋 출처 (모두 CC0)

- [Kenney](https://kenney.nl) — Nature Kit, 효과음
- [KayKit](https://kaylousberg.itch.io) — Forest Nature Pack
- [Quaternius](https://quaternius.itch.io) — Stylized Nature MegaKit
- 사마귀 모델은 이 저장소의 스크립트로 직접 만들었습니다.
