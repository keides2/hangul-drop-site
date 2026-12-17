"""Playwright regression of the real game with a test-only state hook.

The hook is injected into an in-memory copy and its CSP hash is recalculated.
It is never added to the production index.html.
"""
from pathlib import Path
import base64
import hashlib
import os
import re
import shutil
from playwright.sync_api import sync_playwright

src = (Path(__file__).resolve().parents[1] / 'index.html').read_text(encoding='utf-8')
hook = """
  window.__pairTest={
    place(j,x,y){
      if(state!=='playing')throw new Error('Not playing: '+state);
      active=piece(shapes.find(shape=>shape.j===j));
      active.x=x;active.y=y;
      if(!valid(active))throw new Error('Actual piece-mask collision');
      lock();
    },
    snapshot(){
      return {state,score,lockCount,level,
        pending:[...pendingPairs.values()].map(p=>({...p})),
        credited:[...creditedJamoIds],
        active:active?{j:active.j,x:active.x,y:active.y}:null,
        ids:board.flat().filter(Boolean).map(c=>c.id),
        hint:el('word-hint').textContent};
    },
    setLevel(n){level=n;updateStats();},
    setScore(n){score=n;updateStats();},
    removePiece(id){removePieces(new Set([id]));prunePending();draw();},
    demonstrateMultiBonus(){
      announceSyllable([{ch:'갈',kind:'batchim',alreadyPaid:false,bonus:300},
                        {ch:'가',kind:'pair',bonus:100}],400);
    }
  };
"""
anchor = '  syncControls();draw();drawPreview();\n})();'
assert src.count(anchor) == 1
instrumented = src.replace(anchor, '  syncControls();draw();drawPreview();' + hook + '})();')
script = re.search(r'<script>([\s\S]*?)</script>', instrumented).group(1)
script_hash = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
instrumented, count = re.subn(
    r"script-src 'sha256-[^']+'",
    "script-src 'sha256-" + script_hash + "'",
    instrumented, count=1)
assert count == 1

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True,
        executable_path=os.getenv('CHROMIUM_EXECUTABLE') or shutil.which('chromium') or None)
    for width, height in ((390, 844), (360, 640), (844, 390)):
        page = browser.new_page(viewport={'width':width,'height':height},
                                is_mobile=True, has_touch=True)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.set_content(instrumented, wait_until='load')
        page.evaluate("""() => {
          window.securityViolations=[];
          document.addEventListener('securitypolicyviolation',
            e=>window.securityViolations.push(e.violatedDirective));
        }""")
        page.locator('#veil-button').click()
        assert '落下中' in page.locator('#piece-kind').inner_text()
        assert page.locator('#next-kind').inner_text() in ('母音','子音')
        if page.locator('#speech').get_attribute('aria-pressed') == 'true':
            page.locator('#speech').click()
        page.locator('#skip-next').click()
        assert '残り2回' in page.locator('#skip-next').inner_text()
        if width == 390:
            page.locator('#restart').click()
            page.evaluate("window.__pairTest.place('ㄷ',5,16)")
            page.evaluate("window.__pairTest.place('ㅓ',7,16)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['score'] == 100 and len(info['pending']) == 1, info
            assert 'パッチム待ち' in info['hint'] and 'あと2手' in info['hint'], info
            page.evaluate("window.__pairTest.place('ㄱ',6,19)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['state'] == 'clearing' and info['score'] == 300, info
            assert len(info['pending']) == 0
            assert page.locator('#word-title').inner_text() == '덕'
            assert 'パッチム追加' in page.locator('#word-gloss').inner_text()
            assert 'BONUS +200' in page.locator('#word-bonus').inner_text()
            page.wait_for_timeout(1200)
            page.locator('#restart').click()
            page.evaluate("window.__pairTest.place('ㄷ',5,16)")
            page.evaluate("window.__pairTest.place('ㅓ',7,16)")
            page.evaluate("window.__pairTest.place('ㄱ',0,19)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert len(info['pending']) == 1 and 'あと1手' in info['hint'], info
            page.evaluate("window.__pairTest.place('ㄱ',12,19)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['state'] == 'clearing' and len(info['pending']) == 0, info
            page.wait_for_timeout(1200)
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['state'] in ('playing','settling'), info
            assert not set(info['ids']).intersection({1,2}), info

            # Level 2: the already-paid pair was +200, so batchim is
            # +400 additional points, not a scoring error.
            page.locator('#restart').click()
            page.evaluate('window.__pairTest.setLevel(2)')
            page.evaluate("window.__pairTest.place('ㄷ',5,16)")
            page.evaluate("window.__pairTest.place('ㅓ',7,16)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['score'] == 200 and info['level'] == 2, info
            page.evaluate("window.__pairTest.place('ㄱ',6,19)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['score'] == 600 and info['state'] == 'clearing', info
            assert 'パッチム追加' in page.locator('#word-gloss').inner_text()
            assert 'LV2' in page.locator('#word-gloss').inner_text()
            assert '+400' in page.locator('#word-bonus').inner_text()
            page.wait_for_timeout(1200)

            # Multiple independent syllables in one scoring pass display
            # the aggregated bonus instead of attributing it to one word.
            page.locator('#restart').click()
            page.evaluate('window.__pairTest.demonstrateMultiBonus()')
            assert '他1文字成立' in page.locator('#word-gloss').inner_text()
            assert '2文字合計 BONUS +400' in page.locator('#word-bonus').inner_text()

            # Muse case A: the batchim is ALREADY on the board.
            # ㅜ's lower stroke occupies the empty center in ㅂ's top row,
            # while ㅁ is above it: this should compose 뭅 (+300 at level 1).
            page.locator('#restart').click()
            page.evaluate("window.__pairTest.place('ㅂ',5,16)")
            page.evaluate("window.__pairTest.place('ㅜ',5,15)")
            assert page.evaluate('window.__pairTest.snapshot().score') == 0
            page.evaluate("window.__pairTest.place('ㅁ',5,12)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['score'] == 300 and info['state'] == 'clearing', info
            assert page.locator('#word-title').inner_text() == '뭅'
            assert '3字母同時完成' in page.locator('#word-gloss').inner_text()
            page.wait_for_timeout(1200)

            # Muse case B: vertical ㅓ below ㅇ must NOT produce 어.
            page.locator('#restart').click()
            page.evaluate("window.__pairTest.place('ㅇ',5,12)")
            page.evaluate("window.__pairTest.place('ㅓ',5,15)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['score'] == 0 and not info['pending'], info

            # Muse case C: ㅓ at right with a one-row offset must compose 거.
            # No extra ㅡ is present, so it cannot form an unrelated syllable.
            page.locator('#restart').click()
            page.evaluate("window.__pairTest.place('ㄱ',5,12)")
            page.evaluate("window.__pairTest.place('ㅓ',8,13)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['score'] == 100 and len(info['pending']) == 1, info
            assert page.locator('#word-title').inner_text() == '거'

            # Item 1: difficulty select is disabled while playing, so arrow
            # keys keep moving the piece instead of changing difficulty.
            page.locator('#restart').click()
            assert page.locator('#rule').is_disabled()
            before = page.evaluate('window.__pairTest.snapshot().active')
            page.keyboard.press('ArrowRight')
            after = page.evaluate('window.__pairTest.snapshot().active')
            assert after['x'] == before['x'] + 1, (before, after)
            page.keyboard.press('p')
            assert page.locator('#rule').is_enabled()
            page.select_option('#rule', '11')
            assert page.locator('#rule-number').inner_text() == '11 / 16'
            page.select_option('#rule', '13')
            page.keyboard.press('p')
            assert page.locator('#rule').is_disabled()

            # Item 7: a syllable completed on the bottom row has no room for
            # a batchim, so it clears without the two-turn wait.
            page.locator('#restart').click()
            page.evaluate("window.__pairTest.place('ㄷ',5,20)")
            page.evaluate("window.__pairTest.place('ㅓ',7,20)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['state'] == 'clearing' and len(info['pending']) == 0, info
            assert info['score'] == 100, info
            assert '置き場' in page.locator('#word-gloss').inner_text()
            page.wait_for_timeout(1200)
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['state'] in ('playing','settling'), info
            assert not set(info['ids']).intersection({1,2}), info

            # Item 6: if one piece of a pending pair is removed (line clear),
            # the survivor is un-credited and can form a new syllable.
            page.locator('#restart').click()
            page.evaluate("window.__pairTest.place('ㄷ',5,16)")
            page.evaluate("window.__pairTest.place('ㅓ',7,16)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['score'] == 100 and len(info['pending']) == 1, info
            page.evaluate('window.__pairTest.removePiece(2)')
            info = page.evaluate('window.__pairTest.snapshot()')
            assert len(info['pending']) == 0 and info['credited'] == [], info
            page.evaluate("window.__pairTest.place('ㅏ',8,16)")
            info = page.evaluate('window.__pairTest.snapshot()')
            assert info['score'] == 200 and len(info['pending']) == 1, info
            assert page.locator('#word-title').inner_text() == '다'

            # Seven-figure scores shrink instead of overlapping LINES.
            page.evaluate('window.__pairTest.setScore(1081916)')
            assert 'long' in (page.locator('#score').get_attribute('class') or '')
            assert 'long' in (page.locator('#best').get_attribute('class') or '')
            boxes = page.evaluate('''() => ['score','best','lines'].map(id => {
              const r = document.getElementById(id).getBoundingClientRect();
              return {id, left:r.left, right:r.right};
            })''')
            assert boxes[0]['right'] <= boxes[1]['left'] + 1, boxes
            assert boxes[1]['right'] <= boxes[2]['left'] + 1, boxes
        assert errors == [], errors
        assert page.evaluate('window.securityViolations') == []
        print('PASS',width,height,'real game notch and waiting-period regression')
        page.close()
    browser.close()
