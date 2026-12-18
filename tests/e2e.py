import sys, json
from playwright.sync_api import sync_playwright
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(ROOT, 'shots')
os.makedirs(out, exist_ok=True)
errors = []
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    pg.on('pageerror', lambda e: errors.append('uncaught: ' + str(e)))
    pg.goto('file://' + os.path.join(ROOT, 'src', 'index.html') + '?skipintro')
    pg.wait_for_timeout(300)
    pg.click('#btnTest')  # the page opens on the run title screen; the single battle is its test mode
    pg.wait_for_timeout(200)
    pg.screenshot(path=out + '/1-loadout.png')
    cards = pg.locator('#cards .card .pick')
    print('cards', cards.count())
    for i in [0, 3, 7, 13, 21, 28]:
        cards.nth(i).click()
    print('picked:', pg.locator('#picked').inner_text())
    pg.click('#btnStart')
    pg.wait_for_timeout(300)
    # place buildings: select each menu card and tap OK cells
    for rnd in range(1, 40):
        phase = pg.evaluate("window.__demo.st.phase")
        if phase == 'over': break
        for i in range(6):
            pg.locator('#menu .bc').nth(i).click()
            ok = pg.locator('#grid .cell.ok')
            if ok.count() > 0:
                ok.first.click()
        if rnd == 1:
            pg.screenshot(path=out + '/2-build.png')
        if rnd == 3:
            # select a placed building and upgrade if possible
            pg.locator('#grid .cell[aria-label*="level"]').first.click()
            pg.screenshot(path=out + '/3-selected.png')
        pg.click('#btnRound')
        pg.wait_for_timeout(200)
        if rnd == 1:
            pg.click('#btnFast')
        if rnd == 2:
            pg.wait_for_timeout(1500)
            pos = pg.evaluate("(()=>{const c=document.getElementById('lane').getBoundingClientRect();return [c.left,c.top]})()")
            box = pg.locator('#lane').bounding_box()
            # tap the middle of the lane a few times to try to hit a unit
            for fx, fy in [(0.5,0.55),(0.45,0.6),(0.55,0.5),(0.4,0.65),(0.6,0.45),(0.3,0.72),(0.7,0.38)]:
                pg.mouse.click(box['x']+box['width']*fx, box['y']+box['height']*fy)
                if pg.locator('#unitInfo').is_visible(): break
            print('unit panel:', pg.locator('#unitInfo').inner_text()[:200] if pg.locator('#unitInfo').is_visible() else 'not hit')
            pg.screenshot(path=out + '/4-combat.png')
        pg.wait_for_function("window.__demo.st.phase !== 'combat'", timeout=60000)
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(300)
    print('final phase', pg.evaluate("window.__demo.st.phase"), 'round', pg.evaluate("window.__demo.st.round"), 'winner', pg.evaluate("window.__demo.st.winner"))
    pg.screenshot(path=out + '/5-report.png', full_page=True)
    b.close()
print('errors', json.dumps(errors[:10]))
