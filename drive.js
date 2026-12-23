const SEG = 200, ROAD = 2000, CAMH = 1000, DEPTH = 1 / Math.tan(50 * Math.PI / 180), VIEW = 170, MAX = 12000, PZ = CAMH * DEPTH, GATE = 800;
const COLS = ['#22E6FF', '#FFD23F', '#9DFF3C', '#FF8A3D', '#B5A8FF'];
const ease = (a, b, p) => a + (b - a) * (1 - Math.cos(p * Math.PI)) / 2;
const g = {
  id: 'neon-drive', title: 'NEON DRIVE', up: 'Boost', down: 'Brake',
  help: 'Race through the night city and reach each checkpoint before time runs out. Squeeze past traffic for bonus points.\n\n← → steer   ↓ brake   ↑ or Space boost\nP pause   M mute',
  build() {
    const S = this.road = []; let y = 0;
    const add = (n, curve, hill) => { const y0 = y, y1 = y + hill * SEG; for (let i = 0; i < n; i++) { const p = i / n; S.push({ curve: curve * Math.sin(p * Math.PI), y: ease(y0, y1, p) }); } y = y1; };
    add(120, 0, 0); let h = 0;
    while (S.length < 2900) { const hill = clamp(pick([0, 0, 18, -18, 30, -30]), -h - 40, 40 - h); h += hill; add(Math.floor(rnd(70, 150)), pick([0, -2, 2, -4, 4, -5.5, 5.5]), hill); }
    add(150, 0, -h); while (S.length < 3200) S.push({ curve: 0, y: 0 });
    S.length = Math.floor(S.length / GATE) * GATE;
    S.forEach((s, i) => { s.i = i; s.gate = i % GATE === 0 && i > 0; s.deco = i % 9 === 0 ? { side: i % 18 ? 1 : -1, w: rnd(1500, 2600), h: rnd(3200, 9000), col: pick(['#2B1B57', '#221347', '#331E66']), sign: Math.random() < .25 ? pick(['#FF3DCB', '#22E6FF', '#9DFF3C']) : null, seed: i } : null; s.lamp = i % 12 === 4; });
    S[S.length - 1].y = S[0].y; this.len = S.length * SEG;
  },
  reset() {
    this.build(); this.pos = 0; this.x = 0; this.v = 0; this.time = 25; this.score = 0; this.gates = 0; this.dist = 0; this.boost = 1; this.shake = 0; this.bg = 0; this.msg = null; this.mt = 0; this.nextGate = GATE * SEG; this.tilt = 0;
    this.cars = Array.from({ length: 60 }, (_, i) => ({ z: (4500 + i * this.len / 60) % this.len, x: pick([-.66, 0, .66]), v: rnd(.28, .55) * MAX, col: COLS[i % 5], near: false }));
  },
  say(s, col) { this.msg = [s, col]; this.mt = 1.4; },
  seg(z) { return this.road[Math.floor(((z % this.len) + this.len) % this.len / SEG) % this.road.length]; },
  update(d) {
    const me = this.seg(this.pos + PZ), p = this.v / MAX;
    const boosting = key.up && this.boost > 0 && this.v > MAX * .3;
    this.boost = clamp(this.boost + (boosting ? -d / 2.2 : d / 9), 0, 1);
    const target = key.down ? 0 : MAX * (boosting ? 1.28 : 1);
    this.v += clamp(target - this.v, -d * MAX * (key.down ? 1 : .5), d * MAX / (boosting ? 2.2 : 4.5));
    const st = key.right - key.left; this.tilt += (st - this.tilt) * Math.min(1, 9 * d);
    this.x += d * 2.3 * p * this.tilt - d * .34 * p * p * me.curve;
    if (Math.abs(this.x) > 1.02 && this.v > MAX * .3) { this.v -= d * MAX * .95; this.shake = Math.max(this.shake, .12); }
    this.x = clamp(this.x, -1.7, 1.7);
    this.bg += me.curve * p * d * 34; this.shake = Math.max(0, this.shake - d); this.mt -= d;
    const move = this.v * d; this.dist += move; this.pos = (this.pos + move) % this.len; this.score += move / 260;
    for (const o of this.cars) {
      o.z = (o.z + o.v * d) % this.len;
      let gap = o.z - (this.pos + PZ); if (gap < -this.len / 2) gap += this.len; if (gap > this.len / 2) gap -= this.len;
      const side = Math.abs(o.x - this.x);
      if (Math.abs(gap) < 260 && side < .42 && this.v > o.v) {
        this.v = o.v * .45; o.z = (o.z + 420) % this.len; this.shake = .5; this.boost = Math.max(0, this.boost - .3); this.say('CRASH!', '#FF4D4D'); beep(110, .35, 'sawtooth', .09, -70);
      } else if (gap < 0 && gap > -400 && !o.near && side < .68 && this.v > o.v * 1.2) { o.near = true; this.score += 100; this.boost = Math.min(1, this.boost + .15); this.say('CLOSE PASS +100', '#22E6FF'); beep(880, .09); }
      if (gap > 2000) o.near = false;
    }
    this.time -= d;
    if (this.dist >= this.nextGate) {
      this.nextGate += GATE * SEG; this.gates++; const add = Math.max(11, 16.5 - this.gates * .45);
      this.time += add; this.score += 500; this.say(`CHECKPOINT +${add.toFixed(0)}s`, '#9DFF3C'); beep(520, .12); beep(1040, .3);
    }
    if (this.time <= 0) { this.time = 0; this.over(Math.round(this.score), `You passed ${this.gates} checkpoint${this.gates === 1 ? '' : 's'}.`); }
  },
  car(c, x, y, w, col, tilt = 0, mine = false) {
    const h = w * .5; c.save(); c.translate(x, y); c.rotate(tilt * .04);
    c.fillStyle = '#0006'; c.fillRect(-w * .55, -h * .08, w * 1.1, h * .14);
    c.fillStyle = '#05030C'; c.fillRect(-w * .46, -h * .28, w * .17, h * .3); c.fillRect(w * .29, -h * .28, w * .17, h * .3);
    c.fillStyle = col; c.beginPath(); c.moveTo(-w / 2, -h * .14); c.lineTo(-w / 2, -h * .55); c.lineTo(-w * .36, -h * .64); c.lineTo(-w * .27, -h); c.lineTo(w * .27, -h); c.lineTo(w * .36, -h * .64); c.lineTo(w / 2, -h * .55); c.lineTo(w / 2, -h * .14); c.fill();
    c.fillStyle = '#150C2E'; c.beginPath(); c.moveTo(-w * .3, -h * .66); c.lineTo(-w * .23, -h * .93); c.lineTo(w * .23, -h * .93); c.lineTo(w * .3, -h * .66); c.fill();
    c.fillStyle = mine && key.down ? '#FFB3B3' : '#FF3344'; c.fillRect(-w * .46, -h * .5, w * .2, h * .13); c.fillRect(w * .26, -h * .5, w * .2, h * .13); c.fillStyle = '#0006'; c.fillRect(-w * .16, -h * .4, w * .32, h * .14); c.restore();
  },
  draw(c, t) {
    if (this.shake > 0) c.translate(rnd(-9, 9) * this.shake, rnd(-9, 9) * this.shake);
    const HZ = H * .5, sky = c.createLinearGradient(0, 0, 0, HZ + 70); sky.addColorStop(0, '#0B0620'); sky.addColorStop(.6, '#2A1458'); sky.addColorStop(1, '#8A3090'); c.fillStyle = sky; c.fillRect(-10, -10, W + 20, H + 20);
    c.fillStyle = '#F5F0FF'; for (let i = 0; i < 50; i++) c.fillRect((i * 211 + 5000 - this.bg * .2) % W, (i * 67) % 170, 2, 2);
    c.beginPath(); c.arc(720, 90, 30, 0, 7); c.fill();
    for (const [n, col, win, sp, hh] of [[26, '#20113F', '#7C5CD6', .5, 130], [20, '#130A2B', '#FFD23F', 1, 90]]) {
      const bw = (W + 200) / n * 1.12, span = n * bw;
      for (let i = 0; i < n; i++) { const x = ((i * bw - this.bg * sp * 6) % span + span) % span - 90, bh = 40 + (i * 53 % hh); c.fillStyle = col; c.fillRect(x, HZ + 60 - bh, bw + 1, bh + 60); c.fillStyle = win + '99'; for (let a = 0; a < bh - 14; a += 14) for (let b = 7; b < bw - 6; b += 12) if ((a * 7 + b * 13 + i * 31) % 5 < 2) c.fillRect(x + b, HZ + 66 - bh + a, 4, 5); }
    }
    const base = Math.floor(this.pos / SEG), frac = (this.pos % SEG) / SEG, a0 = this.road[base % this.road.length], a1 = this.road[(base + 1) % this.road.length];
    const pf = ((this.pos + PZ) % SEG) / SEG, m0 = this.seg(this.pos + PZ), m1 = this.road[(m0.i + 1) % this.road.length], camY = CAMH + m0.y + (m1.y - m0.y) * pf;
    const N = this.road.length, P = []; let x = 0, dx = -a0.curve * frac, maxy = H + 10;
    for (let n = 0; n <= VIEW; n++) {
      const s = this.road[(base + n) % N], cz = n * SEG - frac * SEG, sc = cz > 1 ? DEPTH / cz : 0;
      P.push({ s, sc, cz, X: W / 2 + sc * (x - this.x * ROAD) * W / 2, Y: Math.round(HZ - sc * (s.y - camY) * H / 2 * 1.78), R: sc * ROAD * W / 2, clip: H + 10 });
      x += dx; dx += s.curve;
    }
    const quad = (x1, y1, w1, x2, y2, w2, col) => { c.fillStyle = col; c.beginPath(); c.moveTo(x1 - w1, y1); c.lineTo(x1 + w1, y1); c.lineTo(x2 + w2, y2); c.lineTo(x2 - w2, y2); c.fill(); };
    for (let n = 1; n < VIEW; n++) {
      const p = P[n], q = P[n + 1]; p.clip = maxy; if (!p.sc || q.Y >= maxy || q.Y >= p.Y) continue;
      const alt = Math.floor(p.s.i / 4) % 2, y1 = Math.min(p.Y, H + 400);
      c.fillStyle = alt ? '#140A2C' : '#180D35'; c.fillRect(-10, q.Y, W + 20, Math.min(maxy, y1) - q.Y + 1.5);
      quad(p.X, y1 + .75, p.R * 1.07, q.X, q.Y, q.R * 1.07, alt ? '#FF3DCB' : '#22E6FF'); quad(p.X, y1 + 1.5, p.R, q.X, q.Y, q.R, p.s.gate ? '#E8FFD0' : alt ? '#231A3D' : '#271D45');
      if (alt) for (const l of [-1 / 3, 1 / 3]) quad(p.X + p.R * l, y1 + 1.5, p.R * .014, q.X + q.R * l, q.Y, q.R * .014, '#FFD23F');
      maxy = q.Y;
    }
    const cars = {}; for (const o of this.cars) { const n = Math.floor((((o.z - this.pos) % this.len + this.len) % this.len + frac * SEG) / SEG); if (n < VIEW) (cars[n] = cars[n] || []).push(o); }
    for (let n = VIEW - 1; n > 1; n--) {
      const p = P[n], u = p.sc * W / 2; if (!p.sc) continue; const any = cars[n] || p.s.deco || p.s.lamp || p.s.gate; if (!any) continue;
      c.save(); c.beginPath(); c.rect(-20, -20, W + 40, p.clip + 20); c.clip(); c.globalAlpha = clamp((VIEW - n) / 40, 0, 1);
      const b = p.s.deco;
      if (b) {
        const w = b.w * u, h = b.h * u, bx = b.side > 0 ? p.X + p.R * 1.5 : p.X - p.R * 1.5 - w;
        if (bx < W && bx + w > 0) {
          c.fillStyle = b.col; c.fillRect(bx, p.Y - h, w, h); c.strokeStyle = '#5B3FA8'; c.lineWidth = Math.max(.5, 24 * u); c.strokeRect(bx, p.Y - h, w, h);
          if (w > 16) { c.fillStyle = '#FFD23Fbb'; const cw = w / 6, ch = Math.max(5, h / 14); for (let i = 0; i < 5; i++) for (let j = 0; j < 12; j++) if ((i * 5 + j * 3 + b.seed) % 4 < 2) c.fillRect(bx + cw * (i + .55), p.Y - h + ch * (j + .8), cw * .45, ch * .45); }
          if (b.sign) { c.fillStyle = b.sign; c.fillRect(b.side > 0 ? bx - w * .12 : bx + w, p.Y - h * .75, w * .12, h * .35); }
        }
      }
      if (p.s.lamp) for (const s of [-1, 1]) { const lx = p.X + s * p.R * 1.2, h = 1900 * u; c.fillStyle = '#A99CCB'; c.fillRect(lx - 18 * u, p.Y - h, 36 * u, h); c.fillRect(Math.min(lx, lx - s * 420 * u), p.Y - h, 420 * u, 36 * u); c.fillStyle = '#FFF3B0'; c.beginPath(); c.arc(lx - s * 420 * u, p.Y - h + 40 * u, 75 * u, 0, 7); c.fill(); }
      if (p.s.gate) { const h = 2300 * u; c.fillStyle = '#9DFF3C'; c.fillRect(p.X - p.R * 1.12, p.Y - h, 90 * u, h); c.fillRect(p.X + p.R * 1.12 - 90 * u, p.Y - h, 90 * u, h); c.fillStyle = '#0F5A3C'; c.fillRect(p.X - p.R * 1.12, p.Y - h, p.R * 2.24, 560 * u); if (u > .02) label(c, 'CHECKPOINT', p.X, p.Y - h + 280 * u, 380 * u, '#fff', 'center'); }
      if (cars[n]) for (const o of cars[n]) this.car(c, p.X + o.x * p.R, p.Y, 620 * u, o.col);
      c.restore();
    }
    const cw = 540 * DEPTH / PZ * W / 2, py = HZ + DEPTH / PZ * CAMH * H / 2 * 1.78, bob = Math.sin(t * 34) * 1.4 * this.v / MAX;
    if (key.up && this.boost > 0 && this.v > MAX * .3) { c.fillStyle = '#22E6FF'; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * cw * .25 + W / 2 - 9, py - 12); c.lineTo(s * cw * .25 + W / 2 + 9, py - 12); c.lineTo(s * cw * .25 + W / 2, py + rnd(16, 34)); c.fill(); } }
    this.car(c, W / 2 + this.tilt * 8, Math.min(py, H - 12) + bob, cw, '#FF3DCB', this.tilt, true);
    label(c, `SCORE ${Math.round(this.score)}`, 18, 26, 20, '#FFD23F'); label(c, `GATES ${this.gates}`, 18, 52, 15);
    c.fillStyle = '#0C0718aa'; c.fillRect(18, 68, 104, 12); c.fillStyle = '#22E6FF'; c.fillRect(20, 70, 100 * this.boost, 8); label(c, 'BOOST', 130, 74, 12);
    label(c, Math.ceil(this.time), W - 24, 34, 40, this.time < 6 ? '#FF4D4D' : '#F5F0FF', 'right'); label(c, `${Math.round(this.v / 60)} km/h`, W - 24, 70, 17, '#22E6FF', 'right');
    const pr = 1 - (this.nextGate - this.dist) / (GATE * SEG); c.fillStyle = '#0C0718aa'; c.fillRect(W - 224, 90, 200, 8); c.fillStyle = '#9DFF3C'; c.fillRect(W - 224, 90, 200 * clamp(pr, 0, 1), 8);
    if (this.mt > 0) label(c, this.msg[0], W / 2, 130, 34, this.msg[1], 'center');
  },
};
window.app = arcade(g);
