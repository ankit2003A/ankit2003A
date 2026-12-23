// Tiny shared engine: fixed-step loop, scaling, keyboard + touch input, sound, menus, best score.
const W = 960, H = 540, STEP = 1 / 120;
const $ = (s) => document.querySelector(s);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const rnd = (a, b) => a + Math.random() * (b - a);
const pick = (a) => a[Math.floor(Math.random() * a.length)];
const store = {
  get(k) { try { return +localStorage.getItem(k) || 0; } catch { return 0; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode: best score lasts this visit */ } },
};
const key = { left: false, right: false, up: false, down: false };
const MAP = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'up', KeyW: 'up', Space: 'up', ArrowDown: 'down', KeyS: 'down' };

let audio = null, muted = false;
function beep(freq, dur = .12, type = 'square', vol = .05, slide = 0) {
  if (muted || !audio) return;
  const o = audio.createOscillator(), g = audio.createGain(), t = audio.currentTime;
  o.type = type; o.frequency.setValueAtTime(freq, t);
  if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, freq + slide), t + dur);
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  o.connect(g).connect(audio.destination); o.start(); o.stop(t + dur);
}

function arcade(game) {
  document.body.insertAdjacentHTML('beforeend', `<canvas aria-label="${game.title} game"></canvas>
    <div id="top"><button id="bp" aria-label="Pause">Pause</button><button id="bm" aria-pressed="false">Sound on</button></div>
    <div id="pad"><div><button data-k="left" aria-label="Left">◀</button><button data-k="right" aria-label="Right">▶</button></div>
    <div><button data-k="up" aria-label="${game.up}">▲</button><button data-k="down" aria-label="${game.down}">▼</button></div></div>
    <div id="ui" role="dialog" aria-live="polite"></div>`);
  const cv = $('canvas'), c = cv.getContext('2d');
  let state = 'menu', last = 0, acc = 0, best = store.get(game.id);
  const fit = () => {
    const s = Math.min(innerWidth / W, innerHeight / H), d = Math.min(devicePixelRatio || 1, 2);
    cv.style.width = W * s + 'px'; cv.style.height = H * s + 'px';
    cv.width = Math.round(W * s * d); cv.height = Math.round(H * s * d);
    c.setTransform(s * d, 0, 0, s * d, 0, 0);
  };
  const show = (html) => { $('#ui').innerHTML = `<div class="box">${html}</div>`; $('#ui').hidden = false; $('#go').focus(); $('#go').onclick = go; };
  const release = () => { for (const k in key) key[k] = false; document.querySelectorAll('#pad .on').forEach((b) => b.classList.remove('on')); };
  const set = (s) => { state = s; release(); document.body.classList.toggle('playing', s === 'play'); $('#bp').hidden = s !== 'play'; };
  const back = '<a class="btn" href="./">All games</a>';
  function go() {
    try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); audio.resume(); } catch { audio = null; }
    if (state !== 'pause') game.reset();
    $('#ui').hidden = true; $('#go').blur(); set('play');
  }
  function pause() { if (state === 'play') { set('pause'); show(`<h1>PAUSED</h1><button id="go">Resume</button>${back}`); } }
  game.over = (score, why) => {
    const isBest = score > best;
    if (isBest) { best = score; store.set(game.id, best); }
    set('over'); beep(300, .6, 'sawtooth', .06, -240);
    show(`<h1>GAME OVER</h1><p>${why}</p><p class="big">${score.toLocaleString()}</p><p>${isBest ? 'New best score!' : 'Best: ' + best.toLocaleString()}</p><button id="go">Play again</button>${back}`);
  };
  addEventListener('keydown', (e) => {
    if (e.code === 'KeyP' || e.code === 'Escape') { if (state === 'play') pause(); else if (state === 'pause') go(); return; }
    if (e.code === 'KeyM') return $('#bm').click();
    if (MAP[e.code] && state === 'play') { key[MAP[e.code]] = true; e.preventDefault(); }
  });
  addEventListener('keyup', (e) => { if (MAP[e.code]) key[MAP[e.code]] = false; });
  document.querySelectorAll('#pad button').forEach((b) => {
    const on = (v) => (e) => { e.preventDefault(); key[b.dataset.k] = v; b.classList.toggle('on', v); };
    b.addEventListener('pointerdown', on(true));
    for (const n of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(n, on(false));
  });
  $('#bp').onclick = pause;
  $('#bm').onclick = () => { muted = !muted; $('#bm').textContent = muted ? 'Sound off' : 'Sound on'; $('#bm').setAttribute('aria-pressed', muted); $('#bm').blur(); };
  addEventListener('blur', pause); document.addEventListener('visibilitychange', () => document.hidden && pause());
  addEventListener('contextmenu', (e) => e.preventDefault()); addEventListener('resize', fit);
  function frame(now) {
    const dt = Math.min(.1, (now - last) / 1000 || 0); last = now;
    if (state === 'play') { acc += dt; while (acc >= STEP && state === 'play') { game.update(STEP); acc -= STEP; } }
    c.save(); game.draw(c, now / 1000); c.restore();
    requestAnimationFrame(frame);
  }
  fit(); game.reset(); set('menu');
  show(`<h1>${game.title}</h1><p>${game.help}</p><p>Best: ${best.toLocaleString()}</p><button id="go">Start</button>${back}`);
  requestAnimationFrame(frame);
  return { get state() { return state; }, game };
}
function label(c, s, x, y, size = 16, color = '#F5F0FF', align = 'left') {
  c.font = `700 ${size}px ui-monospace,Menlo,Consolas,monospace`; c.textAlign = align; c.textBaseline = 'middle';
  c.lineWidth = size / 5; c.lineJoin = 'round'; c.strokeStyle = '#0C0718cc'; c.strokeText(s, x, y); c.fillStyle = color; c.fillText(s, x, y);
}
