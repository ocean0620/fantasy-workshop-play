#!/usr/bin/env python3
"""웹 QA 결과(qa_run.js 결과 폴더)로 ChatGPT·사람이 읽을 보고서를 만든다 (33장).

사용: python3 make_report.py <결과 폴더> <그 폴더의 공개 주소(…/qa/latest/)>
만드는 것 (결과 폴더 안):
  report.md    — 요약·실패 표(재현 조건·스크린샷 주소)·전체 점검 목록·콘솔 오류
  report.html  — 같은 내용을 브라우저에서 보기 좋게 (스크린샷 미리보기)
  results.json — qa_results.json 복사본 + 실행 정보(언제·어느 커밋·Actions 실행 주소)
주소는 모두 절대 주소로 써서, 보고서만 열어도 스크린샷을 바로 열 수 있게 한다.
외부 라이브러리 없이 파이썬 표준 기능만 쓴다.
"""
import html
import json
import os
import sys


def main() -> int:
    out = sys.argv[1]
    base = sys.argv[2].rstrip('/') + '/'
    with open(os.path.join(out, 'qa_results.json'), encoding='utf-8') as f:
        data = json.load(f)
    results = data.get('results', [])
    passed = sum(1 for r in results if r.get('ok'))
    failed = [r for r in results if not r.get('ok')]
    # Actions 에서 돌 때만 있는 정보 (없으면 '로컬 실행')
    run = {
        'commit': os.environ.get('GITHUB_SHA', '')[:7],
        'run_url': (f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
                    if os.environ.get('GITHUB_RUN_ID') else ''),
        'game': os.environ.get('QA_GAME_URL', data.get('base', '')),
    }
    data['run'] = run
    data['report'] = {'md': base + 'report.md', 'html': base + 'report.html', 'shots': base + 'shots/'}
    shots = sorted(os.listdir(os.path.join(out, 'shots'))) if os.path.isdir(os.path.join(out, 'shots')) else []
    for r in results:
        if r.get('shot'):
            r['shot_url'] = base + 'shots/' + r['shot']
    with open(os.path.join(out, 'results.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    console = ''
    if os.path.exists(os.path.join(out, 'console.log')):
        with open(os.path.join(out, 'console.log'), encoding='utf-8', errors='replace') as f:
            console = f.read()
    errors = [ln for ln in console.splitlines() if ln.startswith(('[error]', '[pageerror]')) or 'SCRIPT ERROR' in ln]

    verdict = '✅ 모두 통과' if not failed else f'❌ {len(failed)}개 실패'
    apk = os.environ.get('QA_KIND') == 'apk'
    title = '판타지공방 APK 자동 QA 보고서 (최신)' if apk else '판타지공방 웹 자동 QA 보고서 (최신)'
    if apk:
        how = ['- GitHub Actions 의 안드로이드 에뮬레이터(x86_64, 소프트웨어 그래픽)에 QA 전용 x86_64 APK 를 설치해 실행한 결과다. 휴대폰용 APK 와 같은 게임이고 CPU 종류만 다르다.',
               '- APK 안 게임 상태(금화·단계)는 읽을 수 없어서 화면 사진(까만 화면인지·누르면 바뀌는지)과 logcat(치명 오류·게임 스크립트 오류)으로 판단한다.',
               '- 에뮬레이터는 GPU 가 없어 느리다. 화면이 늦게 뜨거나 조작이 늦게 반영되는 것은 실제 휴대폰과 다를 수 있다.',
               f'- 전체 logcat: {base}logcat.txt' + (f' · 화면 녹화: {base}qa.mp4' if os.path.exists(os.path.join(out, 'qa.mp4')) else ''),
               '']
    else:
        how = ['- 각 점검은 실제 브라우저(Chromium)로 웹 게임을 열어 마우스·키보드로 조작한 뒤, 게임이 알려 주는 상태 줄(window.fwState)로 확인한 것이다.',
               '- 실패 항목에는 그 순간의 화면 사진과 직전 조작 순서(재현 조건)를 붙였다. 좌표는 1280x720 화면 기준.',
               '- 주소 뒤 `?save=ch2` 같은 것은 테스트 저장(그 챕터부터 시작), `&touch=1` 은 휴대폰 조작 화면, `&qa_bot=1` 은 던전을 자동으로 싸우는 점검용 모드다.',
               f'- 같은 실행의 APK(안드로이드 에뮬레이터) 보고서: {base}apk/report.md',
               '']
    md = [
        '# ' + title,
        '',
        f'- 결과: **{verdict}** — {len(results)}개 중 {passed}개 통과',
        f"- 실행 시각(UTC): {data.get('at', '')} · 걸린 시간 {data.get('seconds', '?')}초",
        f"- 점검한 게임 주소: {run['game']}",
        f"- 공개 저장소 커밋: {run['commit'] or '로컬 실행'}" + (f" · Actions 실행: {run['run_url']}" if run['run_url'] else ''),
        f"- 기계가 읽는 결과: {base}results.json · 브라우저 로그: {base}console.log · 화면 사진 폴더: {base}shots/",
        '',
        '## 읽는 법',
    ] + how
    if failed:
        md += ['## 실패한 점검', '', '| 묶음 | 점검 | 결과 | 주소 | 재현 조건(직전 조작) | 화면 |', '|---|---|---|---|---|---|']
        for r in failed:
            rep = ' → '.join(r.get('repro', [])) or '-'
            shot = f"[사진]({r['shot_url']})" if r.get('shot_url') else '-'
            md.append(f"| {r.get('section', '')} | {_cell(r['name'])} | {_cell(r.get('detail', ''))} | {base_game(run['game'], r.get('url', ''))} | {_cell(rep)} | {shot} |")
        md.append('')
    md += ['## 전체 점검 목록', '', '| | 묶음 | 점검 | 결과 | 시각(초) |', '|---|---|---|---|---|']
    for r in results:
        md.append(f"| {'✅' if r.get('ok') else '❌'} | {r.get('section', '')} | {_cell(r['name'])} | {_cell(r.get('detail', ''))} | {r.get('t', '')} |")
    md += ['', '## 화면 사진', '']
    md += [f'- {base}shots/{s}' for s in shots]
    md += ['', '## 브라우저 콘솔의 오류 줄', '']
    md += ([f'    {ln}' for ln in errors[:60]] if errors else ['(없음)'])
    md.append('')
    with open(os.path.join(out, 'report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))

    e = html.escape
    rows = ''.join(
        f"<tr class='{'ok' if r.get('ok') else 'ng'}'><td>{'✅' if r.get('ok') else '❌'}</td><td>{e(r.get('section', ''))}</td>"
        f"<td>{e(r['name'])}</td><td>{e(r.get('detail', ''))}</td><td>{r.get('t', '')}</td></tr>" for r in results)
    fails = ''.join(
        f"<div class='fail'><h3>❌ {e(r['name'])}</h3><p>{e(r.get('detail', ''))}</p>"
        f"<p>주소: <code>{e(r.get('url', ''))}</code></p><p>재현 조건: {e(' → '.join(r.get('repro', [])) or '-')}</p>"
        + (f"<a href='{e(r['shot_url'])}'><img src='{e(r['shot_url'])}'></a>" if r.get('shot_url') else '') + '</div>' for r in failed)
    gallery = ''.join(f"<a href='{e(base + 'shots/' + s)}'><figure><img src='{e(base + 'shots/' + s)}' loading='lazy'><figcaption>{e(s)}</figcaption></figure></a>" for s in shots)
    page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><style>
body{{font-family:sans-serif;background:#1d1611;color:#f1e6d2;max-width:1100px;margin:auto;padding:16px}}
a{{color:#ffb35c}} table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #5a4632;padding:4px 6px;font-size:14px;vertical-align:top}}
tr.ng{{background:#4a1f1a}} .fail{{border:2px solid #c0503a;padding:8px;margin:8px 0}} .fail img{{max-width:100%}}
figure{{display:inline-block;margin:4px;width:250px}} figure img{{width:250px}} figcaption{{font-size:12px}} .big{{font-size:22px}}
</style></head><body>
<h1>{e(title)}</h1>
<p class="big"><b>{e(verdict)}</b> — {len(results)}개 중 {passed}개 통과</p>
<p>실행 시각(UTC) {e(data.get('at', ''))} · {data.get('seconds', '?')}초 · 게임 주소 <a href="{e(run['game'])}">{e(run['game'])}</a>
{(' · <a href="' + e(run['run_url']) + '">Actions 실행 기록</a>') if run['run_url'] else ''}</p>
<p><a href="report.md">report.md</a> · <a href="results.json">results.json</a> · <a href="console.log">console.log</a>{(' · <a href="logcat.txt">logcat.txt</a>' + (' · <a href="qa.mp4">화면 녹화</a>' if os.path.exists(os.path.join(out, 'qa.mp4')) else '')) if apk else ' · <a href="apk/report.html">APK 보고서</a>'}</p>
{('<h2>실패한 점검</h2>' + fails) if failed else ''}
<h2>전체 점검 목록</h2><table><tr><th></th><th>묶음</th><th>점검</th><th>결과</th><th>초</th></tr>{rows}</table>
<h2>화면 사진</h2>{gallery}
</body></html>"""
    with open(os.path.join(out, 'report.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    print(f'보고서: {base}report.md ({passed}/{len(results)})')
    return 0


def _cell(s: str) -> str:
    return str(s).replace('|', '/').replace('\n', ' ')


def base_game(game: str, url: str) -> str:
    return (game.rsplit('/', 1)[0] + '/' + url) if url else '-'


if __name__ == '__main__':
    sys.exit(main())
