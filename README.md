# 판타지공방 (Fantasy Forge: Legends) — 웹 테스트 빌드 (QA용)

개발 중인 게임의 **테스트용 웹 빌드와 QA 자료만** 담은 공개 저장소입니다. 게임 소스·기획서·원본 그림은 들어 있지 않습니다.

- 게임: https://ocean0620.github.io/fantasy-workshop-play/index.html
- QA 안내(조작법·저장 데이터 주소·자동 점검 결과·스크린샷·마왕 결전 자동 플레이 영상): https://ocean0620.github.io/fantasy-workshop-play/qa.html
- 최신 자동 QA 보고서(푸시마다 GitHub Actions 가 실제 브라우저로 게임을 조작해 점검): https://ocean0620.github.io/fantasy-workshop-play/qa/latest/report.md · https://ocean0620.github.io/fantasy-workshop-play/qa/latest/report.html · https://ocean0620.github.io/fantasy-workshop-play/qa/latest/results.json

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
- https://ocean0620.github.io/fantasy-workshop-play/apk/fantasy_forge_before_0.9s-test3.apk (70MB, 버전 0.9v-test7 (코드 7), 패키지 com.fantasyforge.legends, arm64·armv7, 2026-12-11 — 채집은 재료 옆에서 1.5초 줍기(움직이거나 맞으면 다시), 던전 갈림길 문(오른쪽·위쪽), 크게 휘두르는 흰빛 베기·맞은 자리 빛줄기·회전베기 한 바퀴, 사장님 그림 묶음(재료 35·몬스터 13·보스 6종), 가방·창고 남색·금색 창, 아이템 고유 ID·저장 형식 2(옛 저장 자동 변환)·계정 파일 분리
(0.9v-test6) 공방 이름표·창고 상자 터치, 목록을 버튼 위에서도 손가락으로 끌기, 창 다시 열면 맨 위, 버튼 반응 빨라짐, 튜토리얼 뒤 바로 아르베 가이드 의뢰, 던전 나가기 버튼, 새 공방 그림
(0.9u-test5) 튜토리얼 멈춤 2개 고침(제작 창이 열린 채 아래 '판매' 버튼이 안 눌리던 것, 조합 맛보기에서 0개 보조재를 고르면 진행이 막히던 것). 자동 QA가 찾아냄
(0.9t-test4) 던전 직접 공격 버튼(누르면 한 번·누르고 있으면 계속), 위 띠 '공격: 직접/자동' 바꾸기, 금빛 베기·큰 피해 숫자·재료 칸·새 모루
비교용 이전 버전: fantasy_forge_before_0.9s-test3.apk (0.9s-test3, 자동 공격) — 같은 패키지라 설치하면 덮어씀)
  - SHA-256: `d9c14dc0097348c2e24da57176bf8954fdcba21ffd79f868413949521761fefc`
- https://ocean0620.github.io/fantasy-workshop-play/apk/fantasy_forge_test.apk (71MB, 버전 0.9v-test7 (코드 7), 패키지 com.fantasyforge.legends, arm64·armv7, 2026-12-11 — 채집은 재료 옆에서 1.5초 줍기(움직이거나 맞으면 다시), 던전 갈림길 문(오른쪽·위쪽), 크게 휘두르는 흰빛 베기·맞은 자리 빛줄기·회전베기 한 바퀴, 사장님 그림 묶음(재료 35·몬스터 13·보스 6종), 가방·창고 남색·금색 창, 아이템 고유 ID·저장 형식 2(옛 저장 자동 변환)·계정 파일 분리
(0.9v-test6) 공방 이름표·창고 상자 터치, 목록을 버튼 위에서도 손가락으로 끌기, 창 다시 열면 맨 위, 버튼 반응 빨라짐, 튜토리얼 뒤 바로 아르베 가이드 의뢰, 던전 나가기 버튼, 새 공방 그림
(0.9u-test5) 튜토리얼 멈춤 2개 고침(제작 창이 열린 채 아래 '판매' 버튼이 안 눌리던 것, 조합 맛보기에서 0개 보조재를 고르면 진행이 막히던 것). 자동 QA가 찾아냄
(0.9t-test4) 던전 직접 공격 버튼(누르면 한 번·누르고 있으면 계속), 위 띠 '공격: 직접/자동' 바꾸기, 금빛 베기·큰 피해 숫자·재료 칸·새 모루
비교용 이전 버전: fantasy_forge_before_0.9s-test3.apk (0.9s-test3, 자동 공격) — 같은 패키지라 설치하면 덮어씀)
  - SHA-256: `148b781bf462acb9b70fc4eb070c5e58496ef9ee8a158bc10dd92735b18d3c32`
- 시험용 디버그 서명(스토어 출시판 아님). 안드로이드 기기·에뮬레이터에 설치(adb install). 가로 화면, 터치 조작(왼쪽 끌기 = 이동, 오른쪽 버튼 = 회피·막기·회전베기).

## 라이선스
- 글꼴: Noto Sans KR (SIL Open Font License 1.1) — `site/licenses/OFL.txt`
- 게임 그림·코드: 모든 권리 보유(테스트 목적 공개)
