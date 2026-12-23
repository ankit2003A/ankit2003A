const WORLD = 1800, GROUND = 60;
const g = {
  id: 'last-drop', title: 'LAST DROP', up: 'Flare', down: 'Dive',
  help: 'Steer your parachute into the shrinking safe zone. Grab crates, dodge drones.\n\n← → steer   ↓ dive   ↑ or Space flare (uses stamina)\nP pause   M mute',
  reset() { this.score = 0; this.lives = 3; this.round = 0; this.next(); },
  next() {
    this.round++;
    const r = this.round;
    this.deep = 2600 + r * 200; this.x = rnd(500, WORLD - 500); this.y = 40; this.vx = 0; this.vy = 60; this.st = 1; this.safe = 1.2; this.done = 0; this.msg = null;
    this.zone = { x: rnd(350, WORLD - 350), w: 520, end: Math.max(75, 230 - r * 20), v: 0 };
    this.wind = r > 1 ? rnd(-1, 1) * Math.min(90, 25 + r * 10) : 0;
    this.drones = []; this.crates = []; this.sparks = [];
    const gap = Math.max(130, 260 - r * 16);
    for (let y = 520; y < this.deep - 260; y += gap) this.drones.push({ x: rnd(100, WORLD - 100), y: y + rnd(-30, 30), v: rnd(60, 100 + r * 18) * pick([-1, 1]) });
    for (let y = 420; y < this.deep - 200; y += 230) this.crates.push({ x: clamp(this.x + rnd(-480, 480), 80, WORLD - 80), y });
  },
  boom(x, y, col, n = 18) { for (let i = 0; i < n; i++) this.sparks.push({ x, y, vx: rnd(-190, 190), vy: rnd(-190, 120), t: rnd(.3, .8), col }); },
  update(d) {
    for (const s of this.sparks) { s.x += s.vx * d; s.y += s.vy * d; s.t -= d; }
    this.sparks = this.sparks.filter((s) => s.t > 0);
    const z = this.zone;
    if (this.done) {
      this.done -= d;
      if (this.done <= 0) { if (this.lives > 0) this.next(); else this.over(this.score, `You reached drop ${this.round}.`); }
      return;
    }
    const k = clamp(this.y / (this.deep - 500), 0, 1);
    z.w = 520 + (z.end - 520) * k;
    if (this.round > 3) { z.x += Math.sin(this.y / 260) * 40 * d; }
    this.vx += ((key.right - key.left) * 330 + this.wind - this.vx) * Math.min(1, 3.2 * d);
    const flare = key.up && this.st > 0 && !key.down;
    this.st = clamp(this.st + (flare ? -d / 1.8 : d / 5), 0, 1);
    this.vy += ((key.down ? 400 : flare ? 70 : 190) - this.vy) * Math.min(1, 4 * d);
    this.x = clamp(this.x + this.vx * d, 40, WORLD - 40); this.y += this.vy * d; this.safe -= d;
    for (const o of this.drones) {
      o.x += o.v * d; if (o.x < 60 || o.x > WORLD - 60) { o.v *= -1; o.x = clamp(o.x, 60, WORLD - 60); }
      if (this.safe <= 0 && Math.abs(o.x - this.x) < 42 && o.y > this.y - 52 && o.y < this.y + 34) {
        this.lives--; this.safe = 1.6; this.boom(this.x, this.y, '#FF4D4D'); beep(140, .3, 'sawtooth', .08, -90);
        if (this.lives <= 0) { this.msg = ['KNOCKED OUT', '#FF4D4D']; this.done = 1.2; return; }
      }
    }
    this.crates = this.crates.filter((o) => {
      if (Math.abs(o.x - this.x) < 44 && Math.abs(o.y - this.y + 6) < 50) { this.score += 50; this.boom(o.x, o.y, '#FFD23F', 12); beep(660, .1); beep(990, .16); return false; }
      return true;
    });
    if (this.y >= this.deep - GROUND) {
      this.y = this.deep - GROUND;
      const off = Math.abs(this.x - z.x);
      if (off <= z.w) {
        const pts = (200 + Math.round(300 * (1 - off / z.w))) * this.round;
        this.score += pts; this.msg = [off < z.w * .2 ? `BULLSEYE +${pts}` : `SAFE +${pts}`, '#9DFF3C']; this.boom(this.x, this.y, '#9DFF3C', 30); beep(520, .12); beep(780, .3);
      } else { this.lives--; this.msg = ['OUTSIDE THE ZONE', '#FF4D4D']; beep(160, .4, 'sawtooth', .08, -80); }
      this.done = 1.5;
    }
  },
  draw(c, t) {
    const k = clamp(this.y / this.deep, 0, 1), sky = c.createLinearGradient(0, 0, 0, H);
    sky.addColorStop(0, `hsl(${212 - k * 10} 60% ${28 + k * 14}%)`); sky.addColorStop(1, `hsl(${205 - k * 160 * k} ${55 - k * 5}% ${50 + k * 22}%)`);
    c.fillStyle = sky; c.fillRect(0, 0, W, H);
    const cx = clamp(this.x - W / 2, 0, WORLD - W), cy = clamp(this.y - 190, 0, this.deep - H);
    c.fillStyle = '#ffffff40';
    for (let i = 0; i < 26; i++) { const p = .4 + (i % 3) * .2, x = ((i * 397) % 2300) - cx * p + Math.sin(t / 9 + i) * 20 - 100, y = i * 170 - cy * p; if (y > -50 && y < H) { c.fillRect(x, y, 130, 14); c.fillRect(x + 25, y - 12, 70, 12); } }
    const gy = this.deep - cy;
    if (gy < H + 260) {
      for (const [col, amp, p, up] of [['#2C7A5E', 90, .6, 150], ['#1F6B4F', 60, .8, 95]]) {
        c.fillStyle = col; c.beginPath(); c.moveTo(0, H);
        for (let x = 0; x <= W; x += 40) { const q = (x + cx * p) / 170; c.lineTo(x, gy - up - Math.abs(Math.sin(q) * amp) - Math.sin(q * 2.3) * 14); }
        c.lineTo(W, H); c.fill();
      }
      c.fillStyle = '#134A3A'; c.fillRect(0, gy - GROUND + 26, W, 400);
      for (let i = 0; i < 30; i++) { const x = i * 63 + (i * 29 % 31) - cx, y = gy - GROUND + 30; c.fillStyle = '#0B3328'; c.beginPath(); c.moveTo(x - 15, y); c.lineTo(x, y - 48); c.lineTo(x + 15, y); c.fill(); }
    }
    c.save(); c.translate(-cx, -cy);
    const z = this.zone;
    c.fillStyle = '#22E6FF26'; c.fillRect(z.x - z.w, 0, z.w * 2, this.deep);
    c.strokeStyle = '#fff'; c.lineWidth = 3; c.setLineDash([16, 12]); c.lineDashOffset = -t * 40; c.beginPath();
    for (const s of [-1, 1]) { c.moveTo(z.x + s * z.w, Math.max(0, cy)); c.lineTo(z.x + s * z.w, this.deep); } c.stroke(); c.setLineDash([]);
    c.fillStyle = '#9DFF3C'; c.fillRect(z.x - z.w, this.deep - GROUND + 26, z.w * 2, 7);
    for (const o of this.crates) { const y = o.y + Math.sin(t * 2 + o.x) * 5; c.fillStyle = '#8A4B1F'; c.fillRect(o.x - 18, y - 14, 36, 28); c.strokeStyle = '#FFD23F'; c.lineWidth = 3; c.strokeRect(o.x - 18, y - 14, 36, 28); c.beginPath(); c.moveTo(o.x, y - 14); c.lineTo(o.x, y + 14); c.stroke(); }
    for (const o of this.drones) {
      c.fillStyle = '#1B2338'; c.fillRect(o.x - 14, o.y - 7, 28, 14); c.fillRect(o.x - 30, o.y - 9, 60, 4);
      c.fillStyle = '#ffffffa0'; const w = 14 * Math.abs(Math.sin(t * 40)) + 4; c.fillRect(o.x - 28 - w / 2, o.y - 13, w, 3); c.fillRect(o.x + 28 - w / 2, o.y - 13, w, 3);
      c.fillStyle = Math.sin(t * 9) > 0 ? '#FF4D4D' : '#7A1F2B'; c.fillRect(o.x - 3, o.y - 2, 6, 6);
    }
    if (!(this.safe > 0 && this.safe < 1.6 && Math.sin(t * 40) > .3 && this.y > 300)) {
      c.save(); c.translate(this.x, this.y); c.rotate(clamp(this.vx / 900, -.4, .4)); const o = this.vy > 260 ? .7 : 1;
      c.strokeStyle = '#fff'; c.lineWidth = 1.2; c.beginPath(); for (const q of [-36, -12, 12, 36]) { c.moveTo(q * o, -38); c.lineTo(0, 2); } c.stroke();
      c.fillStyle = '#FF8A3D'; c.beginPath(); c.arc(0, -38, 38 * o, Math.PI, 0); c.fill(); c.fillStyle = '#FFD23F'; c.beginPath(); c.ellipse(0, -38, 13 * o, 38 * o, 0, Math.PI, 0); c.fill();
      c.fillStyle = '#1B2338'; c.fillRect(-6, 0, 12, 17); c.fillRect(-6, 17, 4, 11); c.fillRect(2, 17, 4, 11); c.fillStyle = '#E9B48A'; c.fillRect(-4, -8, 8, 8); c.fillStyle = '#22E6FF'; c.fillRect(-5, -11, 10, 5); c.restore();
    }
    for (const s of this.sparks) { c.globalAlpha = clamp(s.t * 2, 0, 1); c.fillStyle = s.col; c.fillRect(s.x - 3, s.y - 3, 6, 6); } c.globalAlpha = 1; c.restore();
    // HUD
    label(c, `SCORE ${this.score}`, 18, 26, 20, '#FFD23F'); label(c, `DROP ${this.round}`, 18, 52, 15);
    for (let i = 0; i < 3; i++) label(c, '♥', 18 + i * 24, 78, 22, i < this.lives ? '#FF3DCB' : '#5B4A94');
    label(c, `${Math.max(0, Math.round((this.deep - GROUND - this.y) / 5))} m`, 18, 106, 15, '#22E6FF');
    c.fillStyle = '#0C0718aa'; c.fillRect(18, 122, 104, 12); c.fillStyle = '#9DFF3C'; c.fillRect(20, 124, 100 * this.st, 8); label(c, 'FLARE', 130, 128, 12);
    if (this.wind) label(c, `WIND ${this.wind > 0 ? '▶' : '◀'} ${Math.abs(Math.round(this.wind / 3))}`, 18, 152, 14, '#FFD23F');
    const mx = W - 218, m = 200 / WORLD; c.fillStyle = '#0C0718bb'; c.fillRect(mx, 14, 200, 40); c.fillStyle = '#22E6FF66'; c.fillRect(mx + Math.max(0, (z.x - z.w) * m), 14, Math.min(WORLD, z.x + z.w) * m - Math.max(0, (z.x - z.w) * m), 40); c.strokeStyle = '#fff'; c.lineWidth = 1.5; c.strokeRect(mx, 14, 200, 40);
    c.fillStyle = '#FFD23F'; c.beginPath(); c.arc(mx + this.x * m, 34, 5, 0, 7); c.fill();
    const dx = this.x - z.x; if (Math.abs(dx) > z.w && !this.done) label(c, dx > 0 ? '◀ ZONE' : 'ZONE ▶', dx > 0 ? 24 : W - 24, H / 2, 24, '#FF4D4D', dx > 0 ? 'left' : 'right');
    if (this.msg) label(c, this.msg[0], W / 2, H / 2 - 40, 44, this.msg[1], 'center');
  },
};
window.app = arcade(g);
