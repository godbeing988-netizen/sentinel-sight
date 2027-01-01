import pathlib

p = pathlib.Path('index.html')
s = p.read_text()

# ---------- A. markup ----------
old_rail = '  <div class="hud-rail" id="hudRail"></div>'
new_block = '''  <div class="hud-rail" id="hudRail"></div>

  <div class="hud-step" id="hudStep" data-lane="center">
    <div class="lane-map">
      <span class="lane" data-l="left"></span>
      <span class="lane" data-l="center"></span>
      <span class="lane" data-l="right"></span>
      <i class="pick" id="hudPick"></i>
    </div>
    <div class="step-txt">
      <b id="hudStepMain">STEP CENTER</b>
      <span id="hudStepSub">hold your line</span>
    </div>
  </div>'''
assert old_rail in s
s = s.replace(old_rail, new_block)

# ---------- B. styles ----------
css_anchor = '#trekHud.on{display:block}'
css = '''#trekHud.on{display:block}
.hud-step{
  position:absolute; left:50%; transform:translateX(-50%); bottom:76px;
  width:min(92%,340px); display:flex; align-items:center; gap:12px;
  padding:10px 12px; border:1px solid var(--hud-line); border-radius:12px;
  background:rgba(8,12,11,.62); backdrop-filter:blur(6px);
}
.hud-step .lane-map{position:relative; display:grid; grid-template-columns:repeat(3,1fr); gap:4px; width:96px; height:44px}
.hud-step .lane{border:1px solid rgba(234,242,238,.14); border-radius:6px; background:rgba(234,242,238,.04)}
.hud-step .lane[data-state="blocked"]{border-color:rgba(255,107,90,.75); background:rgba(255,107,90,.16)}
.hud-step .lane[data-state="clear"]{border-color:rgba(53,224,161,.55); background:rgba(53,224,161,.10)}
.hud-step .lane[data-state="chosen"]{border-color:#35e0a1; background:rgba(53,224,161,.26); box-shadow:0 0 0 1px rgba(53,224,161,.5) inset}
.hud-step .pick{
  position:absolute; left:0; bottom:-9px; width:0; height:0;
  border-left:7px solid transparent; border-right:7px solid transparent;
  border-bottom:8px solid #35e0a1; transform:translateX(-50%);
  transition:left .18s ease;
}
.hud-step .step-txt{min-width:0}
.hud-step .step-txt b{display:block; font:600 15px/1.15 ui-monospace,Menlo,monospace; letter-spacing:.06em; color:var(--hud-ink)}
.hud-step .step-txt span{display:block; margin-top:3px; font-size:11.5px; line-height:1.2; color:var(--hud-muted)}
.hud-step[data-lane="left"] .step-txt b{color:#ffd479}
.hud-step[data-lane="right"] .step-txt b{color:#ffd479}
.hud-step[data-lane="hold"] .step-txt b{color:#ff6b5a}
'''
s = s.replace(css_anchor, css, 1)

# ---------- C. lane analysis + paint ----------
js_anchor = 'function paintHudFeatures(dets, W, H){'
js = '''function laneAdvice(dets, W, H){
  // Which lane is walkable right now? Blocked = anything whose box reaches the
  // lower 45% of the frame (that is ground level in front of the feet).
  const lanes = { left: 0, center: 0, right: 0 };
  const near = { left: Infinity, center: Infinity, right: Infinity };
  for (const d of dets) {
    const [x, y, w, h] = d.bbox;
    const bottom = (y + h) / H;
    if (bottom < 0.55) continue;                       // up in the air: no footing problem
    const cx = (x + w / 2) / W;
    const lane = cx < 0.36 ? 'left' : cx > 0.64 ? 'right' : 'center';
    const weight = Math.min(1, (w * h) / (W * H) * 6) + (d.score || 0);
    lanes[lane] += weight;
    near[lane] = Math.min(near[lane], distanceOf(h, H).meters);
  }
  const order = ['center', 'left', 'right'];
  let best = 'center', bestScore = Infinity;
  for (const l of order) if (lanes[l] < bestScore) { bestScore = lanes[l]; best = l; }
  const clearEnough = bestScore < 0.35;
  return { best: clearEnough ? best : 'hold', scores: lanes, near, clearEnough };
}

function paintStepGuide(dets, W, H){
  const card = document.getElementById('hudStep');
  if (!card) return null;
  const a = laneAdvice(dets, W, H);
  const laneEls = card.querySelectorAll('.lane');
  laneEls.forEach(el => {
    const l = el.dataset.l;
    const blocked = a.scores[l] >= 0.35;
    el.dataset.state = (a.best === l) ? 'chosen' : blocked ? 'blocked' : 'clear';
  });
  const pickEl = document.getElementById('hudPick');
  const idx = a.best === 'left' ? 0 : a.best === 'right' ? 2 : 1;
  if (pickEl) pickEl.style.left = (16.6 + idx * 33.3) + '%';

  const main = document.getElementById('hudStepMain');
  const sub = document.getElementById('hudStepSub');
  const dist = a.near[a.best];
  if (a.best === 'hold') {
    card.dataset.lane = 'hold';
    if (main) main.textContent = 'STOP';
    if (sub) sub.textContent = 'all lanes crowded, wait a beat';
  } else {
    card.dataset.lane = a.best;
    if (main) main.textContent = 'STEP ' + a.best.toUpperCase();
    if (sub) sub.textContent = (isFinite(dist) && dist < 6)
      ? 'clear for ' + dist.toFixed(0) + ' m · then re-check'
      : 'clear ahead · hold this line';
  }
  return a;
}

function paintHudFeatures(dets, W, H){'''
assert js_anchor in s
s = s.replace(js_anchor, js, 1)

# call it from the feature painter
call_anchor = "  document.getElementById('hudScanR').textContent = dets.length + ' FEATURE' + (dets.length === 1 ? '' : 'S');"
s = s.replace(call_anchor, call_anchor + '\n  try { paintStepGuide(dets, W, H); } catch (e) {}', 1)

# expose for tests
s = s.replace('window.__sentinel.paintHudFeatures = paintHudFeatures;',
              'window.__sentinel.paintHudFeatures = paintHudFeatures;\nwindow.__sentinel.paintStepGuide = paintStepGuide;\nwindow.__sentinel.laneAdvice = laneAdvice;')

p.write_text(s)
print('step guide added:', s.count('paintStepGuide'), '| lane fn:', s.count('function laneAdvice'))
