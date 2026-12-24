// Straga showcase — shared engine (expects gsap, ScrollTrigger, Lenis globals)
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const isTouch = matchMedia('(hover:none)').matches;
export const isMobile = Math.min(innerWidth, innerHeight) < 700;
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
export let lenis = null;
export const pointer = { x: innerWidth / 2, y: innerHeight / 2, nx: .5, ny: .5, down: false, last: 0, moved: false };

function trackPointer() {
  const set = (x, y) => { pointer.x = x; pointer.y = y; pointer.nx = x / innerWidth; pointer.ny = y / innerHeight; pointer.last = performance.now(); pointer.moved = true; };
  addEventListener('pointermove', e => set(e.clientX, e.clientY), { passive: true });
  addEventListener('pointerdown', e => { pointer.down = true; set(e.clientX, e.clientY); }, { passive: true });
  addEventListener('pointerup', () => pointer.down = false, { passive: true });
  addEventListener('touchmove', e => { const t = e.touches[0]; if (t) set(t.clientX, t.clientY); }, { passive: true });
}
/** true when the user has not moved the pointer for ms */
export const idle = (ms = 2200) => performance.now() - pointer.last > ms;

function split() {
  $$('[data-split]').forEach(el => {
    const chars = el.dataset.split === 'chars'; let n = 0;
    const walk = node => {
      [...node.childNodes].forEach(c => {
        if (c.nodeType === 3) {
          const frag = document.createDocumentFragment();
          c.textContent.split(/(\s+)/).forEach(tok => {
            if (!tok) return;
            if (/^\s+$/.test(tok)) { frag.append(' '); return; }
            const units = chars ? [...tok] : [tok];
            const word = document.createElement('span'); word.style.display = 'inline-block'; word.style.whiteSpace = 'nowrap';
            units.forEach(u => {
              const w = document.createElement('span'); w.className = 'w';
              const i = document.createElement('span'); i.className = 'wi'; i.textContent = u; i.style.setProperty('--n', n++);
              w.append(i); word.append(w);
            });
            frag.append(chars ? word : word.firstChild);
          });
          c.replaceWith(frag);
        } else if (c.nodeType === 1 && c.tagName !== 'BR') walk(c);
      });
    };
    walk(el);
  });
}

function reveals() {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .08 });
  $$('[data-reveal],[data-split],[data-clip]').forEach(el => { if (!el.closest('[data-hold]')) io.observe(el); });
  // stagger children
  $$('[data-stagger]').forEach(p => [...p.children].forEach((c, i) => c.style.setProperty('--i', i)));
}

function counters() {
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return; io.unobserve(e.target);
    const el = e.target, to = parseFloat(el.dataset.count), dec = (el.dataset.count.split('.')[1] || '').length, pre = el.dataset.pre || '', suf = el.dataset.suf || '';
    const o = { v: 0 }; gsap.to(o, { v: to, duration: 2, ease: 'power3.out', onUpdate: () => el.textContent = pre + o.v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + suf });
  }), { threshold: .5 });
  $$('[data-count]').forEach(el => io.observe(el));
}

function photos() {
  $$('.ph[data-src]').forEach(f => {
    const img = new Image(); img.alt = f.dataset.alt || ''; img.decoding = 'async';
    const w = f.dataset.w || (isMobile ? 800 : 1400);
    img.onload = () => img.classList.add('ok'); img.onerror = () => img.remove();
    const s = f.dataset.src; img.src = s.startsWith('http') || s.startsWith('.') ? s : `https://images.unsplash.com/photo-${s}?auto=format&fit=crop&w=${w}&q=72`;
    f.prepend(img);
    gsap.fromTo(img, { yPercent: -7 }, { yPercent: 7, ease: 'none', scrollTrigger: { trigger: f, start: 'top bottom', end: 'bottom top', scrub: true } });
  });
}

function hscroll() {
  $$('[data-hscroll]').forEach(sec => {
    const track = $('.track', sec); if (!track) return;
    const dist = () => Math.max(0, track.scrollWidth - innerWidth);
    const tw = gsap.to(track, { x: () => -dist(), ease: 'none', scrollTrigger: { trigger: sec, pin: true, scrub: .7, start: 'top top', end: () => '+=' + dist(), invalidateOnRefresh: true, anticipatePin: 1 } });
    sec._tween = tw;
  });
}

function magnetic() {
  if (isTouch) return;
  $$('[data-magnetic]').forEach(el => {
    el.addEventListener('pointermove', e => { const r = el.getBoundingClientRect(); gsap.to(el, { x: (e.clientX - r.left - r.width / 2) * .35, y: (e.clientY - r.top - r.height / 2) * .35, duration: .4 }); });
    el.addEventListener('pointerleave', () => gsap.to(el, { x: 0, y: 0, duration: .8, ease: 'elastic.out(1,.4)' }));
  });
}

function tilt() {
  $$('[data-tilt]').forEach(el => {
    el.addEventListener('pointermove', e => { const r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height; el.style.setProperty('--rx', ((x - .5) * 10).toFixed(2)); el.style.setProperty('--ry', ((.5 - y) * 10).toFixed(2)); el.style.setProperty('--gx', (x * 100).toFixed(1)); el.style.setProperty('--gy', (y * 100).toFixed(1)); el.style.setProperty('--go', 1); });
    el.addEventListener('pointerleave', () => { el.style.setProperty('--rx', 0); el.style.setProperty('--ry', 0); el.style.setProperty('--go', 0); });
  });
}

function cursor() {
  if (isTouch) return;
  const c = document.createElement('div'); c.className = 'cur'; c.innerHTML = '<b></b><i></i><span></span>'; document.body.append(c);
  let x = pointer.x, y = pointer.y; const lab = $('span', c);
  gsap.ticker.add(() => { x = lerp(x, pointer.x, .22); y = lerp(y, pointer.y, .22); c.style.transform = `translate3d(${x}px,${y}px,0)`; });
  document.addEventListener('pointerover', e => {
    const t = e.target.closest?.('a,button,[data-cursor]');
    c.classList.toggle('big', !!t); const l = t?.dataset?.cursor; c.classList.toggle('lbl', !!l); if (l) lab.textContent = l;
  });
}

function marquees() {
  $$('.mq').forEach(m => { const t = m.firstElementChild; if (!t) return; t.classList.add('mq-t'); const reps = Math.max(2, Math.ceil(innerWidth * 2 / Math.max(200, t.scrollWidth))); for (let i = 0; i < reps; i++) m.append(t.cloneNode(true)); });
}

function skewOnScroll() {
  const els = $$('[data-skew]'); if (!els.length || !lenis) return;
  let v = 0; lenis.on('scroll', e => { v = clamp(e.velocity * .12, -7, 7); });
  gsap.ticker.add(() => { v *= .9; els.forEach(el => el.style.transform = `skewY(${v.toFixed(3)}deg)`); });
}

function preloader(name) {
  const pre = document.createElement('div'); pre.className = 'pre';
  pre.innerHTML = `<div class="pre-in"><div class="pre-name">${name}</div><div class="pre-bar"><i></i></div><div class="pre-n">000</div></div>`;
  document.body.append(pre); document.body.classList.add('loading');
  const bar = $('.pre-bar', pre), num = $('.pre-n', pre), o = { p: 0 };
  return new Promise(res => {
    const fast = /[?&]fast/.test(location.search);
    const fontsReady = Promise.race([document.fonts?.ready || Promise.resolve(), new Promise(r => setTimeout(r, 2500))]);
    gsap.to(o, { p: 1, duration: fast ? .05 : 1.5, ease: 'power2.inOut', onUpdate: () => { bar.style.setProperty('--p', o.p); num.textContent = String(Math.round(o.p * 100)).padStart(3, '0'); },
      onComplete: () => fontsReady.then(() => { pre.classList.add('done'); document.body.classList.remove('loading'); document.documentElement.classList.add('ready'); setTimeout(() => pre.remove(), 1600); res(); }) });
  });
}

/** Boot shared behaviours. Returns a promise resolving when the preloader lifts. */
export function boot({ name = '', smoothScroll = true } = {}) {
  gsap.registerPlugin(ScrollTrigger);
  if (/[?&]rec/.test(location.search)) document.documentElement.classList.add('rec');
  trackPointer(); split();
  if (smoothScroll && window.Lenis) {
    lenis = new Lenis({ lerp: .1, wheelMultiplier: 1 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
    $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => { const t = $(a.getAttribute('href')); if (t) { e.preventDefault(); lenis.scrollTo(t, { duration: 1.6 }); } }));
  }
  photos(); hscroll(); magnetic(); tilt(); cursor(); marquees(); counters(); skewOnScroll();
  const ready = preloader(name).then(() => { reveals(); ScrollTrigger.refresh(); });
  addEventListener('load', () => ScrollTrigger.refresh());
  return ready;
}

/** scroll progress 0..1 of an element through a scrub range; calls fn(p) */
export function progress(trigger, fn, opts = {}) {
  return ScrollTrigger.create({ trigger, start: 'top top', end: 'bottom bottom', scrub: true, ...opts, onUpdate: s => fn(s.progress) });
}

/** Fullscreen fragment-shader canvas (WebGL1-compatible). */
export function shaderCanvas(canvas, frag, { uniforms = {}, maxDpr = 1.5, scale = 1, onFrame } = {}) {
  const gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'high-performance' });
  if (!gl) { canvas.style.display = 'none'; return null; }
  const vs = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  const mk = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; };
  const pr = gl.createProgram(); gl.attachShader(pr, mk(gl.VERTEX_SHADER, vs)); gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, 'precision highp float;\nuniform vec2 u_res;uniform float u_time;uniform vec2 u_mouse;\n' + frag));
  gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(pr)); gl.useProgram(pr);
  const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const a = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
  const loc = {}; const L = n => loc[n] ?? (loc[n] = gl.getUniformLocation(pr, n));
  const texs = {}; let unit = 0;
  const api = {
    gl, canvas, u: uniforms, mouse: [.5, .5], visible: true, t0: performance.now(),
    tex(name, src, { linear = true, repeat = false } = {}) {
      let t = texs[name];
      if (!t) { t = texs[name] = { tex: gl.createTexture(), unit: unit++ }; gl.activeTexture(gl.TEXTURE0 + t.unit); gl.bindTexture(gl.TEXTURE_2D, t.tex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, linear ? gl.LINEAR : gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, linear ? gl.LINEAR : gl.NEAREST); const w = repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, w); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, w); }
      gl.activeTexture(gl.TEXTURE0 + t.unit); gl.bindTexture(gl.TEXTURE_2D, t.tex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.uniform1i(L(name), t.unit);
    },
    resize() { const d = Math.min(devicePixelRatio || 1, maxDpr) * scale; const w = Math.round(canvas.clientWidth * d), h = Math.round(canvas.clientHeight * d); if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h); api.onResize?.(w, h); } },
  };
  new IntersectionObserver(e => api.visible = e[0].isIntersecting).observe(canvas);
  addEventListener('resize', () => api.resize()); api.resize();
  const frame = now => {
    requestAnimationFrame(frame); if (!api.visible || document.hidden) return;
    api.resize(); const t = (now - api.t0) / 1000;
    onFrame?.(t, api);
    gl.uniform2f(L('u_res'), canvas.width, canvas.height); gl.uniform1f(L('u_time'), t); gl.uniform2f(L('u_mouse'), api.mouse[0], api.mouse[1]);
    for (const k in api.u) { const v = api.u[k]; if (typeof v === 'number') gl.uniform1f(L(k), v); else if (v.length === 2) gl.uniform2fv(L(k), v); else if (v.length === 3 && !v.arr) gl.uniform3fv(L(k), v); else if (v.length === 4 && !v.arr) gl.uniform4fv(L(k), v); else if (v.arr === 3) gl.uniform3fv(L(k + '[0]'), v); else if (v.arr === 4) gl.uniform4fv(L(k + '[0]'), v); }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  requestAnimationFrame(frame);
  return api;
}
export { $, $$ };
