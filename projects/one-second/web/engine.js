// One Second — deterministic canvas engine. renderFrame(t) draws any frame from t alone.
// Format from URL: ?f=916 (1080x1920) or ?f=169 (1920x1080). Skill: deterministic-canvas-renderer.
'use strict';

const params = new URLSearchParams(location.search);
const FMT = params.get('f') || '169';
const W = FMT === '916' ? 1080 : 1920;
const H = FMT === '916' ? 1920 : 1080;
const PORTRAIT = H > W;
const U = Math.min(W, H);

const canvas = document.getElementById('c');
canvas.width = W; canvas.height = H;
canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
const ctx = canvas.getContext('2d');

// ---------- palette ----------
const AMBER = [255, 178, 63];
const ICE = [159, 228, 255];
const INK = [244, 238, 230];
const rgba = (c, a) => `rgba(${c[0]|0},${c[1]|0},${c[2]|0},${a})`;
const mix3 = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

// ---------- math ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const eio = k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const eout = k => 1 - Math.pow(1 - k, 3);
const eout5 = k => 1 - Math.pow(1 - k, 5);
const eback = k => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
const smooth = k => k * k * (3 - 2 * k);
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// Monotone cubic (Fritsch–Carlson): smooth camera with no overshoot and no stop at keys.
function monotone(xs, ys) {
  const n = xs.length, d = [], m = new Array(n);
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const k = 3 / Math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; }
  }
  return x => {
    if (x <= xs[0]) return ys[0] + m[0] * (x - xs[0]);
    if (x >= xs[n - 1]) return ys[n - 1] + m[n - 1] * (x - xs[n - 1]);
    let i = 0; while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], s = (x - xs[i]) / h, s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * ys[i] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * ys[i + 1] + (s3 - s2) * h * m[i + 1];
  };
}

// ---------- timing (mirrors beats.json) ----------
const HEART = [0.2, 2.0];
const LIGHTNING_N = 44, L0 = 3.5, L1 = 5.8;
const BIRTHS = [6.0, 6.25, 6.5, 6.75];
const LOOP0 = 7.6, LOOP1 = 9.7, LOOPS = 7.5;
const ORBIT0 = 10.0, STOP0 = 12.0, HIT = 12.4, END = 15.0;

// ---------- camera (world: Earth radius 1, screen-y down) ----------
const OZ = PORTRAIT ? 0.016 : 0.026; // orbit zoom (units of U per world unit)
const CAM = [
  // t, zoom(U/unit), cx, cy
  [0.0, 9.0, 0, -1.0],
  [1.5, 6.0, 0, -1.0],
  [2.2, 3.2, 0, -1.0],
  [2.6, 1.7, 0, -0.98],
  [3.0, 0.95, 0, -0.62],
  [3.4, 0.68, 0, -0.22],
  [4.7, 0.63, 0.02, -0.12],
  [5.8, 0.71, 0.08, -0.05],
  [6.25, 1.75, 0.24, 0.05],
  [7.3, 2.05, 0.27, 0.08],
  [7.8, 0.62, 0.05, 0.01],
  [8.5, 0.41, 0, 0],
  [9.9, 0.37, 0, 0],
  [10.6, 0.11, -2, -4.5],
  [11.3, OZ * 1.6, -8, -10],
  [12.0, OZ, -14, -13],
  [15.0, OZ * 0.92, -15, -13.5],
];
let camZ, camX, camY;
function buildCam() {
  const camT = CAM.map(k => k[0]);
  camZ = monotone(camT, CAM.map(k => Math.log(k[1])));
  camX = monotone(camT, CAM.map(k => k[2]));
  camY = monotone(camT, CAM.map(k => k[3]));
}
function camera(t) {
  const z = Math.exp(camZ(t)) * U;
  // idle life: slow drift so the frame never freezes
  const dx = Math.sin(t * 0.83 + 0.4) * U * 0.006, dy = Math.cos(t * 0.61) * U * 0.005;
  return { z, cx: camX(t), cy: camY(t), dx, dy };
}
function toScreen(cam, wx, wy) {
  return [W / 2 + (wx - cam.cx) * cam.z + cam.dx, H / 2 + (wy - cam.cy) * cam.z + cam.dy];
}

// ---------- Earth position + orbit ----------
const SUN = [-60, 0], ORB_R = 60;
const orbA = t => t < ORBIT0 ? 0 : -0.32 * ((Math.min(t, STOP0 + 0.4) - ORBIT0) / 2.0);
const earthPos = t => { const a = orbA(t); return [SUN[0] + ORB_R * Math.cos(a), SUN[1] + ORB_R * Math.sin(a)]; };

// ---------- globe data ----------
const TILT = 0.38;
function landNoise(x, y, z) {
  return Math.sin(3.1 * x + 1.3) * Math.sin(2.7 * y + 0.4) + 0.6 * Math.sin(4.3 * z + 2.1) * Math.cos(2.2 * x - 1.0)
       + 0.35 * Math.sin(7.1 * x + 5.3 * y + 0.7) + 0.25 * Math.sin(9.7 * z - 6.1 * y);
}
const CITIES = (() => {
  const r = rng(7), out = [];
  while (out.length < 16000) {
    const u = r() * 2 - 1, th = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
    const x = s * Math.cos(th), y = u, z = s * Math.sin(th);
    if (Math.abs(y) > 0.86) continue;
    const n = landNoise(x, y, z);
    if (n < 0.28) continue;
    const dens = 0.5 + 0.5 * Math.sin(11 * x + 7 * z) * Math.sin(9 * y + 3 * x);
    if (r() > 0.25 + 0.75 * dens * dens) continue;
    out.push([x, y, z, 0.35 + 0.65 * r() * r(), r()]);
  }
  return out;
})();
function rotPoint(p, rot) {
  const c = Math.cos(rot), s = Math.sin(rot);
  let x = p[0] * c + p[2] * s, z = -p[0] * s + p[2] * c, y = p[1];
  const ct = Math.cos(TILT), st = Math.sin(TILT);
  const y2 = y * ct - z * st, z2 = y * st + z * ct;
  return [x, -y2, z2]; // screen-y down
}
const spin = t => 0.6 + t * 0.045;

// precomputed lightning flashes: accelerating rhythm, positions on visible land
const FLASHES = (() => {
  const r = rng(44), out = [];
  for (let k = 0; k < LIGHTNING_N; k++) {
    const t = L0 + (L1 - L0) * Math.sqrt((k + 0.35) / LIGHTNING_N);
    let px, py;
    for (;;) {
      const c = CITIES[(r() * CITIES.length) | 0];
      const p = rotPoint(c, spin(t));
      if (p[2] > 0.25) { px = p[0]; py = p[1]; break; }
    }
    out.push({ t, x: px, y: py, seed: (r() * 1e9) | 0, size: 0.6 + r() * 0.7 });
  }
  return out;
})();
const BIRTH_PTS = (() => {
  // centre on the densest visible land, then pick 4 cities spread around it
  const vis = CITIES.map(c => rotPoint(c, spin(6.6))).filter(p => p[2] > 0.45 && Math.abs(p[0]) < 0.6 && Math.abs(p[1]) < 0.5);
  let best = vis[0], bn = -1;
  for (let i = 0; i < vis.length; i += 7) { const q = vis[i]; let n = 0; for (const p of vis) if (Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.1) n++; if (n > bn) { bn = n; best = q; } }
  const offs = [[-0.09, -0.05], [0.08, -0.07], [-0.05, 0.07], [0.1, 0.05]];
  return offs.map(o => { const w = [best[0] + o[0], best[1] + o[1]]; let b = null, bd = 1e9; for (const p of vis) { const d = Math.hypot(p[0] - w[0], p[1] - w[1]); if (d < bd) { bd = d; b = p; } } return [b[0], b[1]]; });
})();

// aim the surface push at the births
{
  const c = BIRTH_PTS.reduce((a, p) => [a[0] + p[0] / 4, a[1] + p[1] / 4], [0, 0]);
  CAM[8] = [6.25, 1.75, c[0] - 0.02, c[1] - 0.01];
  CAM[9] = [7.3, 2.05, c[0] + 0.02, c[1] + 0.02];
  buildCam();
}
// grain tiles
const GRAIN = [0, 1, 2, 3].map(i => {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'), im = g.createImageData(256, 256), r = rng(100 + i);
  for (let p = 0; p < im.data.length; p += 4) { const v = (r() * 255) | 0; im.data[p] = im.data[p + 1] = im.data[p + 2] = v; im.data[p + 3] = 255; }
  g.putImageData(im, 0, 0); return c;
});
const STARS = (() => { const r = rng(3), s = []; for (let i = 0; i < 520; i++) s.push([r(), r(), 0.3 + r() * r() * 1.6, r()]); return s; })();

// ---------- drawing helpers ----------
function glowDot(x, y, r, col, a) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, rgba(col, a)); g.addColorStop(0.25, rgba(col, a * 0.45)); g.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
}

function drawBackground(t) {
  ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = '#040405'; ctx.fillRect(0, 0, W, H);
  // breathing warm stage glow, dims when we leave for space
  const k = 1 - 0.8 * prog(t, 9.8, 11.0);
  const gx = W * (0.5 + 0.18 * Math.sin(t * 0.37)), gy = H * (0.55 + 0.1 * Math.cos(t * 0.29));
  const g = ctx.createRadialGradient(gx, gy, 0, gx, gy, U * 0.9);
  g.addColorStop(0, rgba([70, 38, 12], 0.55 * k * (0.85 + 0.15 * Math.sin(t * 2.1))));
  g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

function drawStars(t, cam) {
  const a = 0.25 + 0.75 * prog(t, 9.9, 11.2);
  const fade = t > STOP0 ? 1 - 0.75 * prog(t, STOP0, HIT) : 1;
  if (t < 2.4) return;
  const vis = prog(t, 2.6, 3.6) * a * fade;
  // parallax: stars drift slightly with the camera centre
  const ox = -cam.cx * 0.6 * U * 0.004, oy = -cam.cy * 0.6 * U * 0.004;
  for (const s of STARS) {
    const x = ((s[0] * W + ox + t * 6) % W + W) % W, y = ((s[1] * H + oy) % H + H) % H;
    const tw = 0.6 + 0.4 * Math.sin(t * 3 + s[3] * 40);
    ctx.fillStyle = `rgba(220,230,255,${0.55 * vis * tw * s[2] / 1.9})`;
    ctx.fillRect(x, y, s[2], s[2]);
  }
}

function drawGlobe(t, cam, alpha) {
  const E = earthPos(t);
  const [cx, cy] = toScreen(cam, E[0], E[1]);
  const r = cam.z;
  if (alpha <= 0) return { cx, cy, r };
  if (cx + r * 1.3 < 0 || cx - r * 1.3 > W || cy + r * 1.3 < 0 || cy - r * 1.3 > H) return { cx, cy, r };
  ctx.save(); ctx.globalAlpha = alpha;
  if (r < 7) {
    ctx.globalCompositeOperation = 'lighter';
    glowDot(cx, cy, 26, ICE, 0.35);
    glowDot(cx, cy, 7, [210, 235, 255], 0.9);
    ctx.restore(); return { cx, cy, r };
  }
  // outer atmosphere glow
  const ag = ctx.createRadialGradient(cx, cy, r * 0.96, cx, cy, r * 1.12);
  ag.addColorStop(0, rgba(ICE, 0.32)); ag.addColorStop(1, rgba(ICE, 0));
  ctx.fillStyle = ag; ctx.beginPath(); ctx.arc(cx, cy, r * 1.12, 0, Math.PI * 2); ctx.fill();
  // night disc
  const dg = ctx.createRadialGradient(cx + r * 0.2, cy + r * 0.25, r * 0.1, cx, cy, r);
  dg.addColorStop(0, '#0b1222'); dg.addColorStop(1, '#03060c');
  ctx.fillStyle = dg; ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.clip();
  // sunlit crescent on the left limb (sun sits to the left in the orbit shot)
  const cg = ctx.createRadialGradient(cx + r * 0.55, cy - r * 0.05, r * 0.98, cx + r * 0.55, cy - r * 0.05, r * 1.6);
  cg.addColorStop(0, 'rgba(0,0,0,0)'); cg.addColorStop(0.35, 'rgba(60,110,170,0.35)'); cg.addColorStop(1, 'rgba(170,215,255,0.9)');
  ctx.fillStyle = cg; ctx.fillRect(cx - r, cy - r, r * 2, r * 2);
  // city lights
  ctx.globalCompositeOperation = 'lighter';
  const rot = spin(t), sz = clamp(r * 0.0035, 1.0, 3.2);
  for (const c of CITIES) {
    const p = rotPoint(c, rot);
    if (p[2] <= 0.02) continue;
    const x = cx + p[0] * r, y = cy + p[1] * r;
    if (x < -10 || x > W + 10 || y < -10 || y > H + 10) continue;
    const day = clamp((p[0] + 0.55) * 1.6); // fade cities into the lit limb
    const a = c[3] * Math.pow(p[2], 0.6) * day;
    const col = c[4] > 0.8 ? [255, 236, 200] : [255, 186 + c[4] * 40, 96 + c[4] * 50];
    ctx.fillStyle = rgba(col, a * 0.9);
    const s = sz * (0.7 + c[3]);
    ctx.fillRect(x - s / 2, y - s / 2, s, s);
    if (r > 900 && c[3] > 0.55) { ctx.fillStyle = rgba(col, a * 0.10); ctx.beginPath(); ctx.arc(x, y, s * 2.6, 0, 6.283); ctx.fill(); }
  }
  ctx.restore();
  // crisp rim
  ctx.globalCompositeOperation = 'lighter';
  ctx.strokeStyle = rgba(ICE, 0.75); ctx.lineWidth = Math.max(1.5, r * 0.006);
  ctx.shadowColor = rgba(ICE, 0.9); ctx.shadowBlur = Math.min(40, r * 0.04);
  ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke();
  ctx.shadowBlur = 0;
  ctx.restore();
  return { cx, cy, r };
}

// ECG signal: baseline with P/QRS/T around each heartbeat
function ecg(s) {
  let v = 0;
  for (const hb of HEART) {
    const d = s - hb;
    v += 0.12 * Math.exp(-Math.pow((d + 0.16) / 0.035, 2));
    v -= 0.18 * Math.exp(-Math.pow((d + 0.03) / 0.012, 2));
    v += 1.0 * Math.exp(-Math.pow(d / 0.014, 2));
    v -= 0.32 * Math.exp(-Math.pow((d - 0.03) / 0.014, 2));
    v += 0.22 * Math.exp(-Math.pow((d - 0.24) / 0.06, 2));
  }
  return v;
}

function drawECG(t, cam) {
  if (t > 3.45) return;
  const yLine = H / 2;
  const headX = W * (PORTRAIT ? 0.82 : 0.76);
  const win = 1.7; // seconds of history across the head's left side
  const pxPerS = headX / win * 1.08;
  const m = eio(prog(t, 2.45, 3.35)); // morph line -> horizon
  const g = drawECG.globe; // globe at this frame (screen)
  const amp = U * (PORTRAIT ? 0.2 : 0.165) * (1 - 0.35 * prog(t, 1.6, 2.6));
  const pts = [];
  const N = 260;
  for (let i = 0; i <= N; i++) {
    const x = lerp(-W * 0.12, W * 1.12, i / N);
    let sx = x, sy, a = 1;
    if (x <= headX) {
      const s = t - (headX - x) / pxPerS;
      sy = yLine - ecg(s) * amp;
      a = clamp(1 - (headX - x) / (headX * 1.05)) * 0.8 + 0.2;
    } else {
      sy = yLine; a = 0.2 * (1 - m) + m; // ahead of the head: faint until morph
    }
    if (m > 0 && g) {
      const th = clamp((x - g.cx) / g.r, -1.4, 1.4);
      const ax = g.cx + g.r * Math.sin(th), ay = g.cy - g.r * Math.cos(th);
      sx = lerp(sx, ax, m); sy = lerp(sy, ay, m); a = lerp(a, 1, m);
    }
    pts.push([sx, sy, a]);
  }
  const fadeOut = 1 - prog(t, 3.1, 3.45);
  const col = mix3(AMBER, ICE, m);
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  for (const pass of [[U * 0.018, 0.16, 30], [U * 0.006, 0.55, 12], [U * 0.0022, 1.0, 0]]) {
    ctx.lineWidth = pass[0]; ctx.shadowBlur = pass[2]; ctx.shadowColor = rgba(col, 0.9);
    const c = pass[1] === 1 ? mix3(col, [255, 248, 235], 0.6) : col;
    const gr = ctx.createLinearGradient(-W * 0.12, 0, W * 1.12, 0);
    for (let i = 0; i <= N; i += 13) gr.addColorStop(i / N, rgba(c, pass[1] * pts[i][2] * fadeOut));
    ctx.strokeStyle = gr; ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i <= N; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.stroke();
  }
  ctx.shadowBlur = 0;
  // the head: brightest point in frame
  if (m < 0.9) {
    const hy = yLine - ecg(t) * amp;
    const hp = m > 0 && g ? [lerp(headX, g.cx + g.r * Math.sin(clamp((headX - g.cx) / g.r, -1.4, 1.4)), m), lerp(hy, g.cy - g.r * Math.cos(clamp((headX - g.cx) / g.r, -1.4, 1.4)), m)] : [headX, hy];
    const beat = Math.max(...HEART.map(h => Math.exp(-Math.pow((t - h) / 0.08, 2))));
    glowDot(hp[0], hp[1], U * (0.06 + 0.06 * beat), AMBER, 0.55 * (1 - m) * fadeOut);
    glowDot(hp[0], hp[1], U * 0.012, [255, 250, 240], 1 * (1 - m));
  }
  ctx.restore();
}

function drawLightning(t, g) {
  if (t < L0 - 0.1 || t > L1 + 0.6) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const f of FLASHES) {
    const d = t - f.t;
    if (d < 0 || d > 0.35) continue;
    const env = d < 0.02 ? d / 0.02 : Math.exp(-(d - 0.02) * 14) * (1 + 0.6 * Math.sin(d * 120) * Math.exp(-d * 20));
    const x = g.cx + f.x * g.r, y = g.cy + f.y * g.r;
    glowDot(x, y, g.r * 0.22 * f.size, [170, 200, 255], 0.5 * env);
    glowDot(x, y, g.r * 0.07 * f.size, [235, 244, 255], 0.9 * env);
    glowDot(x, y, g.r * 0.015, [255, 255, 255], env);
    // jagged bolt
    const r = rng(f.seed);
    ctx.strokeStyle = `rgba(235,245,255,${0.9 * env})`; ctx.lineWidth = Math.max(1.5, g.r * 0.005);
    ctx.beginPath(); let bx = x, by = y - g.r * 0.04 * f.size; ctx.moveTo(bx, by);
    for (let i = 0; i < 5; i++) { bx += (r() - 0.5) * g.r * 0.04; by += g.r * 0.026 * f.size; ctx.lineTo(bx, by); }
    ctx.stroke();
  }
  ctx.restore();
}

function drawBirths(t, cam) {
  if (t < BIRTHS[0] - 0.05 || t > 8.6) return;
  const fade = 1 - prog(t, 7.6, 8.5);
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  BIRTHS.forEach((bt, i) => {
    const d = t - bt; if (d < 0) return;
    const [x, y] = toScreen(cam, BIRTH_PTS[i][0], BIRTH_PTS[i][1]);
    const pop = eback(clamp(d / 0.22));
    const breathe = 1 + 0.08 * Math.sin(t * 5 + i);
    glowDot(x, y, U * 0.09 * pop * breathe, [255, 196, 110], 0.6 * fade);
    glowDot(x, y, U * 0.016 * pop, [255, 246, 225], 1.0 * fade);
    // expanding ring (border, never a filled disc)
    const rk = clamp(d / 0.9);
    if (rk < 1) {
      ctx.strokeStyle = rgba(AMBER, 0.85 * (1 - rk) * fade); ctx.lineWidth = U * 0.004 * (1 - rk) + 1;
      ctx.beginPath(); ctx.arc(x, y, U * (0.02 + 0.14 * eout(rk)), 0, Math.PI * 2); ctx.stroke();
    }
  });
  ctx.restore();
}

// light comet looping the planet (3D inclined circle, occluded behind the globe)
const INC = 0.32, LR = 1.38;
const loopPhase = t => Math.PI * 2 * LOOPS * eio(prog(t, LOOP0, LOOP1));
function cometPos(phi) { return [LR * Math.cos(phi), LR * Math.sin(phi) * Math.sin(INC), LR * Math.sin(phi) * Math.cos(INC)]; }
function drawComet(t, cam, g, pass) {
  if (t < LOOP0 - 0.2 || t > LOOP1 + 1.4) return;
  const ph = loopPhase(t);
  const vis = prog(t, LOOP0 - 0.2, LOOP0 + 0.1) * (1 - prog(t, LOOP1 + 0.3, LOOP1 + 1.3));
  const speed = Math.abs(loopPhase(t + 1 / 60) - loopPhase(t - 1 / 60)) * 30;
  const tail = clamp(0.5 + speed * 0.085, 0.5, Math.PI * 1.95);
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  const N = 90;
  for (let i = 0; i < N; i++) {
    const k0 = i / N, k1 = (i + 1) / N;
    const p0 = cometPos(ph - tail * (1 - k0)), p1 = cometPos(ph - tail * (1 - k1));
    const front = p0[2] < 0; // z<0 => toward viewer (in front)
    const behind = !front && Math.hypot(p0[0], p0[1]) < 1;
    if (pass === 'back' && !behind) continue;
    if (pass === 'front' && behind) continue;
    const a = Math.pow(k1, 1.6) * vis;
    ctx.strokeStyle = rgba(ICE, 0.45 * a); ctx.lineWidth = U * 0.02 * k1;
    ctx.beginPath(); ctx.moveTo(g.cx + p0[0] * g.r, g.cy + p0[1] * g.r); ctx.lineTo(g.cx + p1[0] * g.r, g.cy + p1[1] * g.r); ctx.stroke();
    ctx.strokeStyle = `rgba(245,252,255,${0.95 * a})`; ctx.lineWidth = U * 0.005 * k1 + 0.8;
    ctx.stroke();
  }
  const hp = cometPos(ph);
  const hb = !(hp[2] < 0) && Math.hypot(hp[0], hp[1]) < 1;
  if ((pass === 'back') === hb) {
    glowDot(g.cx + hp[0] * g.r, g.cy + hp[1] * g.r, U * 0.07, ICE, 0.6 * vis);
    glowDot(g.cx + hp[0] * g.r, g.cy + hp[1] * g.r, U * 0.013, [255, 255, 255], vis);
  }
  ctx.restore();
}

function drawOrbit(t, cam) {
  if (t < ORBIT0 - 0.2) return;
  const fade = 1 - 0.85 * prog(t, STOP0, HIT) - 0.15 * prog(t, HIT, HIT + 0.5);
  const vis = prog(t, ORBIT0 + 0.2, 11.0) * fade;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  // sun at the edge of frame
  const [sx, sy] = toScreen(cam, SUN[0], SUN[1]);
  const sr = 26 * cam.z;
  glowDot(sx, sy, sr * 2.6, [255, 160, 60], 0.5 * vis);
  glowDot(sx, sy, sr * 0.9, [255, 236, 200], 0.9 * vis);
  // faint full orbit for scale
  ctx.strokeStyle = `rgba(255,220,170,${0.09 * vis})`; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.arc(sx, sy, ORB_R * cam.z, 0, Math.PI * 2); ctx.stroke();
  // amber trail of travelled arc
  const a1 = orbA(t);
  if (a1 < 0) {
    const steps = 60;
    for (let i = 0; i < steps; i++) {
      const k0 = i / steps, k1 = (i + 1) / steps;
      const b0 = lerp(0, a1, k0), b1 = lerp(0, a1, k1);
      const [x0, y0] = toScreen(cam, SUN[0] + ORB_R * Math.cos(b0), SUN[1] + ORB_R * Math.sin(b0));
      const [x1, y1] = toScreen(cam, SUN[0] + ORB_R * Math.cos(b1), SUN[1] + ORB_R * Math.sin(b1));
      ctx.strokeStyle = rgba(AMBER, 0.85 * Math.pow(k1, 1.4) * fade); ctx.lineWidth = U * 0.005 * (0.3 + k1);
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    }
  }
  ctx.restore();
}

// ---------- type ----------
const HEAD = 'Brico', LABEL = 'Inter';
function fontPx(k) { return Math.round(U * k); }
// segments: [text, colorArray]
function measureLine(segs, size, family, weight, spacing) {
  ctx.font = `${weight} ${size}px ${family}`; ctx.letterSpacing = spacing + 'px';
  return segs.reduce((w, s) => w + ctx.measureText(s[0]).width, 0);
}
// Mask rise in (alpha over first 35%), hold, blur + tracking exit in place.
function drawText(t, o) {
  const { t0, t1, lines, size, family = HEAD, weight = 800, x, y, align = 'left', lh = 1.0, rise = 0.42, exit = 0.3, track = -0.02 } = o;
  if (t < t0 || t > t1) return null;
  const inK = clamp((t - t0) / rise), outK = clamp((t - (t1 - exit)) / exit);
  const sp = size * track + outK * size * 0.04;
  let bounds = null;
  lines.forEach((segs, li) => {
    const lk = clamp((t - t0 - li * 0.07) / rise);
    const e = eout5(lk), a = clamp(lk / 0.35) * (1 - outK);
    if (a <= 0) return;
    const w = measureLine(segs, size, family, weight, sp);
    let lx = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
    const base = y + li * size * lh;
    ctx.save();
    ctx.beginPath(); ctx.rect(0, base - size * 1.05, W, size * 1.35); ctx.clip();
    const dy = (1 - e) * size * 0.75;
    ctx.globalAlpha = a; ctx.filter = outK > 0 ? `blur(${(outK * 9).toFixed(2)}px)` : 'none';
    ctx.textBaseline = 'alphabetic';
    for (const s of segs) {
      ctx.fillStyle = rgba(s[1], 1);
      ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = size * 0.25;
      ctx.fillText(s[0], lx, base + dy);
      lx += ctx.measureText(s[0]).width;
    }
    ctx.restore();
    bounds = { endX: lx, base };
  });
  return bounds;
}
const fmtCount = (v, dec) => dec ? v.toFixed(dec) : String(Math.round(v));

function drawCounter(t, o) {
  // big number + small label; number counts with an ease-out tied to the event
  const { t0, t1, value, label, x, y, align = 'left', size, color = INK, unit = '', labelSize = 0.042 } = o;
  drawText(t, { t0, t1, lines: [[[value + unit, color]]], size, x, y, align, rise: 0.3, track: -0.04 });
  drawText(t, { t0: t0 + 0.12, t1, lines: [[[label, [200, 196, 190]]]], size: fontPx(labelSize), family: LABEL, weight: 700, x: align === 'left' ? x + size * 0.04 : x, y: y + fontPx(labelSize) * 1.6, align, rise: 0.35, track: 0.01 });
}

function typeLayer(t) {
  const P = PORTRAIT;
  // 1 — hook, type as hero
  if (P) drawText(t, { t0: 0.0, t1: 1.5, lines: [[['ONE', INK]], [['SECOND.', AMBER]]], size: fontPx(0.2), x: W / 2, y: H * 0.27, align: 'center', rise: 0.22, lh: 0.95 });
  else drawText(t, { t0: 0.0, t1: 1.5, lines: [[['ONE ', INK], ['SECOND.', AMBER]]], size: fontPx(0.2), x: W / 2, y: H * 0.27, align: 'center', rise: 0.22 });
  // 2 — heart, smaller and below the line
  if (P) drawText(t, { t0: 1.55, t1: 2.75, lines: [[['Your heart', INK]], [['beats ', INK], ['once.', AMBER]]], size: fontPx(0.105), x: W / 2, y: H * 0.68, align: 'center', lh: 1.08 });
  else drawText(t, { t0: 1.55, t1: 2.75, lines: [[['Your heart beats ', INK], ['once.', AMBER]]], size: fontPx(0.095), x: W / 2, y: H * 0.72, align: 'center' });
  // 3 — lightning counter
  {
    const lit = FLASHES.filter(f => f.t <= t).length;
    if (P) drawCounter(t, { t0: 3.62, t1: 5.95, value: fmtCount(lit), label: 'lightning strikes', x: W / 2, y: H * 0.2, align: 'center', size: fontPx(0.3) });
    else drawCounter(t, { t0: 3.62, t1: 5.95, value: fmtCount(lit), label: 'lightning strikes', x: W * 0.06, y: H * 0.3, size: fontPx(0.3) });
  }
  // 4 — births
  {
    const n = BIRTHS.filter(b => b <= t).length;
    if (P) drawCounter(t, { t0: 6.0, t1: 7.5, value: String(Math.max(1, n)), label: 'people are born', x: W / 2, y: H * 0.8, align: 'center', size: fontPx(0.3), color: AMBER });
    else drawCounter(t, { t0: 6.0, t1: 7.5, value: String(Math.max(1, n)), label: 'people are born', x: W * 0.94, y: H * 0.78, align: 'right', size: fontPx(0.3), color: AMBER });
  }
  // 5 — light loops
  {
    const v = LOOPS * eio(prog(t, LOOP0, LOOP1));
    if (P) drawCounter(t, { t0: 7.65, t1: 9.95, value: v.toFixed(1), unit: '×', label: 'light circles Earth', x: W / 2, y: H * 0.17, align: 'center', size: fontPx(0.26), color: ICE });
    else drawCounter(t, { t0: 7.65, t1: 9.95, value: v.toFixed(1), unit: '×', label: 'light circles Earth', x: W * 0.05, y: H * 0.26, size: fontPx(0.24), color: ICE });
  }
  // 6 — orbit distance
  {
    const v = 30 * eout(prog(t, 10.2, 11.8));
    if (P) drawCounter(t, { t0: 10.25, t1: 11.95, value: fmtCount(v), unit: ' km', label: 'Earth moves around the Sun', x: W / 2, y: H * 0.74, align: 'center', size: fontPx(0.2) });
    else drawCounter(t, { t0: 10.25, t1: 11.95, value: fmtCount(v), unit: ' km', label: 'Earth moves around the Sun', x: W * 0.06, y: H * 0.78, size: fontPx(0.2) });
  }
}

// final line layout: returns period centre and text placement
function finalLayout() {
  const size = fontPx(PORTRAIT ? 0.215 : 0.185);
  const lines = PORTRAIT ? ['Make it', 'count'] : ['Make it count'];
  const sp = size * -0.03;
  ctx.font = `800 ${size}px ${HEAD}`; ctx.letterSpacing = sp + 'px';
  const dotGap = size * 0.06, dotR = size * 0.085;
  const widths = lines.map((l, i) => ctx.measureText(l).width + (i === lines.length - 1 ? dotGap + dotR * 2 : 0));
  const lh = size * 0.98;
  const top = H / 2 - (lines.length - 1) * lh / 2 + size * 0.34;
  const lastW = widths[widths.length - 1];
  const lastX = W / 2 - lastW / 2;
  const lastBase = top + (lines.length - 1) * lh;
  const textEnd = lastX + ctx.measureText(lines[lines.length - 1]).width;
  return { size, lines, widths, lh, top, sp, dot: [textEnd + dotGap + dotR, lastBase - dotR * 1.02], dotR };
}

function finalLayer(t, cam) {
  if (t < STOP0) return;
  const L = finalLayout();
  // Earth dot glides from its orbit position to the full stop (one move), lands on the hit
  const E = earthPos(STOP0);
  const camS = camera(STOP0);
  const p0 = toScreen(camS, E[0], E[1]);
  const k = eio(prog(t, STOP0, HIT));
  const settle = 1 + 0.075 * eio(prog(t, HIT, END)); // keep the end card alive // slow push on the type
  const px = lerp(p0[0], L.dot[0], k), py = lerp(p0[1], L.dot[1], k);
  const sx = (x) => W / 2 + (x - W / 2) * settle, sy = (y) => H / 2 + (y - H / 2) * settle;
  // text rises around the arriving dot
  ctx.save();
  L.lines.forEach((line, i) => {
    const lk = clamp((t - HIT - i * 0.06) / 0.34), e = eout5(lk), a = clamp(lk / 0.35);
    if (a <= 0) return;
    const base = L.top + i * L.lh;
    const x = W / 2 - L.widths[i] / 2;
    ctx.save();
    ctx.beginPath(); ctx.rect(0, sy(base - L.size * 1.05), W, L.size * 1.4 * settle); ctx.clip();
    ctx.translate(W / 2, H / 2); ctx.scale(settle, settle); ctx.translate(-W / 2, -H / 2);
    ctx.globalAlpha = a; ctx.font = `800 ${L.size}px ${HEAD}`; ctx.letterSpacing = L.sp + 'px';
    ctx.fillStyle = rgba(INK, 1); ctx.fillText(line, x, base + (1 - e) * L.size * 0.7);
    ctx.restore();
  });
  // light -> ink: the dot cools from amber glow into the printed full stop
  const cool = eio(prog(t, HIT + 0.05, HIT + 0.8));
  const dx = t < HIT ? px : sx(L.dot[0]), dy = t < HIT ? py : sy(L.dot[1]);
  const r = lerp(Math.max(6, camS.z), L.dotR * (t < HIT ? 1 : settle), k);
  ctx.globalCompositeOperation = 'lighter';
  glowDot(dx, dy, r * (5 - 2.5 * cool) * (1 + 0.06 * Math.sin(t * 4)), AMBER, 0.5 * (1 - cool * 0.75));
  ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = rgba(mix3([255, 214, 150], INK, cool), 1);
  ctx.beginPath(); ctx.arc(dx, dy, r, 0, Math.PI * 2); ctx.fill();
  // source line
  const sa = prog(t, 13.3, 13.9) * 0.5;
  if (sa > 0) {
    ctx.font = `400 ${fontPx(PORTRAIT ? 0.021 : 0.018)}px ${LABEL}`; ctx.letterSpacing = '0.5px';
    ctx.fillStyle = `rgba(200,196,190,${sa})`; ctx.textAlign = 'center';
    const src = PORTRAIT ? ['Sources: NOAA · UN WPP 2024', 'light 299,792 km/s ÷ 40,075 km · Earth orbit 29.8 km/s'] : ['Sources: NOAA · UN WPP 2024 · light 299,792 km/s ÷ 40,075 km · Earth orbit 29.8 km/s'];
    src.forEach((l, i) => ctx.fillText(l, W / 2, H - U * (PORTRAIT ? 0.2 : 0.06) + i * fontPx(0.03)));
    ctx.textAlign = 'left';
  }
  ctx.restore();
}

function finishing(t) {
  // vignette
  const v = ctx.createRadialGradient(W / 2, H / 2, U * 0.35, W / 2, H / 2, Math.hypot(W, H) * 0.62);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  // fine grain
  ctx.save(); ctx.globalAlpha = 0.045; ctx.globalCompositeOperation = 'overlay';
  const g = GRAIN[Math.floor(t * 30) % 4];
  const ox = (Math.floor(t * 30) * 37) % 256, oy = (Math.floor(t * 30) * 91) % 256;
  for (let x = -ox; x < W; x += 256) for (let y = -oy; y < H; y += 256) ctx.drawImage(g, x, y);
  ctx.restore();
}

function renderFrame(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.filter = 'none'; ctx.shadowBlur = 0; ctx.letterSpacing = '0px';
  const cam = camera(t);
  drawBackground(t);
  drawStars(t, cam);
  const globeA = t < 2.2 ? 0 : prog(t, 2.2, 2.9) * (t > STOP0 ? 1 - prog(t, STOP0, STOP0 + 0.15) : 1);
  drawOrbit(t, cam);
  // globe geometry for this frame (also used by the ECG morph)
  const E = earthPos(t); const [gx, gy] = toScreen(cam, E[0], E[1]);
  const gGeom = { cx: gx, cy: gy, r: cam.z };
  drawComet(t, cam, gGeom, 'back');
  drawGlobe(t, cam, globeA);
  drawLightning(t, gGeom);
  drawBirths(t, cam);
  drawComet(t, cam, gGeom, 'front');
  drawECG.globe = gGeom; drawECG(t, cam);
  typeLayer(t);
  finalLayer(t, cam);
  finishing(t);
}

// sound cues for the mixer (seconds, pan -1..1)
function cues() {
  return {
    lightning: FLASHES.map(f => ({ t: f.t, pan: clamp(f.x, -1, 1), size: f.size })),
    births: BIRTHS,
  };
}

window.renderFrame = renderFrame;
window.timeFrame = t => { const a = performance.now(); renderFrame(t); return performance.now() - a; };
window.cues = cues;
window.ready = Promise.all([
  document.fonts.load(`800 100px ${HEAD}`), document.fonts.load(`700 40px ${LABEL}`), document.fonts.load(`400 40px ${LABEL}`),
]).then(() => document.fonts.ready).then(() => { if (!params.has('static')) renderFrame(parseFloat(params.get('t') || '0.3')); return true; });
