'use strict';
// This file is embedded by pair_view.py. It works offline from a file URL.
/* global d, encoded */
const el = (id) => document.getElementById(id);
const cameras = Array.from(document.querySelectorAll('[data-camera]'));
const actions = Array.from(document.querySelectorAll('[data-time]'));
const clamp = (a, b, c) => Math.min(c, Math.max(b, a));
const ease = (t) => t * t * (3 - 2 * t);
const mix = (a, b, t) => a + (b - a) * t;
const rad = (a) => (a * Math.PI) / 180,
  tau = 2 * Math.PI;
const canvas = el('model'),
  range = el('time');
const photos = { both: 'Winding.png', left: 'Feed.png', right: 'Crank.png' };
const muted = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
let camera = 'both',
  angle = 0,
  pitch = 0,
  zoom = 1,
  time = 8.125;
let frame = 0,
  runUntil = 0,
  then = 0,
  paused = false,
  parked = false;
let gl,
  program,
  ready = false,
  no3d = false;
let pointerView = null;
const palette = {
  plastic: [0.44, 0.52, 0.56],
  black: [0.29, 0.34, 0.37],
  hand: [0.12, 0.8, 0.68],
  bearing: [0.63, 0.72, 0.81],
  grip: [1, 0.455, 0.14],
  latch: [0.23, 0.63, 1],
  pin: [0.81, 0.92, 0.35],
  tape: [0.66, 0.84, 0.99],
  amber: [1, 0.82, 0.16],
  blue: [0.15, 0.66, 1],
};
const parts = {},
  unif = {};

function calculate() {
  const [length, jacket, spacing] = ['lengthIn', 'diameter', 'spacing'].map(
    (id) => el(id).valueAsNumber,
  );
  const row = document.querySelector('.results'),
    hints = [];
  const set = (count, loss, margin) => {
    el('count').textContent = count;
    el('loss').textContent = loss;
    el('spare').textContent = margin;
  };
  if (![length, jacket, spacing].every((x) => Number.isFinite(x) && x >= 0.01 && x < 1e6)) {
    set('—', '—', '—');
    el('advice').textContent =
      'Enter three positive dimensions in millimetres, from 0.01 to 999999.';
    row.classList.add('warn');
    return;
  }
  const turns = length / spacing,
    extra = length * (Math.hypot(1, (Math.PI * jacket) / spacing) - 1);
  const limit = d.limit - 2 * d.start,
    available = limit - extra;
  const mm = (x) => x.toLocaleString('en', { maximumFractionDigits: 2 }) + ' mm';
  const full = Math.abs(turns - Math.round(turns)) < 1e-8;
  const count = turns.toLocaleString('en', { maximumFractionDigits: 4 });
  set(count, mm(extra), mm(available));
  if (jacket < 1.5 || jacket > 3) hints.push('The jacket is outside the 1.5–3 mm trial range.');
  if (spacing <= Math.PI * jacket)
    hints.push('The two ideal helices can overlap at this pitch. Check the dimensions.');
  if (available < 0)
    hints.push(
      'This needs more than the planned 45 mm. Moving the bases farther apart cannot increase the stroke.',
    );
  if (!full)
    hints.push(
      'This is a partial turn at the end. You cannot park and unload at that exact angle.',
    );
  if (!hints.length)
    hints.push(
      'Within the 45 mm travel estimate. Check the relaxed pitch on scrap before you cut the final wires.',
    );
  row.classList.toggle(
    'warn',
    available < 0 || !full || jacket < 1.5 || jacket > 3 || spacing <= Math.PI * jacket,
  );
  el('advice').textContent = hints.join(' ');
}
for (const input of document.querySelectorAll('.inputs input'))
  input.addEventListener('input', calculate);
el('sample').onclick = () => {
  ['lengthIn', 'diameter', 'spacing'].forEach((id, i) => (el(id).value = [250, 2.2, 25][i]));
  calculate();
};
calculate();

// A staged load, a constant-length helix, then two successive releases.
// The spring positions are samples of the model, not force predictions.
function pose(t) {
  const step = (a, b) => ease(clamp((t - a) / (b - a), 0, 1));
  const n = clamp(t - 3, 0, d.turns),
    r = d.jacket / 2;
  const length = Math.sqrt(d.run * d.run - (tau * r * n) ** 2),
    loss = d.run - length;
  const sh = d.x0 - d.start - loss,
    lift = parked ? 0 : step(2, 3) * (1 - step(13, 14));
  const px = step(16.42, 17) * 24,
    drop = -35 * step(16.64, 17);
  const uL = 14 * (1 - step(0.08, 0.7) + step(15.71, 16.18)) + px;
  const uR = 14 * (1 - step(1.23, 1.77) + step(14.68, 15.2)) + px;
  const jawL = Math.round(
    5 - 3 * step(0.7, 0.97) + 3 * step(15.45, 15.7) - 5 * step(16.18, 16.42),
  );
  const jawR = Math.round(
    5 * step(0.99, 1.23) - 3 * step(1.77, 2) + 3 * step(14.41, 14.68) - 5 * step(15.2, 15.44),
  );
  const flex = lift < 0.15 || lift > 0.855 ? 0 : lift < 0.22 || lift > 0.8 ? 1 : 2;
  return {
    t,
    n,
    r,
    length,
    loss,
    sh,
    lift,
    flex,
    drop,
    uL,
    uR,
    jawL,
    jawR,
    taped: t > 14.17,
    tapedR: t > 14.32,
  };
}
function coord(state, sign) {
  const pts = [],
    v = d.floor + d.jacket / 2;
  const off = (u) => 0.61 * clamp(u / 4, 0, 1) * (1 - clamp((u - 8) / 5, 0, 1));
  const [yl, yr] = [v + off(state.uL), v + off(state.uR)];
  function at(x, r, p, u) {
    pts.push([x, state.drop + sign * r * Math.cos(p), d.axis + u + sign * r * Math.sin(p)]);
  }
  const a = state.n * tau,
    e = d.right - state.loss;
  at(d.left - 14 - d.tail, yl, 0, state.uL);
  for (let i = 0; i < 16; ++i) {
    const t = i / 16;
    at(d.left + t * d.fan, mix(yl, state.r, ease(t)), 0, state.uL);
  }
  for (let i = 0; i <= 400; ++i) {
    const t = i / 400;
    at(d.left + d.fan + t * state.length, state.r, a * t, mix(state.uL, state.uR, ease(t)));
  }
  for (let i = 1; i <= 16; ++i) {
    const t = i / 16;
    at(e - d.fan + t * d.fan, mix(state.r, yr, ease(t)), a, state.uR);
  }
  at(e + 14 + d.tail, yr, a, state.uR);
  return pts;
}

function multiply(a, b) {
  const q = new Float32Array(16);
  for (let i = 0; i < 16; i++)
    for (let j = 0; j < 4; j++) q[i] += a[(i % 4) + j * 4] * b[(i >> 2) * 4 + j];
  return q;
}
const stack = (...list) => list.reduce(multiply);
const T = (x = 0, y = 0, z = 0) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1];
const S = (x, y, z) => [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0, 0, 0, 0, 1];
const X = (a) => [
  1,
  0,
  0,
  0,
  0,
  Math.cos(a),
  Math.sin(a),
  0,
  0,
  -Math.sin(a),
  Math.cos(a),
  0,
  0,
  0,
  0,
  1,
];
const Y = (a) => [
  Math.cos(a),
  0,
  -Math.sin(a),
  0,
  0,
  1,
  0,
  0,
  Math.sin(a),
  0,
  Math.cos(a),
  0,
  0,
  0,
  0,
  1,
];
function shader(kind, source) {
  const value = gl.createShader(kind);
  gl.shaderSource(value, source);
  gl.compileShader(value);
  if (!gl.getShaderParameter(value, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(value));
  gl.attachShader(program, value);
}
function mesh(name, points, faces, movable = false) {
  const obj = (parts[name] = {
    vao: gl.createVertexArray(),
    count: faces.length,
    vertices: gl.createBuffer(),
  });
  gl.bindVertexArray(obj.vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, obj.vertices);
  gl.bufferData(gl.ARRAY_BUFFER, points, movable ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW);
  gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
  gl.enableVertexAttribArray(0);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, faces, gl.STATIC_DRAW);
}
async function initialize() {
  gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: false });
  if (!gl) throw Error('WebGL 2 is unavailable');
  program = gl.createProgram();
  shader(
    gl.VERTEX_SHADER,
    `#version 300 es
    layout(location=0) in vec3 position;
    uniform mat4 model,projection;
    out vec3 pos;
    void main(){vec4 v=model*vec4(position,1.);pos=v.xyz;gl_Position=projection*v;}`,
  );
  shader(
    gl.FRAGMENT_SHADER,
    `#version 300 es
    precision highp float;
    in vec3 pos;
    uniform vec3 color;
    out vec4 pixel;
    void main(){
      vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
      vec3 key=normalize(vec3(-.44,.74,.63)), edge=normalize(vec3(.86,.06,.21));
      float diffuse=.47+.54*max(0.,dot(n,key))+.24*max(0.,dot(n,edge))+.08*n.y;
      float spec=.15*pow(max(0.,dot(n,normalize(vec3(-.4,.62,1.)))),25.);
      float rim=.11*pow(1.-max(0.,n.z),3.);
      pixel=vec4(color*diffuse+spec+rim*vec3(.69,.85,.96),1.);
    }`,
  );
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  gl.enable(gl.DEPTH_TEST);
  for (const name of ['model', 'projection', 'color'])
    unif[name] = gl.getUniformLocation(program, name);
  await Promise.all(
    Object.entries(encoded).map(async ([name, [n, compressed]]) => {
      const stream = new Blob([Uint8Array.from(atob(compressed), (x) => x.charCodeAt(0))])
        .stream()
        .pipeThrough(new DecompressionStream('deflate'));
      const bytes = await new Response(stream).arrayBuffer();
      mesh(name, new Float32Array(bytes, 0, n * 3), new Uint32Array(bytes, n * 12));
    }),
  );
  ready = true;
  render();
}
function tube(name, pts, radius) {
  const sides = 12,
    verts = new Float32Array(pts.length * sides * 3);
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)],
      b = pts[Math.min(pts.length - 1, i + 1)];
    const x = b[0] - a[0],
      y = b[1] - a[1],
      z = b[2] - a[2];
    const hyp = Math.hypot(x, y),
      length = Math.hypot(hyp, z);
    for (let j = 0; j < sides; j++) {
      const c = radius * Math.cos((j * tau) / sides),
        s = radius * Math.sin((j * tau) / sides);
      const idx = (i * sides + j) * 3;
      verts[idx] = pts[i][0] - (c * y) / hyp - (s * x * z) / hyp / length;
      verts[idx + 1] = pts[i][1] + (c * x) / hyp - (s * y * z) / hyp / length;
      verts[idx + 2] = pts[i][2] + (s * hyp) / length;
    }
  }
  if (!parts[name]) {
    const faces = [];
    for (let i = 0; i < pts.length - 1; i++)
      for (let j = 0; j < sides; j++) {
        const a = i * sides + j,
          b = i * sides + ((j + 1) % sides);
        faces.push(a, b, b + sides, b + sides, a + sides, a);
      }
    const last = (pts.length - 1) * sides;
    for (let j = 1; j < sides - 1; ++j) faces.push(0, j + 1, j, last, last + j, last + j + 1);
    mesh(name, verts, new Uint32Array(faces), true);
  } else {
    gl.bindBuffer(gl.ARRAY_BUFFER, parts[name].vertices);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, verts);
  }
}
function draw3d(state) {
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  const w = Math.round(canvas.clientWidth * ratio),
    h = Math.round(canvas.clientHeight * ratio);
  if (!w || !h) return;
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w;
    canvas.height = h;
  }
  gl.viewport(0, 0, w, h);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  const [cx, cy, cz, sx, sy] = {
    both: [-126, 4, 70, 509, 237],
    right: [21, 5, 74, 222, 164],
    left: [d.anchor, 2, 61, 126, 97],
  }[camera];
  const view = stack(X(rad(pitch)), Y(rad(-angle)), T(-cx, -cy, -cz));
  const factor = (2 * zoom) / Math.max(sx, h ? (sy * w) / h : sx);
  const project = S(factor, (factor * w) / h, -0.00165);
  gl.uniformMatrix4fv(unif.projection, false, project);
  pointerView = multiply(project, view);
  function draw(name, mat, x = T()) {
    const item = parts[name];
    gl.bindVertexArray(item.vao);
    gl.uniformMatrix4fv(unif.model, false, multiply(view, x));
    gl.uniform3fv(unif.color, palette[mat]);
    gl.drawElements(gl.TRIANGLES, item.count, gl.UNSIGNED_INT, 0);
  }
  const root = stack(T(state.sh, 0, d.axis), X(state.n * tau), T(0, 0, -d.axis));
  for (const x of [0, d.anchor]) {
    if ((x === 0 && camera === 'left') || (x !== 0 && camera === 'right')) continue;
    for (const id of ['base', 'plug1', 'plug2', 'key'])
      draw(id, id === 'key' ? 'grip' : id === 'base' ? 'plastic' : 'black', T(x));
  }
  if (camera !== 'right') draw('fixed' + state.jawL, 'grip', T(d.anchor));
  if (camera !== 'left') {
    draw('grip' + state.jawR, 'grip', root);
    draw('wheel', 'hand', root);
    draw('pin', 'pin', root);
    draw('bearing', 'bearing');
    draw('button' + state.flex, 'latch', T(0, d.stroke * state.lift));
  }
  for (const sign of [-1, 1]) {
    const id = sign > 0 ? 'amber' : 'blue';
    tube(id, coord(state, sign), d.jacket / 2);
    draw(id, id);
  }
  if (state.taped) draw('tape', 'tape', T(d.left + 21, state.drop, state.uL));
  if (state.tapedR) draw('tape', 'tape', T(d.right - state.loss - 21, state.drop, state.uR));
}
el('seat').setAttribute('d', d.section);
el('shaft').setAttribute('d', d.journal);
const button = el('play');
function render() {
  const state = pose(time);
  const phase = time < 2 ? 0 : time < 13 ? 1 : time < 14.4 ? 2 : 3;
  const section = camera === 'cut';
  range.value = time;
  range.setAttribute(
    'aria-valuetext',
    actions[phase].querySelector('strong').textContent + ', ' + state.n.toFixed(2) + ' turns',
  );
  el('turns').textContent = state.n.toFixed(2);
  el('slide').textContent = state.loss.toFixed(1) + ' mm';
  el('pitch').textContent = state.n >= 1 ? (state.length / state.n).toFixed(1) + ' mm' : '—';
  el('state').textContent =
    state.lift === 0 ? 'Down' : state.lift === 1 ? 'Up' : time < 3 ? 'Lifting' : 'Parking';
  const winding = time >= 3 && time <= 13;
  const aligned = Math.abs(Math.round(state.n) - state.n) < 1e-6;
  el('back').disabled = parked || state.n === 0;
  el('next').disabled = parked || state.n === d.turns;
  el('lock').disabled = !winding || !!frame;
  el('lock').textContent = parked ? 'Lift' : winding && !aligned ? 'Align slot' : 'Park';
  el('lock').title = parked
    ? 'Lift the button and turn again'
    : winding && !aligned
      ? 'Move to the nearest full turn in this example'
      : 'Seat the button to hold the wheel';
  actions.forEach((v, i) => v.setAttribute('aria-pressed', String(i === phase)));
  cameras.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.camera === camera)));
  el('cut').toggleAttribute('hidden', !section);
  canvas.hidden = !ready || section;
  el('standby').hidden = ready || section;
  el('zoom').hidden = section || no3d;
  if (section) {
    el('key').setAttribute('transform', 'translate(0 ' + d.stroke * state.lift + ')');
    el('key').setAttribute('d', d.latch[state.flex]);
    el('shaft').setAttribute('transform', 'rotate(' + -360 * state.n + ')');
    el('hint').textContent = parked
      ? 'The button holds the shaft. Select Lift to turn again.'
      : state.lift === 0
        ? 'Wheel end · The tongue is in the groove.'
        : state.lift === 1
          ? 'Wheel end · The tongue clears the shaft.'
          : 'Wheel end · The spring legs move through the detent.';
  } else if (ready) {
    el('hint').textContent = parked
      ? 'This turn is locked. Select Lift to turn again.'
      : camera === 'left'
        ? 'Left grip · Pinch the ribbed tabs near the base.'
        : state.lift === 1
          ? 'Drag the wheel to twist. Drag elsewhere to look around.'
          : state.lift > 0
            ? 'The blue button moves between its stops.'
            : 'Wheel parked. Select Lift and turn to try the wheel.';
    draw3d(state);
  } else {
    const img = el('standby'),
      pic = photos[camera];
    if (img.getAttribute('src') !== pic) img.setAttribute('src', pic);
    el('hint').textContent = no3d
      ? 'Still view. Select Lock section for the motion.'
      : 'Loading the CAD parts…';
  }
}
function select(name) {
  camera = name;
  [angle, pitch, zoom] = {
    both: [29, 14, 1],
    left: [63, 14, 1],
    right: [43, 18, 1],
    cut: [0, 0, 1],
  }[name];
  render();
}
cameras.forEach((b) => b.addEventListener('click', () => select(b.dataset.camera)));
let drag = null;
// Intersect the pointer ray with the end plane of the handwheel.
// Recalculate the centre as the shaft slides. Clamp the demo to 10 turns.
function hitWheel(e) {
  if (!pointerView || camera === 'left' || camera === 'cut') return;
  const m = pointerView,
    q = canvas.getBoundingClientRect();
  const x = pose(time).sh + d.end - 4.5;
  const dx = (2 * (e.clientX - q.left)) / q.width - 1 - m[12] - m[0] * x - m[8] * d.axis;
  const dy = 1 - (2 * (e.clientY - q.top)) / q.height - m[13] - m[1] * x - m[9] * d.axis;
  const det = m[4] * m[9] - m[5] * m[8];
  if (Math.abs(Math.sin(rad(angle))) < 0.17 || !det) return;
  const u = (m[4] * dy - m[5] * dx) / det,
    v = (dx * m[9] - dy * m[8]) / det;
  return { r: Math.hypot(u, v), a: Math.atan2(u, v) };
}
canvas.addEventListener('pointerdown', (e) => {
  if (!e.isPrimary || e.button !== 0) return;
  const pos = hitWheel(e);
  if (pos && pos.r > 12 && pos.r < 49 && time >= 3 && time <= 13) {
    if (parked) return;
    seek(time);
    drag = { wheel: true, last: pos.a };
  } else drag = { wheel: false, x: e.clientX, y: e.clientY, a: angle, p: pitch };
  canvas.setPointerCapture(e.pointerId);
});
canvas.addEventListener('pointermove', (e) => {
  if (!drag || !e.isPrimary) return;
  if (drag.wheel) {
    const cur = hitWheel(e);
    if (!cur || cur.r < 3) return;
    const diff = cur.a - drag.last;
    time = clamp(time + Math.atan2(Math.sin(diff), Math.cos(diff)) / tau, 3, 13);
    drag.last = hitWheel(e).a;
  } else {
    angle = drag.a - (e.clientX - drag.x) * 0.48;
    pitch = clamp(drag.p + (e.clientY - drag.y) * 0.48, -84, 84);
  }
  render();
});
canvas.addEventListener('lostpointercapture', () => {
  drag = null;
});
el('reset').onclick = () => select(camera);
el('minus').onclick = () => {
  zoom = Math.max(0.56, zoom / 1.18);
  render();
};
el('plus').onclick = () => {
  zoom = Math.min(3.2, zoom * 1.18);
  render();
};
function stop() {
  if (frame) cancelAnimationFrame(frame);
  frame = 0;
  button.textContent = paused ? 'Resume' : 'Play cycle';
}
function tick(now) {
  const dt = then ? Math.min((now - then) / 1000, 0.1) : 0;
  then = now;
  const speed = time < 3 || time > 13 ? 0.86 : 1.04;
  const diff = runUntil - time;
  if (Math.abs(diff) <= speed * dt + 0.005) {
    time = runUntil;
    paused = false;
    stop();
  } else {
    time += Math.sign(diff) * speed * dt;
    frame = requestAnimationFrame(tick);
  }
  render();
}
function play(until) {
  parked = false;
  stop();
  then = 0;
  runUntil = until;
  button.textContent = 'Pause';
  frame = requestAnimationFrame(tick);
  render();
}
function seek(t) {
  parked = false;
  paused = false;
  stop();
  time = clamp(t, 0, 17);
  render();
}
button.onclick = () => {
  if (frame) {
    paused = true;
    stop();
    render();
    return;
  }
  if (!paused || time >= 17) time = 0;
  paused = false;
  if (no3d) select('cut');
  play(17);
};
range.addEventListener('input', () => {
  seek(+range.value);
  if (no3d) select('cut');
});
el('home').onclick = () => seek(0);
function move(dir) {
  const n = pose(time).n,
    target = clamp(n + dir, 0, d.turns);
  if (no3d) select('cut');
  if (!muted) {
    seek(Math.max(3, 3 + n));
    play(3 + target);
  } else seek(3 + target);
}
el('lock').onclick = () => {
  if (time < 3 || time > 13 || frame) return;
  paused = false;
  stop();
  if (Math.abs(time - Math.round(time)) > 1e-6) {
    if (muted) seek(Math.round(time));
    else play(Math.round(time));
  } else {
    parked = !parked;
    render();
  }
};
el('back').onclick = () => move(-1);
el('next').onclick = () => move(1);
actions.forEach(
  (b, i) =>
    (b.onclick = () => {
      seek(+b.dataset.time);
      if (camera !== 'cut') select(['left', 'right', 'right', 'both'][i]);
    }),
);
window.addEventListener('resize', render);
document.addEventListener('visibilitychange', () => {
  if (document.hidden && frame) {
    paused = true;
    stop();
  }
});
function fallback() {
  ready = false;
  no3d = true;
  render();
}
canvas.addEventListener('webglcontextlost', (event) => {
  event.preventDefault();
  fallback();
});
canvas.addEventListener('webglcontextrestored', () => {
  for (const name of Object.keys(parts)) delete parts[name];
  no3d = false;
  initialize().catch(fallback);
});
select(camera);
initialize().catch(fallback);
