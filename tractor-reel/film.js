// «Cuatro arreglos» (versión vertical 9:16 para Reels) — la historia del tractor como una lámina de cuaderno de campo pintada a la acuarela.
// Todo es función pura de t. Los trazos se construyen en init() con semillas fijas; lo terminado se cachea en sprites.
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
window.DUR = 45;

// ---------- línea de tiempo (única fuente: el mezclador lee window.EV) ----------
// [id, inicio, duración, texto en pantalla]  · duraciones medidas de voices/dur.json
const VO = [
  ['v1', 0.6, 3.64, '¿Cómo se volvió el tractor la máquina más resistente del campo?'],
  ['v2', 5.0, 5.175, 'Hacia 1910 vibraba sobre ruedas de hierro, y muchos no duraban una temporada.'],
  ['v3', 10.8, 4.11, 'Si el arado chocaba con una piedra, volcaba hacia atrás, sobre el conductor.'],
  ['v4', 16.6, 4.344, 'La respuesta no fue hacer piezas más grandes. Fue corregir cuatro fallos.'],
  ['v5', 22.4, 4.131, 'Un enganche de tres puntos, que convierte el tirón en peso sobre las ruedas.'],
  ['v6', 27.2, 3.064, 'Filtros que atrapan el polvo antes de que raye el motor.'],
  ['v7', 30.9, 3.384, 'Una toma de fuerza, que lleva el giro a la máquina sin correas.'],
  ['v8', 34.9, 3.107, 'Y neumáticos de baja presión, que no castigan la tierra.'],
  ['v9', 39.6, 3.337, 'Cuatro arreglos. Una máquina que no tiene derecho a romperse.'],
];
const T = {
  q0: .15,          // la pluma escribe la pregunta
  head: 4.4,        // la pregunta sube a cabecera
  old: 4.7,         // empieza a pintarse el tractor de 1910
  roll: 8.2,        // arranca
  hit: 12.45,       // el arado choca con la piedra
  tip0: 12.6,       // empieza a levantarse
  fall: 14.2,       // cae
  land: 14.75,      // golpe
  mist: 15.15,      // la niebla lo borra
  txt1: 17.2,       // «no fueron piezas más grandes»
  txt2: 18.9,       // «cuatro fallos»
  mod: 20.5,        // se pinta el tractor moderno
  f1: 22.4, f2: 27.2, f3: 30.9, f4: 34.9,   // los cuatro arreglos
  back: 38.1,       // vuelta al plano completo (casi silencio)
  seal: 39.2,       // sello
  lift: 43.0,       // último trazo, que queda sin terminar
};

// ---------- paleta ----------
const OCHRE = '#d1a873', DUST = '#e3c9a0', IRON = '#5a4334', IRON2 = '#7b5b43', OLDB = '#8f8c7c', SKIN = '#b08a6c';
const SAGE = '#7f9a6c', SAGE2 = '#5d7850', TYRE = '#3d3833', STRAW = '#d6bf78', GLASS = '#b6c5c3', FIELD = '#c7bd88', STEEL = '#7d8b90';
const ACC = '#c8442a';
// pantalla vertical; zona segura de Reels: arriba 14 %, abajo 35 %, lados 6 % → texto en y 270–1250, x 65–1015
const SW = 1080, SH = 1920, CX = 540, CY = 760;

// ---------- helpers de trazo ----------
const arcPts = (cx, cy, r, a0, a1, n = 24) => { const o = []; for (let i = 0; i <= n; i++) { const a = lerp(a0, a1, i / n); o.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } return o; };
function ring(S, cx, cy, r, w, col, o = {}) {      // un aro en 3 arcos solapados
  const k = o.k ?? 3, st = rnd(0, 6.28);
  for (let i = 0; i < k; i++) { const a0 = st + i * 2 * Math.PI / k - .25, a1 = a0 + 2 * Math.PI / k + .4; S.push(mk(arcPts(cx, cy, r, a0, a1, 22), w, col, { prof: 'even', a: o.a ?? .9, nb: o.nb, rough: o.rough ?? .18 })); }
}
const line = (S, x0, y0, x1, y1, w, col, o = {}) => S.push(mk(qcurve(x0, y0, x1, y1, o.bend ?? rnd(-3, 3), o.n ?? 10), w, col, { prof: o.prof || 'even', a: o.a ?? .9, nb: o.nb, rough: o.rough }));
function fillRect(S, x0, y0, x1, y1, w, col, a = .7) {   // un relleno con pasadas horizontales
  for (let y = y0 + w / 2; y <= y1 - w / 3; y += w * .5) line(S, x0 + rnd(-6, 6), y, x1 + rnd(-6, 6), y + rnd(-3, 3), w * 1.15, col, { a: a * .8, bend: rnd(-3, 3), nb: 2, rough: .3 });
}
function dab(S, cx, cy, r, col, a = .9, n = 5) { for (let i = 0; i < n; i++) { const ang = i / n * Math.PI * 2 + rnd(-.3, .3); S.push(mk(qcurve(cx + Math.cos(ang) * r * .35, cy + Math.sin(ang) * r * .35, cx - Math.cos(ang) * r * .4, cy - Math.sin(ang) * r * .4, rnd(-2, 2), 5), r * 1.1, col, { prof: 'leaf', a, nb: 0, rough: .3 })); } }
function spr(L) { return { L, s: sprite(L) }; }
function paint(G, p, x = 0, y = 0) {       // pinta un grupo hasta p; terminado, dibuja su sprite
  if (p <= 0) return;
  if (p >= 1) ctx.drawImage(G.s.cv, x + G.s.x0, y + G.s.y0);
  else { ctx.save(); ctx.translate(x, y); drawList(ctx, G.L, p); ctx.restore(); }
}
const fade2 = (t, a, b, fi = .5, fo = .5) => ss(seg(t, a, a + fi)) * (1 - ss(seg(t, b - fo, b)));

// ---------- cámara ----------
// mundo A (1910, suelo y=780) y mundo B (hoy, suelo y=800), ambos en coordenadas de 1920×1080
const TX = monotone([[0, 520], [T.roll, 520], [T.hit, 1060], [99, 1060]]);       // eje trasero del tractor de 1910
const camA = t => {
  const push = eio(seg(t, T.tip0, T.land));
  return { x: lerp(TX(t) + 40, TX(t) + 60, push), y: lerp(560, 520, push), z: lerp(1.15, 1.2, push) };
};
const KB = [ // [t, cx, cy, z]  pull-back al pintarse, push a cada arreglo, vuelta a la lámina
  [T.mod - .4, 964, 590, .95], [T.f1 - .2, 964, 590, .88],
  [T.f1 + .9, 620, 560, 1.45], [T.f2 - .6, 620, 560, 1.47],
  [T.f2 + .5, 1100, 560, 1.5], [T.f3 - .6, 1100, 560, 1.52],
  [T.f3 + .5, 620, 600, 1.45], [T.f4 - .6, 620, 600, 1.47],
  [T.f4 + .5, 850, 620, 1.2], [T.back, 850, 620, 1.22],
  [T.seal + .2, 964, 590, .86], [45, 964, 590, .88],
];
const kbx = monotone(KB.map(k => [k[0], k[1]])), kby = monotone(KB.map(k => [k[0], k[2]])), kbz = monotone(KB.map(k => [k[0], k[3]]));
const camB = t => ({ x: kbx(t), y: kby(t), z: kbz(t) });
let CAM = { x: 960, y: 540, z: 1 };
const W2S = (x, y) => [(x - CAM.x) * CAM.z + CX, (y - CAM.y) * CAM.z + CY];
function shake(t) { const k = seg(t, T.land, T.land + .45); if (k <= 0 || k >= 1) return [0, 0]; const a = (1 - k) * 11; return [Math.sin(t * 90) * a, Math.cos(t * 71) * a * .7]; }
function applyCam(t) { const [sx, sy] = shake(t); ctx.setTransform(CAM.z, 0, 0, CAM.z, CX - CAM.x * CAM.z + sx, CY - CAM.y * CAM.z + sy); }

// ---------- texto: notas a mano, líneas guía, registro para readcheck ----------
let COLLECT = null;
function reg(id, text, x0, y0, x1, y1, pass) { if (COLLECT) COLLECT.push({ id, text, x0: Math.round(x0), y0: Math.round(y0), x1: Math.round(x1), y1: Math.round(y1), ...(pass ? { pass: true } : {}) }); }
function hand(id, txt, x, y, p, o = {}) {
  if (p <= 0) return;
  ctx.save(); ctx.font = `${o.w || 500} ${o.size || 40}px Caveat`; ctx.textAlign = o.align || 'left'; ctx.textBaseline = 'middle';
  const w = ctx.measureText(txt).width, x0 = o.align === 'right' ? x - w : o.align === 'center' ? x - w / 2 : x;
  reg(id, txt, x0, y - (o.size || 40) * .6, x0 + w, y + (o.size || 40) * .6);
  ctx.beginPath(); ctx.rect(x0 - 8, y - 60, (w + 16) * eo(p), 120); ctx.clip();
  ctx.shadowColor = rgba(PAPER, .95); ctx.shadowBlur = 12; ctx.fillStyle = rgba(o.col || INK, o.a ?? .9); ctx.fillText(txt, x, y); ctx.fillText(txt, x, y);
  ctx.restore();
}
function leader(x0, y0, x1, y1, p, bend = 20, a = .75) {
  if (p <= 0) return;
  const pts = qcurve(x0, y0, x1, y1, bend, 16), m = Math.max(1, Math.round(16 * clamp(p)));
  ctx.beginPath(); for (let i = 0; i <= m; i++) i ? ctx.lineTo(pts[i][0], pts[i][1]) : ctx.moveTo(pts[i][0], pts[i][1]);
  ctx.strokeStyle = rgba(INK, a); ctx.lineWidth = 1.8; ctx.lineCap = 'round'; ctx.stroke();
  if (p >= 1) { ctx.beginPath(); ctx.arc(x1, y1, 3.2, 0, 7); ctx.fillStyle = rgba(INK, a); ctx.fill(); }
}
// nota anclada a un punto del mundo: (dx, dy) es el desplazamiento de la etiqueta en pantalla
function note(id, t, t0, t1, wx, wy, dx, dy, txt, o = {}) {
  const f = 1 - ss(seg(t, t1 - .45, t1)); if (t < t0 || f <= 0) return;
  const [ax, ay] = W2S(wx, wy);
  // la etiqueta queda fija en pantalla (calculada con la cámara de o.ref); solo la línea guía sigue al punto
  let lx = ax + dx, ly = ay + dy;
  if (o.ref !== undefined) { const keep = CAM; CAM = (o.camf || camB)(o.ref); const [rx, ry] = W2S(wx, wy); CAM = keep; lx = rx + dx; ly = ry + dy; }
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = f;
  ctx.font = `500 ${o.size || 40}px Caveat`; const tw = ctx.measureText(txt).width;
  const sx = o.align === 'right' ? lx - 10 : lx + Math.min(tw * .3, 60);
  leader(sx, ly + (dy < 0 ? 26 : -26), ax, ay, seg(t, t0, t0 + .6), o.bend ?? 18);
  hand(id, txt, lx, ly, seg(t, t0 + .3, t0 + 1.3), o);
  ctx.restore();
}
function mono(id, txt, x, y, a, o = {}) {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.font = `400 ${o.size || 18}px "IBM Plex Mono"`; ctx.letterSpacing = (o.sp ?? 4) + 'px'; ctx.textAlign = o.align || 'left'; ctx.textBaseline = 'alphabetic';
  ctx.fillStyle = rgba(INK, o.a ?? .75); ctx.fillText(txt, x, y); const w = ctx.measureText(txt).width;
  const x0 = o.align === 'center' ? x - w / 2 : o.align === 'right' ? x - w : x; reg(id, txt, x0, y - (o.size || 18), x0 + w, y + 4, o.pass);
  ctx.restore();
}

// ---------- construcción ----------
const G = {};
let OLD_GROUND, MOD_GROUND, PAPER_IMG, DUSTDABS, STRIPES, ARCARROW, CHEV = [];
function buildOld() {
  // tractor de 1910 en coordenadas locales: eje trasero en (0,0), suelo en y=+150
  let S = [];
  line(S, -20, -28, 400, -30, 22, IRON2, { a: .85 });                        // chasis
  fillRect(S, 60, -112, 392, -40, 18, OLDB, .62);                             // bloque del motor
  line(S, 70, -118, 330, -122, 24, OLDB, { a: .75, bend: -4 });               // depósito
  for (let x = 396; x <= 426; x += 9) line(S, x, -135, x + 1, -2, 9, INK2, { a: .8 });   // radiador
  line(S, 300, -128, 302, -214, 9, INK2);                                      // escape
  line(S, -20, -40, -45, -108, 6, INK2);                                       // pie del asiento
  line(S, -78, -114, -14, -110, 14, IRON, { prof: 'brush' });                  // asiento
  line(S, 62, -108, 14, -172, 6, INK2);                                        // columna de dirección
  line(S, -12, -180, 42, -168, 8, INK, { bend: -6 });                          // volante
  S.push(mk(arcPts(0, 0, 168, -Math.PI * .98, -Math.PI * .32, 18), 11, IRON2, { prof: 'even', a: .85 }));   // guardabarros
  // conductor
  line(S, -42, -118, 28, -100, 11, '#6d5a49'); line(S, 28, -100, 40, -58, 10, '#6d5a49');
  line(S, -44, -116, -38, -196, 18, '#8a6a52', { prof: 'brush' });
  line(S, -38, -184, 16, -172, 7, '#8a6a52');
  dab(S, -34, -218, 15, SKIN, .85);
  line(S, -56, -232, -12, -234, 7, INK, { bend: 2 });                          // ala del sombrero
  line(S, -46, -238, -22, -240, 11, INK2);
  G.oldBody = spr(S);
  // rueda trasera de hierro (r 150) y delantera (r 75), centradas en su eje
  S = []; ring(S, 0, 0, 150, 13, IRON, { a: .92 }); ring(S, 0, 0, 137, 4, INK2, { a: .7, k: 2 });
  for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 + .1; line(S, Math.cos(a) * 20, Math.sin(a) * 20, Math.cos(a) * 134, Math.sin(a) * 134, 5, IRON2, { bend: 0 }); }
  for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2; line(S, Math.cos(a) * 148, Math.sin(a) * 148, Math.cos(a) * 168, Math.sin(a) * 168, 10, IRON, { bend: 0, prof: 'tip' }); }
  dab(S, 0, 0, 20, INK2, .9); G.oldRW = spr(S);
  S = []; ring(S, 0, 0, 75, 9, IRON, { a: .92 }); ring(S, 0, 0, 67, 3, INK2, { a: .7, k: 2 });
  for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2 + .3; line(S, Math.cos(a) * 12, Math.sin(a) * 12, Math.cos(a) * 65, Math.sin(a) * 65, 4, IRON2, { bend: 0 }); }
  for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; line(S, Math.cos(a) * 74, Math.sin(a) * 74, Math.cos(a) * 84, Math.sin(a) * 84, 7, IRON, { bend: 0, prof: 'tip' }); }
  dab(S, 0, 0, 12, INK2, .9); G.oldFW = spr(S);
  // arado enganchado a un solo punto
  S = []; line(S, -40, -25, -300, 92, 9, IRON2, { bend: 10 }); line(S, -300, 92, -318, 172, 8, IRON2);
  line(S, -350, 186, -286, 168, 17, '#6f6a64', { prof: 'brush' }); G.plow = spr(S);
  // piedra
  S = []; dab(S, 0, 0, 34, '#8f8a84', .8, 7); S.push(mk(arcPts(0, 4, 42, Math.PI * .9, Math.PI * 2.05, 14), 4, INK2, { prof: 'even', a: .7, nb: 0 })); G.stone = spr(S);
  // golpe
  S = []; for (let i = 0; i < 7; i++) { const a = -Math.PI * .9 + i * .3; line(S, Math.cos(a) * 30, Math.sin(a) * 30, Math.cos(a) * 66, Math.sin(a) * 66, 5, INK, { bend: 0, prof: 'tip' }); } G.hitMarks = spr(S);
  // suelo de 1910: tira lavada de x −600 a 2600
  OLD_GROUND = document.createElement('canvas'); OLD_GROUND.width = 3200; OLD_GROUND.height = 1500;
  const c = OLD_GROUND.getContext('2d'); c.translate(600, -760);
  const pts = []; for (let x = -600; x <= 2600; x += 20) pts.push([x, 784 + (vnoise(x * .01) - .5) * 6]); pts.push([2600, 2260], [-600, 2260]);
  for (let p = 0; p < 3; p++) { c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y + rnd(-3, 3)) : c.moveTo(x, y)); c.closePath(); c.globalAlpha = .26; c.fillStyle = DUST; c.fill(); }
  const gr = c.createLinearGradient(0, 780, 0, 1260); gr.addColorStop(0, rgba(OCHRE, .32)); gr.addColorStop(1, rgba(OCHRE, 0)); c.globalAlpha = 1; c.fillStyle = gr; c.fillRect(-600, 784, 3200, 480);
  for (let x = -560; x < 2600; x += 70) { const y = 820 + rnd(0, 140); drawS(c, mk(qcurve(x, y, x + rnd(20, 40), y + rnd(-3, 3), 0, 4), 3, IRON2, { prof: 'even', a: .35, nb: 0 })); }
  drawS(c, mk(qcurve(-600, 781, 2600, 781, -3, 60), 6, IRON2, { prof: 'even', nb: 4, a: .8, rough: .3 }));
}
function buildMod() {
  let S = [];
  // capó, chasis, rejilla
  fillRect(S, 958, 572, 1468, 700, 24, SAGE, .6);
  line(S, 950, 566, 1472, 570, 8, SAGE2, { bend: -3, n: 14 });
  line(S, 960, 708, 1460, 706, 12, INK2, { a: .8 });
  for (let x = 1474; x <= 1500; x += 8) line(S, x, 572, x + 1, 700, 7, INK2, { a: .75 });
  for (let k = 0; k < 3; k++) line(S, 1250 + k * 40, 612, 1280 + k * 40, 612, 5, INK2, { a: .6 });
  // guardabarros trasero
  S.push(mk(arcPts(820, 610, 212, Math.PI * 1.08, Math.PI * 1.95, 24), 18, SAGE, { prof: 'even', a: .85 }));
  // cabina
  for (let x = 735; x <= 965; x += 22) line(S, x, 350, x + 2, 552, 28, GLASS, { a: .34 });
  line(S, 706, 566, 714, 330, 9, INK); line(S, 984, 566, 996, 330, 9, INK);
  S.push(mk(qcurve(676, 332, 1028, 322, -8, 12), 22, SAGE2, { prof: 'even', a: .88 }));
  line(S, 790, 520, 870, 522, 12, INK2, { a: .7 }); line(S, 880, 470, 860, 520, 6, INK2);   // asiento y volante
  line(S, 1150, 566, 1150, 470, 12, STEEL, { a: .85 });     // toma de aire (el filtro se pinta después)
  line(S, 1282, 566, 1284, 415, 9, INK2);                   // escape
  G.modBody = spr(S);
  S = []; ring(S, 820, 610, 165, 52, TYRE, { a: .86 }); ring(S, 820, 610, 106, 14, STRAW, { a: .9 });
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; line(S, 820 + Math.cos(a) * 24, 610 + Math.sin(a) * 24, 820 + Math.cos(a) * 98, 610 + Math.sin(a) * 98, 16, STRAW, { a: .45, bend: 0 }); }
  dab(S, 820, 610, 24, INK2, .9); G.modRT = spr(S);
  S = []; ring(S, 1330, 700, 88, 28, TYRE, { a: .86 }); ring(S, 1330, 700, 54, 10, STRAW, { a: .9 });
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; line(S, 1330 + Math.cos(a) * 14, 700 + Math.sin(a) * 14, 1330 + Math.cos(a) * 50, 700 + Math.sin(a) * 50, 10, STRAW, { a: .45, bend: 0 }); }
  dab(S, 1330, 700, 14, INK2, .9); G.modFT = spr(S);
  // 1 · enganche de tres puntos
  S = [];
  for (let x = 490; x <= 690; x += 20) line(S, x, 600 + (690 - x) * .18, x - 4, 730 + (690 - x) * .14, 22, DUST, { a: .22, nb: 0 });
  line(S, 700, 700, 470, 735, 14, INK2, { bend: 2 }); line(S, 690, 714, 458, 750, 10, INK2, { a: .5, bend: 2 });
  line(S, 696, 576, 474, 614, 12, INK2, { bend: -2 });
  line(S, 472, 604, 464, 764, 10, IRON2); line(S, 428, 796, 470, 770, 16, '#6f6a64', { prof: 'brush' }); line(S, 470, 798, 506, 774, 14, '#6f6a64', { prof: 'brush' });
  G.hitch = spr(S);
  S = []; line(S, 618, 388, 622, 512, 9, INK2, { bend: 0 }); line(S, 600, 488, 622, 516, 8, INK2, { bend: 0 }); line(S, 644, 488, 622, 516, 8, INK2, { bend: 0 }); G.weight = spr(S);
  // 2 · filtro de aire
  S = []; dab(S, 1150, 450, 30, STRAW, .85, 7); S.push(mk(arcPts(1150, 452, 34, 0, Math.PI * 2, 30), 4, INK2, { prof: 'even', a: .8, nb: 0 }));
  line(S, 1122, 418, 1178, 418, 8, INK2); G.filter = spr(S);
  // 3 · toma de fuerza
  S = []; line(S, 692, 656, 482, 692, 16, STEEL, { bend: 1, a: .9 });
  for (const [x, y] of [[690, 656], [484, 692]]) { line(S, x - 12, y - 12, x + 12, y + 12, 5, INK, { bend: 0 }); line(S, x + 12, y - 12, x - 12, y + 12, 5, INK, { bend: 0 }); }
  G.pto = spr(S);
  STRIPES = []; for (let k = 0; k < 9; k++) STRIPES.push(withSeed(300 + k, () => mk(qcurve(-5, -8, 5, 8, 0, 3), 4, INK2, { prof: 'even', a: .75, nb: 0 })));
  ARCARROW = withSeed(410, () => { const L = []; L.push(mk(arcPts(0, 0, 46, -Math.PI * .95, -Math.PI * .15, 16), 6, INK2, { prof: 'even', a: .85, nb: 0 }));
    const a = -Math.PI * .15, hx = Math.cos(a) * 46, hy = Math.sin(a) * 46; L.push(mk(qcurve(hx - 14, hy - 6, hx, hy, 0, 3), 5, INK2, { prof: 'even', nb: 0 })); L.push(mk(qcurve(hx + 4, hy - 16, hx, hy, 0, 3), 5, INK2, { prof: 'even', nb: 0 })); return L; });
  // 4 · neumático: espigas y huella ancha
  S = []; for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2, d = .07;
    S.push(mk([[820 + Math.cos(a - d) * 148, 610 + Math.sin(a - d) * 148], [820 + Math.cos(a) * 184, 610 + Math.sin(a) * 184], [820 + Math.cos(a + d) * 148, 610 + Math.sin(a + d) * 148]], 7, '#24201c', { prof: 'even', a: .75, nb: 0 })); }
  G.tread = spr(S);
  S = []; for (let y = 800; y <= 822; y += 7) line(S, 660, y, 980, y + rnd(-1, 1), 12, OCHRE, { a: .45 });
  line(S, 660, 846, 980, 846, 3, INK2, { bend: 0, a: .7 }); line(S, 660, 836, 660, 856, 3, INK2, { bend: 0 }); line(S, 980, 836, 980, 856, 3, INK2, { bend: 0 });
  G.foot = spr(S);
  DUSTDABS = []; for (let k = 0; k < 14; k++) DUSTDABS.push(withSeed(500 + k, () => mk(qcurve(-3, 0, 3, 1, 0, 3), rnd(6, 10), OCHRE, { prof: 'leaf', a: .85, nb: 0 })));
  // marcadores bermellón (el acento)
  G.dots = [0, 1, 2, 3].map(i => withSeed(700 + i, () => { const L = []; dab(L, 0, 0, 13, ACC, .95, 6); return spr(L); }));
  G.seal = withSeed(760, () => { const L = []; dab(L, 0, 0, 52, ACC, .92, 9); return spr(L); });
  G.underline = withSeed(770, () => mk(qcurve(232, 236, 760, 230, -6, 30), 9, ACC, { prof: 'brush', nb: 4, a: .85 }));
  // suelo de hoy
  MOD_GROUND = document.createElement('canvas'); MOD_GROUND.width = 2400; MOD_GROUND.height = 1500;
  const c = MOD_GROUND.getContext('2d'); c.translate(240, -790);
  const pts = []; for (let x = -240; x <= 2160; x += 20) pts.push([x, 802 + (vnoise(x * .012 + 9) - .5) * 5]); pts.push([2160, 2290], [-240, 2290]);
  for (let p = 0; p < 3; p++) { c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y + rnd(-3, 3)) : c.moveTo(x, y)); c.closePath(); c.globalAlpha = .24; c.fillStyle = FIELD; c.fill(); }
  const gr = c.createLinearGradient(0, 800, 0, 1240); gr.addColorStop(0, rgba(SAGE, .22)); gr.addColorStop(1, rgba(SAGE, 0)); c.globalAlpha = 1; c.fillStyle = gr; c.fillRect(-240, 802, 2400, 440);
  for (let x = -200; x < 2160; x += 90) { const y = 830 + rnd(0, 120); drawS(c, mk(qcurve(x, y, x + rnd(30, 60), y + rnd(-2, 2), 0, 4), 3, SAGE2, { prof: 'even', a: .3, nb: 0 })); }
  drawS(c, mk(qcurve(-240, 800, 2160, 800, -3, 60), 6, SAGE2, { prof: 'even', nb: 4, a: .8, rough: .3 }));
}

// ---------- escenas ----------
function wipe(img, ox, oy, p, x0, x1) {    // revela una tira con un borde de pincel ondulado
  if (p <= 0) return; const X = lerp(x0, x1, eio(p));
  ctx.save(); ctx.beginPath(); ctx.moveTo(x0 - 50, -2000);
  for (let y = -2000; y <= 3000; y += 40) ctx.lineTo(X + (vnoise(y * .012) - .5) * 90, y);
  ctx.lineTo(x0 - 50, 3000); ctx.closePath(); ctx.clip(); ctx.drawImage(img, ox, oy); ctx.restore();
}
function sceneOld(t) {
  CAM = camA(t); applyCam(t);
  wipe(OLD_GROUND, -600, 760, seg(t, T.old, T.old + 1.3), -600, 2600);
  const tx = TX(t), ty = 630;
  // piedra: se pinta cuando entra en cuadro
  paint(G.stone, seg(t, 9.6, 10.4), 808, 818);
  // arado
  const pr = seg(t, T.old + 2.4, T.old + 3.2);
  const shk = t > T.hit && t < T.hit + .3 ? Math.sin(t * 120) * 5 * (1 - seg(t, T.hit, T.hit + .3)) : 0;
  paint(G.plow, pr, tx + shk, ty);
  // tractor: cuerpo y ruedas giran juntas alrededor del eje trasero
  let ang = 0;
  if (t > T.tip0) ang = t < T.fall ? -.3 * eio(seg(t, T.tip0, T.fall)) : lerp(-.3, -1.95, ei(seg(t, T.fall, T.land)));
  const vib = t > T.roll - .4 && t < T.hit ? Math.sin(t * 47) * 1.6 + Math.sin(t * 31) * 1.1 : 0;
  ctx.save(); ctx.translate(tx, ty + vib); ctx.rotate(ang);
  const pb = seg(t, T.old + .2, T.old + 2.6);
  paint(G.oldBody, pb);
  const rot = (tx - 520) / 150;
  ctx.save(); ctx.rotate(rot); paint(G.oldRW, seg(t, T.old + .6, T.old + 2.4)); ctx.restore();
  ctx.save(); ctx.translate(330, 75); ctx.rotate(rot * 2); paint(G.oldFW, seg(t, T.old + 1.0, T.old + 2.6)); ctx.restore();
  ctx.restore();
  // golpe contra la piedra
  if (t > T.hit && t < T.hit + 1.6) { ctx.save(); ctx.globalAlpha = 1 - seg(t, T.hit + 1.1, T.hit + 1.6); paint(G.hitMarks, seg(t, T.hit, T.hit + .25), tx - 310, 812); ctx.restore(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  note('n-1910', t, 7.2, 11.6, tx - 105, ty - 105, -313, -250, '1910 · ruedas de hierro');
  note('n-piedra', t, 10.5, 13.4, 808, 800, 40, 75, 'una piedra', { size: 36, camf: camA, ref: 11.6 });
  mono('m-1910', '1910', 1010, 340, fade2(t, 5.2, 15.4, .6, .4), { size: 22, align: 'right' });
}
function drawMist(t) {
  const c = eio(seg(t, T.mist, T.mist + 2.3)); if (c <= 0) return;
  for (const [lift, a] of [[120, .55], [0, 1]]) {
    const top = SH + 100 - c * 2250 - lift;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.beginPath(); ctx.moveTo(-10, SH + 20);
    for (let x = -10; x <= SW + 40; x += 40) ctx.lineTo(x, top + (vnoise(x * .006 + lift) - .5) * 160 + Math.sin(x * .01 + t) * 12);
    ctx.lineTo(SW + 30, SH + 20); ctx.closePath(); ctx.clip(); ctx.globalAlpha = a; ctx.drawImage(PAPER_IMG, 0, 0); ctx.restore();
  }
}
function sceneQuestion(t) {
  // la pregunta: grande y centrada, luego sube a cabecera de la página
  const k = eio(seg(t, T.head, T.head + .9)), a = 1 - ss(seg(t, T.mist + .6, T.mist + 1.6));
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a;
  const x = lerp(CX, 70, k), y = lerp(640, 330, k), size = lerp(76, 40, k);
  hand('pregunta', '¿Cómo se volvió irrompible?', x, y, seg(t, T.q0, T.q0 + 2.1), { size, align: k > .5 ? 'left' : 'center', w: 600 });
  ctx.restore();
  if (t < T.head + .3) { ctx.save(); ctx.globalAlpha = 1 - ss(seg(t, T.head - .3, T.head + .3)); mono('m-cuaderno', 'CUADERNO DE CAMPO · EL TRACTOR', CX, 750, ss(seg(t, 1.1, 1.9)), { align: 'center', size: 18, sp: 6 }); ctx.restore(); }
}
function sceneTurn(t) {
  const a = 1 - ss(seg(t, T.mod - .3, T.mod + .3)); if (a <= 0 || t < T.txt1) return;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a;
  hand('giro1', 'No fueron piezas más grandes.', CX, 600, seg(t, T.txt1, T.txt1 + 1.4), { size: 60, align: 'center' });
  ctx.font = 'italic 500 86px "Cormorant Garamond"'; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  const tw = ctx.measureText('Fueron cuatro fallos.').width; reg('giro2', 'Fueron cuatro fallos.', CX - tw / 2, 680, CX + tw / 2, 790);
  ctx.save(); ctx.beginPath(); ctx.rect(CX - tw / 2 - 20, 660, (tw + 40) * eio(seg(t, T.txt2, T.txt2 + 1.1)), 160); ctx.clip();
  ctx.fillStyle = INK; ctx.fillText('Fueron cuatro fallos.', CX, 765); ctx.restore();
  for (let i = 0; i < 4; i++) { const p = seg(t, T.txt2 + 1.0 + i * .18, T.txt2 + 1.2 + i * .18); if (p > 0) { ctx.save(); ctx.globalAlpha = a * ss(p); ctx.drawImage(G.dots[i].s.cv, CX - 60 + i * 40 + G.dots[i].s.x0 * .7, 840 + G.dots[i].s.y0 * .7, G.dots[i].s.cv.width * .7, G.dots[i].s.cv.height * .7); ctx.restore(); } }
  ctx.restore();
}
const PARTS = [   // marcador: dónde va el punto, cuándo aparece
  { wx: 585, wy: 594, t: T.f1 + 1.6, n: '1', txt: 'enganche de tres puntos' },
  { wx: 1186, wy: 430, t: T.f2 + 1.0, n: '2', txt: 'filtro de aire' },
  { wx: 585, wy: 676, t: T.f3 + 1.0, n: '3', txt: 'toma de fuerza' },
  { wx: 990, wy: 700, t: T.f4 + 1.0, n: '4', txt: 'neumático de baja presión' },
];
function sceneMod(t) {
  CAM = camB(t); applyCam(t);
  wipe(MOD_GROUND, -240, 790, seg(t, T.mod - .2, T.mod + 1.0), -240, 2160);
  const p0 = T.mod;
  paint(G.modRT, seg(t, p0 + .1, p0 + 1.3)); paint(G.modFT, seg(t, p0 + .3, p0 + 1.4));
  paint(G.modBody, seg(t, p0 + .5, p0 + 2.1));
  // 1 · enganche
  paint(G.hitch, seg(t, T.f1 + .4, T.f1 + 1.6));
  paint(G.weight, seg(t, T.f1 + 1.9, T.f1 + 2.4));
  // 2 · filtro y polvo que sale despedido
  paint(G.filter, seg(t, T.f2 + .2, T.f2 + .9));
  const dA = fade2(t, T.f2 + .8, T.f3 + .2, .4, .5);
  if (dA > 0) for (let k = 0; k < DUSTDABS.length; k++) {
    const ph = (t * .55 + k / DUSTDABS.length) % 1, r = 34 + ph * 70, an = k * 2.4 + t * 5.5 + ph * 2;
    ctx.save(); ctx.translate(1150 + Math.cos(an) * r, 450 + Math.sin(an) * r * .55); ctx.rotate(an + 1.57); drawS(ctx, DUSTDABS[k], 1, null, dA * (1 - ph) * .95); ctx.restore();
  }
  // 3 · toma de fuerza: el eje y su giro
  paint(G.pto, seg(t, T.f3 + .2, T.f3 + .9));
  const sA = seg(t, T.f3 + .8, T.f3 + 1.2);
  if (sA > 0) for (let k = 0; k < STRIPES.length; k++) {
    const u = ((k / STRIPES.length) + t * .9) % 1, x = lerp(676, 498, u), y = lerp(659, 689, u);
    drawS((ctx.save(), ctx.translate(x, y), ctx), STRIPES[k], 1, null, sA * (Math.sin(u * Math.PI) * .9)); ctx.restore();
  }
  if (t > T.f3 + 1.2) { ctx.save(); ctx.translate(585, 612); ctx.rotate((t - T.f3) * 3.2); drawList(ctx, ARCARROW, seg(t, T.f3 + 1.2, T.f3 + 1.8), null, 1 - ss(seg(t, T.f4 - .2, T.f4 + .4))); ctx.restore(); }
  // 4 · neumático
  paint(G.tread, seg(t, T.f4 + .2, T.f4 + 1.0));
  paint(G.foot, seg(t, T.f4 + .9, T.f4 + 1.7));
  // marcadores bermellón
  PARTS.forEach((P, i) => { const p = seg(t, P.t, P.t + .25); if (p > 0) { const s = lerp(1.6, 1, eo(p)); ctx.save(); ctx.translate(P.wx, P.wy); ctx.scale(s, s); ctx.globalAlpha = ss(p); ctx.drawImage(G.dots[i].s.cv, G.dots[i].s.x0, G.dots[i].s.y0); ctx.restore(); } });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  // notas
  note('n-enganche', t, T.f1 + 1.4, T.f2 + .6, 585, 594, -429, -119, 'enganche de tres puntos', { ref: T.f1 + 2 });
  note('n-peso', t, T.f1 + 2.0, T.f2 + .6, 621, 440, -41, -116, 'el tirón se vuelve peso', { size: 34, align: 'right', ref: T.f1 + 2 });
  note('n-filtro', t, T.f2 + .7, T.f3 + .6, 1186, 430, 331, -185, 'filtro: el polvo sale fuera', { align: 'right', ref: T.f2 + 1.5 });
  note('n-toma', t, T.f3 + .9, T.f4 + .6, 585, 676, -429, -310, 'toma de fuerza: giro sin correas', { size: 34, ref: T.f3 + 1.5 });
  note('n-neum', t, T.f4 + 1.0, T.seal + .3, 820, 812, -424, 100, 'baja presión · huella ancha', { ref: T.f4 + 1.5 });
  // números junto a los marcadores en la lámina final
  const fa = ss(seg(t, T.back + .6, T.seal + .2));
  if (fa > 0) PARTS.forEach((P, i) => { const [x, y] = W2S(P.wx, P.wy); mono('num' + i, P.n, x + 20, y - 14, fa, { size: 22, sp: 0, a: .9 }); });
}
function scenePlate(t) {
  if (t < T.seal - .05) return;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  // sello
  const p = seg(t, T.seal, T.seal + .22), s = lerp(1.35, 1, eo(p));
  ctx.save(); ctx.translate(112, 396); ctx.scale(s, s); ctx.globalAlpha = ss(p); ctx.drawImage(G.seal.s.cv, G.seal.s.x0, G.seal.s.y0);
  ctx.font = 'italic 500 70px "Cormorant Garamond"'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = rgba(PAPER, .95); ctx.fillText('4', 0, 4); ctx.restore();
  // título
  ctx.save(); ctx.font = 'italic 500 92px "Cormorant Garamond"'; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  const tw = ctx.measureText('Cuatro arreglos').width; reg('titulo', 'Cuatro arreglos', 190, 345, 190 + tw, 430);
  ctx.beginPath(); ctx.rect(180, 305, (tw + 30) * eio(seg(t, T.seal + .5, T.seal + 1.8)), 160); ctx.clip(); ctx.fillStyle = INK; ctx.fillText('Cuatro arreglos', 190, 418); ctx.restore();
  mono('sub', 'LA HISTORIA DEL TRACTOR · 1910 → HOY', 196, 486, ss(seg(t, T.seal + 1.4, T.seal + 2.2)), { size: 18, sp: 5 });
  // trazo final: el pincel se levanta antes de terminarlo
  if (t > T.lift) { ctx.save(); ctx.translate(-42, 206); drawS(ctx, G.underline, .72 * eo(seg(t, T.lift, T.lift + 1.3))); ctx.restore(); }
  // leyenda de la lámina
  PARTS.forEach((P, i) => {
    const t0 = T.seal + 1.0 + i * .45;
    if (t < t0) return;
    const y = 1040 + (i >> 1) * 48, x = (i & 1) ? 560 : 96;
    ctx.save(); ctx.globalAlpha = ss(seg(t, t0, t0 + .3)); ctx.drawImage(G.dots[i].s.cv, x - 26 + G.dots[i].s.x0 * .6, y + G.dots[i].s.y0 * .6, G.dots[i].s.cv.width * .6, G.dots[i].s.cv.height * .6); ctx.restore();
    hand('ley' + i, P.n + ' · ' + P.txt, x, y, seg(t, t0, t0 + .9), { size: 34 });
  });
}
function wrapT(txt, maxW) {
  if (ctx.measureText(txt).width <= maxW) return [txt];
  const words = txt.split(' '); let best = null;
  for (let i = 1; i < words.length; i++) { const a = words.slice(0, i).join(' '), b = words.slice(i).join(' '), m = Math.max(ctx.measureText(a).width, ctx.measureText(b).width); if (!best || m < best[0]) best = [m, a, b]; }
  return [best[1], best[2]];
}
function drawSubs(t) {
  for (const [, s, d, txt] of VO) {
    const f = fade2(t, s - .15, s + d + .45, .25, .35); if (f <= 0) continue;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = f; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    ctx.shadowColor = rgba(PAPER, 1); ctx.shadowBlur = 18; ctx.font = 'italic 500 42px "Cormorant Garamond"';
    const L = wrapT(txt, 930), y0 = L.length > 1 ? 1180 : 1212;
    for (let k = 0; k < 2; k++) { ctx.fillStyle = rgba(INK, .9); L.forEach((ln, i) => ctx.fillText(ln, CX, y0 + i * 46)); }
    ctx.restore();
  }
}

// ---------- render ----------
function render(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.shadowBlur = 0; ctx.drawImage(PAPER_IMG, 0, 0);
  if (t < T.mist + 2.4) sceneOld(t);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sceneQuestion(t);
  drawMist(t);
  sceneTurn(t);
  if (t > T.mod - .3) sceneMod(t);
  scenePlate(t);
  drawSubs(t);
}
window.render = render;
window.TEXTS = t => { COLLECT = []; render(t); const out = COLLECT; COLLECT = null; return out; };

// ---------- eventos para el sonido ----------
const EV = [];
VO.forEach(([id, s, d]) => EV.push({ t: s, type: 'vo', id, dur: d }));
EV.push({ t: T.q0, type: 'pencil', dur: 2.1 }, { t: T.old - .6, type: 'wind_in' }, { t: T.old, type: 'brush', dur: 2.6 }, { t: T.old + 2.4, type: 'brush', dur: .8 },
  { t: 7.3, type: 'pencil', dur: 1.0 }, { t: 9.6, type: 'brush', dur: .8 }, { t: 10.8, type: 'pencil', dur: .8 },
  { t: T.roll, type: 'clank_on', end: T.hit }, { t: T.hit, type: 'hit' }, { t: T.tip0, type: 'creak' }, { t: T.land, type: 'thump' },
  { t: T.mist - .2, type: 'mist' }, { t: T.txt1, type: 'pencil', dur: 1.4 },
  { t: T.mod - .2, type: 'brush', dur: 2.6 }, { t: T.f1 + .4, type: 'brush', dur: 1.2 }, { t: T.f2 + .2, type: 'brush', dur: .7 }, { t: T.f3 + .2, type: 'brush', dur: .7 },
  { t: T.f4 + .2, type: 'brush', dur: 1.5 }, { t: T.f2 + .8, type: 'swirl', end: T.f3 + .2 }, { t: T.f3 + .8, type: 'spin', end: T.f4 },
  { t: T.seal, type: 'stamp' }, { t: T.lift, type: 'brush', dur: 1.0 });
for (let i = 0; i < 4; i++) EV.push({ t: T.txt2 + 1.0 + i * .18, type: 'bell', i, soft: 1 });
PARTS.forEach((P, i) => EV.push({ t: P.t, type: 'bell', i }));
['n-1910', 'n-enganche', 'n-filtro', 'n-toma', 'n-neum'].forEach(() => 0);
for (const tt of [T.f1 + 1.7, T.f2 + 1.2, T.f3 + 1.2, T.f4 + 1.3]) EV.push({ t: tt, type: 'pencil', dur: 1.0 });
for (let i = 0; i < 4; i++) EV.push({ t: T.seal + 1.0 + i * .45, type: 'pencil', dur: .8 });
window.EV = EV.sort((a, b) => a.t - b.t);
window.SEC = T;

(async () => {
  PAPER_IMG = new Image(); PAPER_IMG.src = 'paper.jpg'; await PAPER_IMG.decode();
  await Promise.all(['500 40px Caveat', '600 40px Caveat', 'italic 500 42px "Cormorant Garamond"', 'italic 500 86px "Cormorant Garamond"', '500 40px "Cormorant Garamond"', '400 18px "IBM Plex Mono"'].map(f => document.fonts.load(f, 'Aa¿áé·→')));
  withSeed(11, buildOld); withSeed(22, buildMod);
  window.READY = true;
})();
