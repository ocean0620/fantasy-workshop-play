// 웹 QA 자동 점검 (26장). 브라우저(Playwright Chromium)로 실제 웹 게임을 열어 마우스·키보드로 조작하고,
// 페이지가 받는 상태(window.fwState)로 결과를 확인하며 화면을 찍는다.
// 사용: node qa_run.js <게임 주소(…/index.html)> <결과 폴더>
//  환경 변수 QA_ONLY=tutorial,touch … 이면 그 묶음만 (개발용). GitHub Actions 에서도 같은 파일을 쓴다 (33장).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.argv[2] || 'http://localhost:8765/index.html';
const OUT = process.argv[3] || 'qa_out';
fs.mkdirSync(path.join(OUT, 'shots'), { recursive: true });
const results = [];
const consoleLog = [];
let shotN = 0;
let page = null;
let section = '';          // 지금 묶음 (보고서의 재현 조건)
const steps = [];          // 최근 조작 (재현 조건)
const pending = [];        // 실패 순간 캡처 (끝에 기다림)
const ONLY = (process.env.QA_ONLY || '').split(',').filter(x => x);
const want = name => ONLY.length === 0 || ONLY.includes(name);
const t0 = Date.now();

function note(what) { steps.push(what); if (steps.length > 8) steps.shift(); }

function check(name, ok, detail) {
  const r = { name, ok: !!ok, detail: detail === undefined ? '' : String(detail), section,
    url: page ? page.url().replace(/^.*\/index\.html/, 'index.html') : '', t: Math.round((Date.now() - t0) / 1000) };
  if (!ok) {
    // 실패하면 그 순간 화면 + 직전 조작 순서를 남긴다 (33장)
    r.repro = steps.slice();
    if (page) {
      r.shot = `fail_${String(results.length + 1).padStart(2, '0')}.png`;
      pending.push(page.screenshot({ path: path.join(OUT, 'shots', r.shot) }).catch(() => {}));
    }
  }
  results.push(r);
  console.log((ok ? 'PASS ' : 'FAIL ') + name + (detail !== undefined ? '  — ' + detail : ''));
}

// 공방 화면 좌표 (1280x720 기준). 시설 = 그림 위 누르는 곳 가운데
const SPOT = { door: [135, 263], books: [297, 246], board: [425, 219], desk: [588, 317], furnace: [940, 220],
  shelf: [1008, 430], bench: [695, 469], crates: [1183, 396], mail: [62, 350] };
const MENU = { '제작': [288, 665], '판매': [464, 665], '던전': [640, 665], '연구': [816, 665], '도감': [992, 665] };
const CLOSE = [1080, 96];

async function main() {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  // QA_TOUCH=1 : 마우스 대신 휴대폰처럼 손가락 터치(tap)로 누른다
  const TOUCH = process.env.QA_TOUCH === '1';
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 }, hasTouch: TOUCH });
  page = await ctx.newPage();
  page.on('console', m => { const t = m.text(); if (!/GL Driver|GPU stall/.test(t)) consoleLog.push(`[${m.type()}] ${t}`); });
  page.on('pageerror', e => consoleLog.push('[pageerror] ' + e.message));

  const state = () => page.evaluate(() => window.fwState || null);
  async function shot(name) {
    const f = `${String(++shotN).padStart(2, '0')}_${name}.png`;
    await page.screenshot({ path: path.join(OUT, 'shots', f) });
    return f;
  }
  async function skipStory(tag) {
    let n = 0;
    for (let i = 0; i < 60; i++) {
      const s = await state();
      if (!s || !s.story) break;
      if (n === 0 && tag) await shot(tag + '_story');
      await press(1000, 593); await page.waitForTimeout(450); n++;
    }
    return n;
  }
  async function open(q, tag) {
    note('주소 열기 ' + q);
    await page.goto(BASE + q);
    for (let i = 0; i < 90; i++) {
      const s = await state();
      if (s && s.screen && s.screen !== '?') {
        await page.waitForTimeout(1500);
        const n = await skipStory(tag);
        if (n) check(`[${tag || q}] 이야기 장면 ${n}줄 넘김`, true, s.story);
        return await state();
      }
      await page.waitForTimeout(1000);
    }
    return null;
  }
  async function waitFor(fn, sec) {
    for (let i = 0; i < sec * 2; i++) { const s = await state(); if (s && fn(s)) return s; await page.waitForTimeout(500); }
    return await state();
  }
  const press = (x, y) => TOUCH ? page.touchscreen.tap(x, y) : page.mouse.click(x, y);
  // 손가락 누르고 있기: 터치 모드면 진짜 터치 신호(CDP), 아니면 마우스
  const cdp = TOUCH ? await ctx.newCDPSession(page) : null;
  const touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y, id: 1 }] });
  const fingerDown = async (x, y) => TOUCH ? touch('touchStart', x, y) : (await page.mouse.move(x, y), page.mouse.down());
  const fingerMove = async (x, y) => TOUCH ? touch('touchMove', x, y) : page.mouse.move(x, y, { steps: 5 });
  const fingerUp = async () => TOUCH ? touch('touchEnd', 0, 0) : page.mouse.up();
  const click = async (xy, wait = 900) => { note(`${TOUCH ? '터치' : '누름'} (${xy[0]}, ${xy[1]})`); await press(xy[0], xy[1]); await page.waitForTimeout(wait); };
  const hold = async (key, ms) => { note(`키 ${key} ${ms}ms`); await page.keyboard.down(key); await page.waitForTimeout(ms); await page.keyboard.up(key); };

  // ---- 0. 로딩 시간 ----
  section = '로딩';
  {
    const t = Date.now();
    const s0 = await open('?save=ch2');
    const sec = Math.round((Date.now() - t) / 100) / 10;
    check('[로딩] 첫 화면까지 걸린 시간 (60초 안)', s0 && s0.screen === '공방' && sec < 60, `${sec}초`);
  }
  if (want('tutorial')) await runTutorial();
  if (want('touch')) await runTouch();
  if (ONLY.length && !want('main')) return finish();
  section = '저장 데이터·공방';

  // ---- 1. 각 저장 데이터로 바로 시작 ----
  const saves = { start: 1, ch2: 2, ch3: 3, ch4: 4, ch5: 5, ch5_king: 5 };
  for (const [name, ch] of Object.entries(saves)) {
    const s = await open(`?save=${name}`, name);
    check(`[${name}] 주소로 바로 시작`, s && s.screen === '공방', s && s.screen);
    check(`[${name}] ${ch}챕터 상태`, s && s.chapter === ch, s && s.chapter);
    check(`[${name}] 자기 저장 칸 사용`, s && s.save_slot.endsWith('saves_test_' + name), s && s.save_slot);
    if (name !== 'start') await shot(`${name}_home`);
    if (name === 'start') {
      await shot('start_home');
      for (let i = 0; i < 3; i++) await click([873, 338], 700);   // 모루 말풍선 '다음'
      await shot('start_tutorial');
      continue;
    }
    await click(SPOT.crates, 1200);
    const b = await state();
    check(`[${name}] 창고 누르면 가방`, b && b.menu === '제작' && b.tab === '가방', b && `${b.menu}>${b.tab}`);
    await shot(`${name}_bag`);
    await click(CLOSE);
  }

  // ---- 2. 3챕터: 시설 이동·가방 상세·제작·판매 ----
  section = '3챕터 공방';
  let s = await open('?save=ch3');
  const visits = [['bench', '제작', '제작'], ['board', '판매', '의뢰'], ['books', '도감', null], ['door', '던전', null], ['desk', '연구', null], ['shelf', '판매', '진열대']];
  for (const [spot, menu, tab] of visits) {
    await click(SPOT[spot], 1200);
    const v = await state();
    check(`[ch3] 시설 '${spot}' → ${menu}${tab ? ' > ' + tab : ''}`, v && v.menu === menu && (!tab || v.tab === tab), v && `${v.menu}>${v.tab}`);
    await shot(`ch3_spot_${spot}`);
    await click(CLOSE);
    const c = await state();
    check(`[ch3] 닫기 버튼`, c && c.menu === '', c && c.menu);
  }
  await click(SPOT.crates, 1200);
  await click([267, 236], 800);   // 가방 둘째 칸 (장비)
  await shot('ch3_bag_item_detail');
  await click([197, 503], 800);   // 재료 첫 칸
  await shot('ch3_bag_material_detail');
  await click(CLOSE);
  for (const m of ['제작', '판매', '연구', '도감']) {
    await click(MENU[m], 1200);
    const v = await state();
    check(`[ch3] 아래 메뉴 '${m}'`, v && v.menu === m, v && v.menu);
    await shot(`ch3_menu_${m}`);
    await click(CLOSE);
  }

  // ---- 3. 던전: 입장·이동·회피·회전베기·전투·재료·저장 ----
  section = '던전 (키보드)';
  const before = await state();
  await click(MENU['던전'], 1200);
  await shot('ch3_dungeon_prepare');
  await click([640, 533], 2500);  // 입장 (v1.9k 배치)
  let d = await waitFor(x => x.screen === '던전', 15);
  check('[던전] 입장 버튼 → 던전 화면', d && d.screen === '던전', d && d.screen);
  await shot('dungeon_enter');
  const hp0 = d.hp;
  const pos = async () => d = await state();
  // 키보드 입력 (캔버스에 포커스)
  await page.mouse.click(640, 400);
  await hold('d', 1200); await hold('ArrowDown', 500); await hold('ArrowRight', 800); await hold('w', 400); await hold('a', 300); await hold('ArrowUp', 300);
  await shot('dungeon_move');
  await page.keyboard.press('Space'); await page.waitForTimeout(200); await shot('dungeon_dodge');
  await page.keyboard.press('q'); await page.waitForTimeout(250); await shot('dungeon_spin');
  // 가장 가까운 몬스터 쪽으로 키보드로 다가가 싸우기 (v1.9t 34장: 공격은 J 를 누르고 있기, 가끔 Q 회전베기)
  await page.keyboard.down('j');
  for (let i = 0; i < 80; i++) {
    await pos();
    if (d.screen !== '던전' || d.finished || d.defeated >= 2) break;
    if (d.event) { await page.keyboard.up('j'); await click([727, 325], 400); await page.keyboard.down('j'); continue; }  // 사건 선택창 → '지나간다'
    // 몬스터가 없는 방이면 오른쪽 '다음 방' 문으로
    const tx = d.monsters_left > 0 && d.near_x !== undefined ? d.near_x : 1225;
    const ty = d.monsters_left > 0 && d.near_y !== undefined ? d.near_y : 390;
    const dx = tx - d.x, dy = ty - d.y;
    const keys = [];
    if (Math.abs(dx) > 30) keys.push(dx > 0 ? 'ArrowRight' : 'ArrowLeft');
    if (Math.abs(dy) > 30) keys.push(dy > 0 ? 's' : 'w');
    for (const k of keys) await page.keyboard.down(k);
    await page.waitForTimeout(keys.length ? 450 : 700);
    for (const k of keys) await page.keyboard.up(k);
    if (i % 5 === 4) await page.keyboard.press('q');
  }
  await page.keyboard.up('j');
  await pos();
  await shot('dungeon_fight');
  check('[던전] 몬스터 처치 (수동 조작)', d.defeated > 0, `처치 ${d.defeated}`);
  check('[던전] 피격 (체력 변화)', d.hp < hp0 || d.hp < d.hp_max, `체력 ${hp0} → ${d.hp}/${d.hp_max}`);
  // 자동 전투로 끝까지 (전투 진행·재료 획득 확인)
  // '자동 전투' 버튼 (v1.9t 자리 옮김). 터치 기기는 큰 전투 버튼 배치라 자리가 다르다
  await click(TOUCH ? [775, 689] : [535, 701], 500);
  d = await waitFor(x => x.screen !== '던전' || x.finished !== '', 240);
  await shot('dungeon_result');
  check('[던전] 탐험 끝 (자동 전투)', d && (d.finished !== '' || d.screen !== '던전'), d && (d.finished || d.screen));
  check('[던전] 재료 획득', d && d.loot > 0, d && `얻은 재료 ${d.loot}`);
  await page.keyboard.press('Enter');
  const after = await waitFor(x => x.screen === '공방', 20);
  check('[던전] Enter → 공방으로 돌아옴', after && after.screen === '공방', after && after.screen);
  check('[저장] 재료가 늘어 저장됨', after && after.materials > before.materials && /저장/.test(after.saved), after && `재료 ${before.materials} → ${after.materials} · ${after.saved}`);
  await shot('back_to_workshop');

  // ---- 4. 저장·불러오기·칸 분리 ----
  section = '저장';
  // 웹은 저장 파일을 브라우저 저장소(IndexedDB)에 한 박자 늦게 옮긴다. 바로 새로 고치면 마지막 저장이 빠질 수 있어
  // (v1.9s QA에서 발견, 휴대폰 앱은 해당 없음) 사람이 창을 닫는 정도의 시간인 2초를 기다린다.
  await page.waitForTimeout(2000);
  const other = await open('?save=ch2');
  check('[저장] 다른 테스트 저장은 영향 없음', other && other.chapter === 2, other && other.chapter);
  const cont = await open('?save=ch3&continue=1');
  check('[저장] 새로 고침 후 이어 하기(continue=1)', cont && cont.materials === after.materials, cont && `재료 ${cont.materials} (기대 ${after.materials})`);
  const fresh = await open('?save=ch3');
  check('[저장] ?save=ch3 은 처음 상태로 다시', fresh && fresh.materials === before.materials, fresh && `재료 ${fresh.materials} (기대 ${before.materials})`);

  // ---- 5. 마왕 직전: 전설의 검 상세 + 던전 화면 ----
  section = '마왕 직전';
  await open('?save=ch5_king');
  await click(SPOT.crates, 1200);
  await click([267, 236], 900);
  await shot('ch5_king_legend_sword');
  await click(CLOSE);
  await click(MENU['던전'], 1200);
  await shot('ch5_king_dungeon_prepare');

  // ---- 6. 글꼴·화면 크기 ----
  section = '화면·오류';
  const size = await page.evaluate(() => { const c = document.getElementById('canvas'); return [c.width, c.height]; });
  check('[화면] 캔버스 크기', size[0] >= 1280 && size[1] >= 720, size.join('x'));
  const errs = consoleLog.filter(l => /pageerror|SCRIPT ERROR|\[error\]/.test(l));
  check('[오류] 브라우저 오류 없음', errs.length === 0, errs.slice(0, 3).join(' | '));

  return finish();

  async function finish() {
    await Promise.all(pending);
    await browser.close();
    writeResults();
  }

  // ---- 7. 튜토리얼: 새 게임 → 손가락이 가리키는 곳을 그대로 눌러 끝까지 (던전은 qa_bot 이 싸움) ----
  async function runTutorial() {
    section = '튜토리얼';
    let s = await open('?save=start&qa_bot=1', 'tutorial');
    check('[튜토리얼] 새 게임 시작', s && s.tut_step === 'intro', s && s.tut_step);
    const seen = [];
    let last = '', same = 0;
    for (let i = 0; i < 260; i++) {
      s = await state();
      if (!s) { await page.waitForTimeout(1000); continue; }
      if (s.screen === '던전') {
        if (s.event) { await click([727, 325], 500); continue; }
        if (s.finished) { note('Enter (던전 결과)'); await page.keyboard.press('Enter'); await page.waitForTimeout(2500); continue; }
        await page.waitForTimeout(1500); continue;
      }
      if (s.story) { await skipStory('tutorial_' + (s.tut_step || 'end')); continue; }
      const step = s.tut_step;
      if (step !== last) {
        if (last !== '') seen.push(last);
        last = step; same = 0;
        await shot('tut_' + (step || 'done'));
      }
      if (!step) {
        if (s.tut_next_x !== undefined) { await click([s.tut_next_x, s.tut_next_y], 800); continue; }  // 마지막 축하 '확인'
        break;
      }
      same++;
      if (s.tut_next_x !== undefined) { await click([s.tut_next_x, s.tut_next_y], 700); continue; }
      if (s.tut_x !== undefined) {
        if (s.tut_option) {
          // 고르기 목록(무기·보조재): 눌러 열고 → 가진 개수가 1개 이상인 항목을 누른다 (안 되면 다음 것)
          if (!s.tut_popup) { await click([s.tut_click_x, s.tut_click_y], 1000); continue; }
          const have = s.tut_popup.filter(it => { const m = /\((\d+)개\)/.exec(it.t); return m ? +m[1] > 0 : !/없음/.test(it.t); });
          const pick = have.length ? have[same % have.length] : s.tut_popup[s.tut_popup.length - 1];
          note(`목록에서 '${pick.t}' 고름`);
          await click([pick.x, pick.y], 900);
          continue;
        }
        await click(s.tut_click_x !== undefined ? [s.tut_click_x, s.tut_click_y] : [s.tut_x, s.tut_y], 900);
        continue;
      }
      await page.waitForTimeout(1500);   // 제작·모험 기다림 (손가락 없음)
    }
    s = await state();
    if (last) seen.push(last);
    check('[튜토리얼] 12단계 끝까지', s && s.tut_step === '' && seen.includes('quests'), `지난 단계: ${seen.join(' → ')} / 지금 ${s ? (s.tut_step || "끝") : "?"}`);
    await shot('tutorial_end');
    // 튜토리얼이 끝나면 바로 아르베 가이드 의뢰 + 모루 안내 (35장 v1.9v)
    for (let i = 0; i < 6 && s && s.guide === ''; i++) { await page.waitForTimeout(1000); s = await state(); }
    check('[튜토리얼] 끝나자마자 가이드 의뢰 + 모루 안내', s && s.guide === 'open', s && `가이드 단계 ${s.guide || '없음'}`);
    await shot('guide_start');
  }

  // ---- 8. 휴대폰 흉내: ?touch=1 → 조이스틱 끌기·공격·회피 버튼 (마우스 = 손가락) ----
  async function runTouch() {
    section = '휴대폰 조작';
    await open('?save=ch2&touch=1', 'touch');
    await click(MENU['던전'], 1200);
    await click([640, 533], 2500);
    let d = await waitFor(x => x.screen === '던전', 15);
    check('[휴대폰] 던전 입장', d && d.screen === '던전', d && d.screen);
    check('[휴대폰] 터치 조작 켜짐 + 직접 공격', d && d.touch && d.manual, d && `touch ${d.touch} · 직접 ${d.manual}`);
    const x0 = d.x;
    note('조이스틱 끌기 (200,520)→(275,520)');
    await fingerDown(200, 520); for (const x of [215, 230, 245, 260, 275]) await fingerMove(x, 520);
    await page.waitForTimeout(1200);
    await shot('touch_stick');
    await fingerUp();
    d = await state();
    check('[휴대폰] 조이스틱으로 오른쪽 이동', d && d.x > x0 + 40, d && `x ${x0} → ${d.x}`);
    note('공격 버튼 누르기 (1190,632)');
    await fingerDown(1190, 632); await page.waitForTimeout(250);
    await shot('touch_attack');
    await fingerUp();
    d = await state();
    check('[휴대폰] 공격 버튼 → 칼 휘두름', d && d.combo > 0, d && `연속 베기 ${d.combo}`);
    await click([1025, 649], 300);   // 회피
    await shot('touch_dodge');
    d = await state();
    check('[휴대폰] 회피 후에도 던전 정상', d && d.screen === '던전' && !d.finished, d && (d.finished || d.screen));
  }
}
// 결과 파일 쓰기. 실패가 하나라도 있으면 종료 코드 1 (GitHub Actions 가 '실패'로 표시)
function writeResults() {
  const pass = results.filter(r => r.ok).length;
  fs.writeFileSync(path.join(OUT, 'qa_results.json'), JSON.stringify({ base: BASE, at: new Date().toISOString(), pass, total: results.length,
    seconds: Math.round((Date.now() - t0) / 1000), results }, null, 2));
  fs.writeFileSync(path.join(OUT, 'console.log'), consoleLog.join('\n'));
  console.log(`\n결과: ${results.length}개 중 ${pass}개 통과`);
  process.exitCode = pass === results.length && results.length > 0 ? 0 : 1;
}

// 점검 도중 멈춰도(브라우저 오류 등) 거기까지의 결과와 멈춘 이유를 남긴다
main().catch(e => {
  console.error(e);
  check('[점검기] 자동 QA 가 끝까지 돌았음', false, String(e && e.message || e).slice(0, 300));
  try { writeResults(); } catch (_) {}
  process.exit(1);
});
