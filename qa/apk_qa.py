#!/usr/bin/env python3
"""APK 자동 QA (33장 2단계). GitHub Actions 의 안드로이드 에뮬레이터(x86_64)에서 돈다.

사용: python3 apk_qa.py <QA 전용 APK> <결과 폴더>
하는 일: 설치 → 실행 → 첫 화면이 까맣지 않은지 → 튜토리얼 '다음' 누르기(터치가 먹는지) → 잠시 두기
        → 치명 오류(FATAL EXCEPTION·Fatal signal·ANR)·게임 스크립트 오류·앱이 살아 있는지 확인.
결과는 웹 QA 와 같은 모양(qa_results.json·shots/·console.log)이라 make_report.py 로 보고서를 만든다.
APK 안 게임 상태(금화·단계)는 읽지 못하므로 화면 사진·로그로만 판단한다 (33.4 제약 3).
필요: adb (에뮬레이터가 켜져 있어야 함), 파이썬 Pillow.
"""
import json
import os
import subprocess
import sys
import time

from PIL import Image, ImageChops, ImageStat

PKG = 'com.fantasyforge.legends'
# 실행 화면: Godot 4.7 은 GodotApp 을 밖에서 못 열게(exported=false) 하고 GodotAppLauncher(별칭)로 연다.
# 그래서 이름을 박지 않고 기기에게 '이 앱의 첫 화면'을 물어서 연다 (아래 launcher()).
ACT_FALLBACK = 'com.godot.game.GodotAppLauncher'
GAME_W, GAME_H = 1280, 720          # 게임 화면 기준 크기 (stretch keep → 가운데 맞춤)
NEXT = (878, 341)                   # 튜토리얼 첫 말풍선 '다음' 버튼 (웹 QA 와 같은 자리)

APK, OUT = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(OUT, 'shots'), exist_ok=True)
results, steps = [], []
t0 = time.time()
shot_n = 0
section = ''


def adb(*args, timeout=120, check=False) -> str:
    p = subprocess.run(['adb', *args], capture_output=True, text=True, timeout=timeout)
    if check and p.returncode != 0:
        raise RuntimeError(f"adb {' '.join(args)} → {p.stdout} {p.stderr}")
    return (p.stdout or '') + (p.stderr or '')


def check(name, ok, detail='', shot_name=None):
    r = {'name': name, 'ok': bool(ok), 'detail': str(detail), 'section': section, 'url': '', 't': round(time.time() - t0)}
    if not ok:
        r['repro'] = steps[-8:]
        r['shot'] = shot_name or shot('fail')
    results.append(r)
    print(('PASS ' if ok else 'FAIL ') + name + (f'  — {detail}' if detail != '' else ''), flush=True)


def shot(name) -> str:
    global shot_n
    shot_n += 1
    fn = f'{shot_n:02d}_{name}.png'
    try:
        data = subprocess.run(['adb', 'exec-out', 'screencap', '-p'], capture_output=True, timeout=60).stdout
    except Exception:
        return None
    with open(os.path.join(OUT, 'shots', fn), 'wb') as f:
        f.write(data)
    return fn


def img(fn) -> Image.Image:
    return Image.open(os.path.join(OUT, 'shots', fn)).convert('RGB')


def bright_share(im: Image.Image) -> float:
    """밝은 점(어둡지 않은 점)의 비율. 거의 0 이면 까만 화면."""
    g = im.convert('L').resize((160, 90))
    return sum(1 for v in g.getdata() if v > 40) / (160 * 90)


def game_area(im: Image.Image) -> Image.Image:
    """검은 띠를 뺀 게임 화면 부분 (1280x720 비율, 가운데)."""
    w, h = im.size
    sc = min(w / GAME_W, h / GAME_H)
    x0, y0 = int((w - GAME_W * sc) / 2), int((h - GAME_H * sc) / 2)
    return im.crop((x0, y0, x0 + int(GAME_W * sc), y0 + int(GAME_H * sc)))


def drawn(im: Image.Image) -> float:
    """게임 화면 부분의 밝기 흩어짐(표준편차). 한 가지 색으로 칠해진 화면(엔진이 아무것도 못 그림)은 거의 0."""
    return ImageStat.Stat(game_area(im).convert('L').resize((320, 180))).stddev[0]


def diff(a: Image.Image, b: Image.Image) -> float:
    d = ImageChops.difference(a.resize((320, 180)), b.resize((320, 180))).convert('L')
    return ImageStat.Stat(d).mean[0]


def tap_game(x, y, im: Image.Image, what=''):
    """게임 좌표(1280x720)를 기기 화면 좌표로 바꿔 누른다 (가운데 맞춤·비율 유지)."""
    w, h = im.size
    s = min(w / GAME_W, h / GAME_H)
    dx, dy = int((w - GAME_W * s) / 2 + x * s), int((h - GAME_H * s) / 2 + y * s)
    steps.append(f'누름 게임({x},{y}) → 화면({dx},{dy}) {what}'.strip())
    adb('shell', 'input', 'tap', str(dx), str(dy))


def launcher() -> str:
    out = adb('shell', 'cmd', 'package', 'resolve-activity', '--brief', '-c', 'android.intent.category.LAUNCHER', PKG).strip().splitlines()
    comp = out[-1].strip() if out else ''
    return comp if comp.startswith(PKG + '/') else f'{PKG}/{ACT_FALLBACK}'


def alive() -> bool:
    return adb('shell', 'pidof', PKG).strip() != ''


def main() -> int:
    global section
    section = '설치·실행'
    info = {k: adb('shell', 'getprop', k).strip() for k in ('ro.build.version.release', 'ro.product.cpu.abi', 'ro.product.model')}
    out = adb('install', '-r', '-g', APK, timeout=300)
    check('[APK] 설치', 'Success' in out, f"안드로이드 {info['ro.build.version.release']} · {info['ro.product.cpu.abi']} · {out.strip().splitlines()[-1] if out.strip() else ''}")
    if 'Success' not in out:
        return finish()
    # 에뮬레이터는 세로로 켜진다. 가로 고정 게임을 열면 시작 0.3초 안에 화면이 돌며 창을 다시 만들고,
    # Godot 4.7 은 그때 엔진을 다시 못 띄워 꺼진다(첫 자동 QA에서 발견, logcat 'Condition !_start_success').
    # 휴대폰을 가로로 들고 여는 것처럼, 미리 가로로 돌려 둔 뒤 연다.
    adb('shell', 'settings', 'put', 'system', 'accelerometer_rotation', '0')
    adb('shell', 'settings', 'put', 'system', 'user_rotation', '1')
    time.sleep(3)
    adb('logcat', '-c')
    # 화면 녹화(되면 좋고, 안 되면 넘어감): 최대 3분
    rec = subprocess.Popen(['adb', 'shell', 'screenrecord', '--time-limit', '180', '/sdcard/qa.mp4'],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    comp = launcher()
    steps.append(f'am start -n {comp}')
    out = adb('shell', 'am', 'start', '-W', '-n', comp, timeout=180)
    bad = [ln for ln in out.splitlines() if 'Error' in ln or 'Exception' in ln or 'Denial' in ln]
    check('[APK] 실행 명령', not bad and 'Status: ok' in out, f"{comp} · " + (' / '.join(bad[:2]) or 'Status: ok'))

    time.sleep(3)
    check('[APK] 실행 3초 뒤 앱이 살아 있음 (시작하자마자 꺼지지 않음)', alive(), adb('shell', 'pidof', PKG).strip() or '프로세스 없음')
    # 첫 화면: 3분 안에 까맣지 않은 화면이 나오는지 (에뮬레이터는 소프트웨어 그래픽이라 느림)
    # '그려짐' = 까맣지 않고(밝은 점 8% 이상) 한 가지 색이 아님(흩어짐 12 이상). 회색 한 장(Godot 빈 바탕)은 실패
    first, share, spread, last = None, 0.0, 0.0, None
    for _ in range(36):
        time.sleep(5)
        fn = shot('boot')
        share, spread = bright_share(img(fn)), drawn(img(fn))
        if share > 0.08 and spread > 12 and alive():
            first = fn
            break
        if last:
            os.remove(os.path.join(OUT, 'shots', last))
        last = fn
    check('[APK] 첫 화면에 게임이 그려짐 (까맣거나 한 색이 아님)', first is not None,
          f'밝은 점 {share:.0%} · 흩어짐 {spread:.1f} · {round(time.time() - t0)}초', None if first else last)
    check('[APK] 실행 후 앱이 살아 있음', alive(), adb('shell', 'pidof', PKG).strip() or '프로세스 없음')
    if first is None:
        return finish(rec)

    section = '조작'
    time.sleep(15)   # 첫 이야기·튜토리얼 말풍선이 뜰 때까지
    prev = shot('start')
    moved = 0.0
    for i in range(6):
        tap_game(*NEXT, img(prev), "('다음' 자리)")
        time.sleep(4)
        cur = shot(f'tap{i + 1}')
        moved = max(moved, diff(img(prev), img(cur)))
        prev = cur
    check('[APK] 화면을 누르면 반응함 (튜토리얼 다음)', moved > 3.0, f'화면 변화 최대 {moved:.1f}')
    time.sleep(20)
    shot('after_20s')
    check('[APK] 조작 뒤에도 앱이 살아 있음', alive(), adb('shell', 'pidof', PKG).strip() or '프로세스 없음')
    return finish(rec)


def finish(rec=None) -> int:
    global section
    section = '로그'
    if rec is not None:
        rec.terminate()
        time.sleep(3)
        subprocess.run(['adb', 'pull', '/sdcard/qa.mp4', os.path.join(OUT, 'qa.mp4')], capture_output=True, timeout=120)
    log = adb('logcat', '-d', '-v', 'time', timeout=120)
    with open(os.path.join(OUT, 'logcat.txt'), 'w', encoding='utf-8') as f:
        f.write(log)
    lines = log.splitlines()
    fatal = [ln for ln in lines if 'FATAL EXCEPTION' in ln or 'Fatal signal' in ln or f'ANR in {PKG}' in ln]
    godot = [ln for ln in lines if '/godot' in ln.lower() or 'godot(' in ln.lower()]
    script_err = [ln for ln in godot if 'SCRIPT ERROR' in ln or 'USER ERROR' in ln]
    engine_err = [ln for ln in lines if ' E/godot' in ln and 'ERROR:' in ln and ln not in script_err]
    check('[APK] 치명 오류 없음 (FATAL EXCEPTION·Fatal signal·ANR)', not fatal, ' / '.join(fatal[:3]) or '없음')
    check('[APK] 게임 스크립트 오류 없음 (logcat godot)', not script_err, ' / '.join(script_err[:3]) or f'godot 로그 {len(godot)}줄')
    # 엔진(그래픽 셰이더 등) 오류: 그림이 안 그려지는 원인. 오류 다음 줄(이유)까지 보여 줌
    reasons = []
    for i, ln in enumerate(lines):
        if ln in engine_err and i + 1 < len(lines) and 'godot' in lines[i + 1] and 'at:' not in lines[i + 1]:
            reasons.append(lines[i + 1].split('):', 1)[-1].strip())
    check('[APK] Godot 엔진 오류 없음 (그래픽 셰이더 등)', not engine_err,
          f'{len(engine_err)}줄 — ' + ' / '.join(sorted(set(r for r in reasons if r))[:3]) if engine_err else '없음')
    # make_report.py 가 읽는 브라우저 기록 자리에 godot 로그를 넣고, 오류 줄은 [error] 로 표시
    with open(os.path.join(OUT, 'console.log'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(('[error] ' + ln) if ln in script_err or ln in fatal or ln in engine_err else ln for ln in godot + fatal))
    gl = [ln for ln in godot if 'OpenGL API' in ln]
    if gl:
        print('그래픽:', gl[0].split('):', 1)[-1].strip())
    passed = sum(1 for r in results if r['ok'])
    with open(os.path.join(OUT, 'qa_results.json'), 'w', encoding='utf-8') as f:
        json.dump({'base': f'APK {os.path.basename(APK)}', 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'pass': passed,
                   'total': len(results), 'seconds': round(time.time() - t0), 'results': results}, f, ensure_ascii=False, indent=2)
    print(f'\n결과: {len(results)}개 중 {passed}개 통과')
    return 0 if passed == len(results) else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:  # 도중에 멈춰도 결과를 남긴다
        check('[점검기] APK QA 가 끝까지 돌았음', False, str(e)[:300])
        finish()
        sys.exit(1)
