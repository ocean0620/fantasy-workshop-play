# 판타지공방 (Fantasy Forge: Legends) — 웹 테스트 빌드 (QA용)

개발 중인 게임의 **테스트용 웹 빌드와 QA 자료만** 담은 공개 저장소입니다. 게임 소스·기획서·원본 그림은 들어 있지 않습니다.

- 게임: https://ocean0620.github.io/fantasy-workshop-play/index.html
- QA 안내(조작법·저장 데이터 주소·자동 점검 결과·스크린샷·마왕 결전 자동 플레이 영상): https://ocean0620.github.io/fantasy-workshop-play/qa.html

## 테스트 저장 데이터
| 이름 | 상태 | 주소 |
|---|---|---|
| `start` | 시작 직후 (튜토리얼 전) | https://ocean0620.github.io/fantasy-workshop-play/index.html?save=start |
| `ch2` | 2챕터 시작 | https://ocean0620.github.io/fantasy-workshop-play/index.html?save=ch2 |
| `ch3` | 3챕터 시작 | https://ocean0620.github.io/fantasy-workshop-play/index.html?save=ch3 |
| `ch4` | 4챕터 시작 | https://ocean0620.github.io/fantasy-workshop-play/index.html?save=ch4 |
| `ch5` | 5챕터 시작 | https://ocean0620.github.io/fantasy-workshop-play/index.html?save=ch5 |
| `ch5_king` | 마왕 직전 (전설의 검 장착) | https://ocean0620.github.io/fantasy-workshop-play/index.html?save=ch5_king |

`&continue=1` 을 붙이면 그 테스트 저장에서 이어 하기, `&qa=0` 은 QA 상태 줄 숨기기.

## 조작
- **마우스 왼쪽 클릭**: 시설·메뉴·버튼·가방 칸 선택 (공방 그림의 가구를 누르면 그 메뉴가 열림)
- **W A S D / 방향키**: 던전에서 캐릭터 이동
- **Space**: 회피 (짧게 굴러 피함)
- **Q**: 회전베기 (주변 적 모두 공격, 재사용 대기 있음)
- **Shift (누르고 있기)**: 막기 (방패)
- **공격·채집**: 가까이 가면 자동
- **Enter / Space**: 던전 결과 화면에서 공방으로 돌아가기
- **화면 아래 '자동 전투'**: 깬 지역에서 자동으로 싸움 (x1/x2 배속)
- **'닫기 ×' 버튼**: 열린 메뉴 창 닫기


## 안드로이드 시험판 APK
- https://ocean0620.github.io/fantasy-workshop-play/apk/fantasy_forge_test.apk (70MB, 버전 0.9s-test3 (코드 3), 패키지 com.fantasyforge.legends, arm64·armv7, 2026-12-11 — 튜토리얼 12단계·퀘스트 창·새 분위기·자동 전투 수정)
  - SHA-256: `d9c14dc0097348c2e24da57176bf8954fdcba21ffd79f868413949521761fefc`
- 시험용 디버그 서명(스토어 출시판 아님). 안드로이드 기기·에뮬레이터에 설치(adb install). 가로 화면, 터치 조작(왼쪽 끌기 = 이동, 오른쪽 버튼 = 회피·막기·회전베기).

## 라이선스
- 글꼴: Noto Sans KR (SIL Open Font License 1.1) — `site/licenses/OFL.txt`
- 게임 그림·코드: 모든 권리 보유(테스트 목적 공개)
