/* Rumor · Landing 2026 */
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp01 = x => Math.max(0, Math.min(1, x));
const ease = x => 1 - Math.pow(1 - x, 3);
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];


/* ================= Fondo vivo (WebGL) =================
   Misma niebla del video vertical de servicios, adaptada a horizontal y sin textos. */
const VS = 'attribute vec2 p; void main(){ gl_Position = vec4(p,0.,1.); }';
const FS = `
precision highp float;
uniform vec2 res; uniform float t; uniform float mode;
uniform vec4 cl[3]; // nubes del header de Servicios: x, y, ancho, fuerza (las mueve servicios.js)
vec3 hex(float r,float g,float b){ return vec3(r,g,b)/255.; }
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float v=0., a=.5; mat2 m=mat2(1.6,1.2,-1.2,1.6);
  for(int i=0;i<4;i++){ v+=a*n(p); p=m*p; a*=.5; } return v; }
void main(){
  vec2 uv = gl_FragCoord.xy/res;
  vec2 p = vec2(uv.x*res.x/res.y, uv.y)*1.5;
  float s = t*.09;
  vec2 q = vec2(fbm(p+vec2(0.,s)), fbm(p+vec2(5.2,1.3)-s*.7));
  vec2 r = vec2(fbm(p+3.*q+vec2(1.7,9.2)+s*.9), fbm(p+3.*q+vec2(8.3,2.8)-s*.6));
  float w = fbm(p+2.5*r);

  vec3 cream = hex(255.,252.,241.);
  vec3 mist  = hex(150.,152.,170.);
  vec3 black = hex(20.,20.,22.);
  vec3 blue  = hex(0.,58.,254.);
  vec3 blue2 = hex(0.,87.,255.);
  vec3 deep  = hex(5.,30.,254.);
  vec3 c;

  if (mode < .5) {
    // hero (modo claro): crema dominante, niebla azul que fluye desde abajo a la derecha
    float y = uv.y*.75 + (1.-uv.x)*.45 + (w-.5)*.6 + .04*sin(t*.3+uv.x*3.);
    c = cream;
    c = mix(c, hex(226.,232.,255.), smoothstep(.98,.62,y));
    c = mix(c, hex(150.,175.,255.), smoothstep(.72,.42,y)*.85);
    c = mix(c, blue2, smoothstep(.52,.22,y));
    c = mix(c, blue,  smoothstep(.30,.02,y));
    float g = smoothstep(.5,.0,length((uv-vec2(.82+.08*sin(t*.3),.78+.06*cos(t*.25)))*vec2(1.,1.4)));
    c = mix(c, hex(205.,216.,255.), g*.55);
    c += (r.x-.5)*.05;
    c += (h(gl_FragCoord.xy + fract(t*24.)*91.7) - .5)*.035;
    gl_FragColor = vec4(clamp(c,0.,1.),1.);
    return;
  } else if (mode > 2.5) {
    // servicios: la misma niebla del hero pero con azul dominante; las sombras se condensan donde aparece cada servicio
    float y = uv.y*.75 + (1.-uv.x)*.45 + (w-.5)*.6 + .04*sin(t*.3+uv.x*3.);
    c = mix(blue2, blue, smoothstep(.55,1.,y));
    c = mix(c, hex(70.,120.,255.), smoothstep(.62,.40,y)*.8);
    c = mix(c, hex(150.,175.,255.), smoothstep(.42,.20,y)*.85);
    c = mix(c, hex(226.,232.,255.), smoothstep(.20,-.06,y)*.6);
    c = mix(c, deep*.75, smoothstep(.52,.85,w+r.y*.25)*.45);
    float sh = 0.;
    for (int i=0;i<3;i++) {
      vec2 d = (uv-cl[i].xy)*vec2(res.x/res.y,1.);
      d += (r-.47)*.24 + (q-.47)*.10;                       // borde deshilachado, como vapor
      d.x /= (cl[i].z*res.x/res.y + .05);  d.y /= .17;
      sh = max(sh, smoothstep(1.4,.25,length(d))*cl[i].w);
    }
    c = mix(c, mix(hex(4.,18.,120.), hex(10.,12.,34.), smoothstep(.3,.7,w)), sh*.93);
    c += (r.x-.5)*.05;
    c += (h(gl_FragCoord.xy + fract(t*24.)*91.7) - .5)*.045;
    gl_FragColor = vec4(clamp(c,0.,1.),1.);
    return;
  } else if (mode > 1.5) {
    // reel (oscuro): azul abajo-derecha, humo negro al centro, niebla arriba
    float y = uv.y*.85 + (1.-uv.x)*.25 + (w-.5)*.5 + .05*sin(t*.3+uv.x*3.);
    c = blue2;
    c = mix(c, deep,  smoothstep(.05,.30,y));
    c = mix(c, blue,  smoothstep(.22,.40,y));
    c = mix(c, black, smoothstep(.40,.66,y));
    c = mix(c, mist,  smoothstep(.78,1.05,y)*.8);
    float g = smoothstep(.6,.0,length((uv-vec2(.78+.1*sin(t*.3),.3+.08*cos(t*.25)))*vec2(1.,1.5)));
    c = mix(c, blue2*1.15, g*.45);
  } else {
    // contacto: campo azul con humo negro y destellos crema
    c = mix(blue, deep, smoothstep(.3,.7,w));
    c = mix(c, black, smoothstep(.55,.85,w+r.y*.3)*.75);
    c = mix(c, blue2*1.1, smoothstep(.6,.0,length(uv-vec2(.5+.2*sin(t*.2),.5)))*.4);
    c = mix(c, mist, smoothstep(.72,.95,r.x)*.35);
  }
  c += (r.x-.5)*.06;
  float v = smoothstep(1.3,.35,length((uv-.5)*vec2(.9,1.1)));
  c *= mix(.7,1.,v);
  c += (h(gl_FragCoord.xy + fract(t*24.)*91.7) - .5)*.07;
  gl_FragColor = vec4(clamp(c,0.,1.),1.);
}`;

function fxBg(canvas) {
  const gl = canvas.getContext('webgl', { antialias: false, alpha: false });
  if (!gl) { canvas.style.background = 'radial-gradient(80% 80% at 80% 80%, #0057ff, #003afe 30%, #191919 70%)'; return; }
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const prog = gl.createProgram();
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(prog); gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const uRes = gl.getUniformLocation(prog, 'res'), uT = gl.getUniformLocation(prog, 't');
  gl.uniform1f(gl.getUniformLocation(prog, 'mode'), { hero: 0, talk: 1, reel: 2, servicios: 3 }[canvas.dataset.variant] ?? 0);

  // Render a media resolución: es niebla, no necesita nitidez y ahorra GPU
  const resize = () => {
    const k = Math.min(devicePixelRatio, 1.5) * .5;
    canvas.width = Math.max(2, canvas.clientWidth * k | 0);
    canvas.height = Math.max(2, canvas.clientHeight * k | 0);
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.uniform2f(uRes, canvas.width, canvas.height);
  };
  const uCl = gl.getUniformLocation(prog, 'cl');
  const draw = t => { gl.uniform1f(uT, t); if (canvas.clouds) gl.uniform4fv(uCl, canvas.clouds); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
  new ResizeObserver(() => { resize(); draw(4); }).observe(canvas);
  resize();
  loopWhenVisible(canvas, t => draw(t + 4));
}

/* Corre un loop rAF solo mientras el elemento está en pantalla.
   t = segundos desde que el elemento entró en pantalla (cada vez que vuelve a verse, arranca de cero). */
function loopWhenVisible(el, fn) {
  if (reduce) { fn(4); return; }
  let raf = 0, on = false, t0 = 0;
  const tick = () => { fn((performance.now() - t0) / 1000); raf = requestAnimationFrame(tick); };
  new IntersectionObserver(([e]) => {
    if (e.isIntersecting && !on) { on = true; t0 = performance.now(); tick(); }
    else if (!e.isIntersecting && on) { on = false; cancelAnimationFrame(raf); }
  }).observe(el);
}

/* ================= Cinta de luz del hero ================= */
function fxRibbon(canvas) {
  const ctx = canvas.getContext('2d');
  let W = 0, H = 0;
  const resize = () => { const k = .5; W = canvas.width = canvas.clientWidth * k | 0; H = canvas.height = canvas.clientHeight * k | 0; };
  new ResizeObserver(resize).observe(canvas); resize();
  const pts = t => {
    const out = [], N = 260;
    for (let i = 0; i <= N; i++) {
      const a = i / N * Math.PI * 2 * 1.35 + t * .15;
      out.push([
        W * .62 + Math.sin(a + .6) * W * .40 + Math.sin(a * 2.3 + t * .4) * W * .04,
        H * .48 + Math.sin(a * 2 + t * .12) * H * .30 + Math.cos(a * .7) * H * .1,
      ]);
    }
    return out;
  };
  const stroke = (p, to) => {
    ctx.beginPath();
    const b = Math.floor(to * (p.length - 1));
    for (let i = 0; i <= b; i++) i ? ctx.lineTo(p[i][0], p[i][1]) : ctx.moveTo(p[i][0], p[i][1]);
    ctx.stroke();
  };
  loopWhenVisible(canvas, t => {
    ctx.clearRect(0, 0, W, H);
    const p = pts(t), d = reduce ? 1 : ease(clamp01(t / 3));
    ctx.lineCap = ctx.lineJoin = 'round';
    const g = ctx.createLinearGradient(0, 0, W, H);
    const col = canvas.dataset.tone === 'light' ? ['143,168,255', '255,252,241', '143,168,255'] : ['0,58,254', '125,155,255', '0,87,255'];
    col.forEach((c, i) => g.addColorStop(i / 2, `rgba(${c},1)`));
    ctx.strokeStyle = g;
    ctx.globalAlpha = .35; ctx.lineWidth = 16; ctx.filter = 'blur(12px)'; stroke(p, d);
    ctx.globalAlpha = .5; ctx.lineWidth = 4; ctx.filter = 'blur(2.5px)'; stroke(p, d);
    ctx.globalAlpha = .45; ctx.lineWidth = 1; ctx.filter = 'none'; stroke(p, d);
  });
}

/* Liquid glass: la deformación con filtro SVG sobre el fondo solo es estable en Chrome/Edge;
   el resto de los navegadores muestra el vidrio esmerilado sin deformar. */
if (/Chrome\//.test(navigator.userAgent) && !/CriOS|EdgiOS|FxiOS/.test(navigator.userAgent)) document.documentElement.classList.add('lg-on');

/* Mapa de la lente: el centro queda quieto y los bordes curvan el fondo, como el vidrio de Apple.
   Se genera una vez (canal R = desplazamiento X, G = desplazamiento Y). */
(function lensMap() {
  const fe = document.getElementById('lgLensMap');
  if (!fe) return;
  const N = 128, band = .3, c = document.createElement('canvas');
  c.width = c.height = N;
  const ctx = c.getContext('2d'), img = ctx.createImageData(N, N);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const u = (i + .5) / N * 2 - 1, v = (j + .5) / N * 2 - 1;
    const ex = Math.max(0, Math.abs(u) - (1 - band)) / band, ey = Math.max(0, Math.abs(v) - (1 - band)) / band;
    const e = Math.min(1, Math.hypot(ex, ey)), m = e * e * (3 - 2 * e), len = Math.hypot(ex, ey) || 1;
    const o = (j * N + i) * 4;
    img.data[o] = 128 + Math.sign(u) * ex / len * m * 127;
    img.data[o + 1] = 128 + Math.sign(v) * ey / len * m * 127;
    img.data[o + 2] = 128; img.data[o + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  fe.setAttribute('href', c.toDataURL());
})();

/* Brillo del vidrio que sigue al mouse (solo actualiza dos variables CSS) */
addEventListener('pointermove', e => {
  const el = e.target.closest?.('.lg');
  if (!el || el.classList.contains('nav')) return;
  const r = el.getBoundingClientRect();
  el.style.setProperty('--mx', (e.clientX - r.left) / r.width * 100 + '%');
  el.style.setProperty('--my', (e.clientY - r.top) / r.height * 100 + '%');
}, { passive: true });

$$('.fx-bg').forEach(fxBg);
$$('.fx-ribbon').forEach(fxRibbon);

/* ================= Tarjetas del hero =================
   Se arman con la lista #heroMsgs del HTML. Las grandes rotan arriba (s1) y las chicas abajo (s2), desfasadas. */
(function chips() {
  const msgs = $$('#heroMsgs li').map(li => ({ html: li.innerHTML.trim(), ...li.dataset }));
  const lanes = [
    { slot: $('.chip-slot.s1'), list: msgs.filter(m => m.size !== 'sm'), i: 0 },
    { slot: $('.chip-slot.s2'), list: msgs.filter(m => m.size === 'sm'), i: 0 },
  ];
  const avatar = m => m.avatar === 'rumor'
    ? '<span class="chip-av av-rumor"><img src="assets/isotipo-blanco.svg" alt=""></span>'
    : `<span class="chip-av av-logo${'avatarWide' in m ? ' av-wide' : ''}"${m.avatarBg ? ` style="background:${m.avatarBg}"` : ''}><img src="${m.avatar}" alt=""></span>`;
  const make = m => {
    const el = document.createElement('div');
    el.className = `chip tone-${m.tone || 'light'} size-${m.size || 'lg'}`;
    el.innerHTML = `<span class="chip-typing"><i></i><i></i><i></i></span><p class="chip-text">${m.html}</p>
      <div class="chip-by">${avatar(m)}<span>${m.by || 'Rumor'}</span></div>`;
    if ('typing' in m && !reduce) {
      el.classList.add('is-typing');
      setTimeout(() => el.classList.remove('is-typing'), 1500);
    }
    return el;
  };
  const show = lane => {
    if (!lane.list.length || lane.slot.offsetParent === null) return;
    const old = lane.slot.firstElementChild;
    if (old) { old.classList.remove('on'); setTimeout(() => old.remove(), 900); }
    const el = make(lane.list[lane.i++ % lane.list.length]);
    lane.slot.appendChild(el);
    requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add('on')));
  };
  lanes.forEach((lane, k) => setTimeout(() => {
    show(lane);
    if (!reduce) setInterval(() => show(lane), 6000);
  }, 900 + k * 3000));
})();

/* ================= Reveal al hacer scroll ================= */
const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
}), { threshold: .15, rootMargin: '0px 0px -8% 0px' });
$$('.rv, .pack').forEach(el => io.observe(el));
const revealHero = () => $$('.hero .rv').forEach((el, i) => setTimeout(() => el.classList.add('in'), 150 + i * 140));

/* ================= Entrada =================
   Pantalla azul → aparece un cuadrado crema → se transforma en hexágono y en R → la R se abre como ventana y muestra la web. */
(function intro() {
  const box = $('#intro');
  let seen = false; try { seen = sessionStorage.getItem('rumorIntro') === '1'; } catch (e) {}
  const finish = () => { box?.classList.add('done'); document.body.classList.remove('intro-on'); revealHero(); };
  if (!box || reduce || seen) { finish(); return; }
  try { sessionStorage.setItem('rumorIntro', '1'); } catch (e) {}
  const SQ = [[22,22],[41,22],[60,22],[78,22],[78,40],[78,60],[78,78],[64,78],[50,78],[36,78],[22,78],[22,64],[22,50],[22,36],[22,29]];
  const HX = [[34,16],[50,16],[66,16],[84,34],[84,50],[84,66],[66,84],[58,84],[50,84],[34,84],[16,66],[16,58],[16,50],[16,42],[16,34]];
  const RR = [[0,0],[71.5,0],[100,24],[90,41.5],[50,68.5],[76,68.5],[100,98],[65,100],[46,72],[0,100],[0,74],[29,50],[54,33],[51,25],[0,25]].map(([x, y]) => [25 + x * .5, 18 + y * .64]);
  const lerp = (a, b, k) => a.map((p, i) => [p[0] + (b[i][0] - p[0]) * k, p[1] + (b[i][1] - p[1]) * k]);
  const io = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const seg = (t, a, b) => clamp01((t - a) / (b - a));
  const hole = $('#introHole'), shape = $('#introShape');
  const path = (pts, cx, cy, size, rot) => {
    const r = rot * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
    return 'M' + pts.map(([x, y]) => { const dx = (x - 50) / 100 * size, dy = (y - 50) / 100 * size; return (cx + dx * c - dy * s).toFixed(1) + ' ' + (cy + dx * s + dy * c).toFixed(1); }).join('L') + 'Z';
  };
  const t0 = performance.now();
  (function frame(now) {
    const t = (now - t0) / 1000, W = innerWidth, H = innerHeight, base = Math.min(W, H) * .34;
    const m = seg(t, .55, 1.45) * 2;
    const pts = m < 1 ? lerp(SQ, HX, io(m)) : lerp(HX, RR, io(m - 1));
    const rot = -8 * (1 - io(seg(t, .3, 1.45)));
    const appear = io(seg(t, .15, .55));
    const open = io(seg(t, 1.7, 2.6));                      // la R crece como ventana
    const size = base * (.7 + .3 * appear) * (1 + open * (Math.hypot(W, H) / base * 3.2));
    const d = path(pts, W / 2, H / 2, size, rot);
    shape.setAttribute('d', d); shape.style.opacity = appear * (1 - io(seg(t, 1.6, 1.9)));
    hole.setAttribute('d', t >= 1.6 ? d : '');
    if (t > 1.95 && !box.dataset.hero) { box.dataset.hero = 1; document.body.classList.remove('intro-on'); revealHero(); }
    if (t < 2.65) requestAnimationFrame(frame); else box.classList.add('done');
  })(t0);
})();

/* ================= Scroll: nav, nosotros, reel, packs ================= */
const nav = $('#nav');
const glassRow = $('.glass-row'), glass = $$('.glass');
const heroFade = $$('.hero-inner, .chips');
const reelFrame = $('#reelFrame');
const packs = $$('.pack');

function onScroll() {
  const vh = innerHeight;
  nav.classList.toggle('scrolled', scrollY > 40);
  const under = document.elementsFromPoint(innerWidth / 2, nav.offsetHeight / 2).find(el => !nav.contains(el));
  nav.classList.toggle('on-dark', !!under?.closest('.dark'));

  // Hero: mientras el bloque azul lo tapa, el contenido se aleja un poco
  const hk = reduce ? 0 : clamp01(scrollY / vh);
  heroFade.forEach(el => { el.style.opacity = 1 - hk * .7; el.style.transform = `translate3d(0,${-hk * 8}vh,0) scale(${1 - hk * .06})`; });

  // Nosotros: las tres cifras aparecen juntas cuando entran en pantalla
  if (glassRow) {
    const on = glassRow.getBoundingClientRect().top < vh * .9;
    glass.forEach(g => g.classList.toggle('on', on));
  }


  // Reel: el marco se expande al entrar en pantalla
  if (reelFrame) {
    const rr = reelFrame.getBoundingClientRect();
    const k = ease(clamp01((vh - rr.top) / (vh * .9)));
    reelFrame.style.width = (innerWidth < 760 ? 92 : 82) + k * (innerWidth < 760 ? 8 : 18) + '%';
    reelFrame.style.borderRadius = 18 - k * 18 + 'px';
  }

  // Packs: la card de atrás se achica cuando la siguiente se apila encima
  packs.forEach((pk, i) => {
    const nx = packs[i + 1];
    const cs = getComputedStyle(pk);
    if (!nx || cs.position !== 'sticky') { pk.style.transform = ''; return; }
    const d = clamp01(1 - (nx.getBoundingClientRect().top - parseFloat(cs.top)) / vh);
    pk.style.transform = `scale(${1 - d * .06})`;
  });

}
addEventListener('scroll', () => requestAnimationFrame(onScroll), { passive: true });
addEventListener('resize', onScroll);
onScroll();

/* ================= Reel ================= */
(function reel() {
  const v = $('#reelVideo'), ph = $('#reelPh');
  if (!v) return;
  // el placeholder animado queda solo por si el video no carga
  v.addEventListener('loadeddata', () => ph.classList.add('hide'));
  new IntersectionObserver(([e]) => {
    if (!v.readyState) return;
    e.isIntersecting ? v.play().catch(() => {}) : v.pause();
  }, { threshold: .3 }).observe(v);
  v.addEventListener('canplay', () => v.play().catch(() => {}), { once: true });
})();

/* ================= Flujo "cómo trabajamos" ================= */
(function flow() {
  if (!$('#flow')) return; // el bloque está en servicios.html (#metodo)
  const steps = $$('#flow .flow-steps li'), res = $('#flowResult'), st = $('#flowStatus');
  if (reduce) { steps.forEach(s => s.classList.add('done')); res.classList.add('on'); st.textContent = 'Completado'; st.classList.add('done'); return; }
  let i = -1, timer = 0, running = false;
  const reset = () => { steps.forEach(s => s.className = ''); res.classList.remove('on'); st.textContent = 'En curso'; st.classList.remove('done'); i = -1; };
  const step = () => {
    if (i >= 0 && i < steps.length) steps[i].className = 'done';
    i++;
    if (i < steps.length) { steps[i].className = 'active'; timer = setTimeout(step, 1300); }
    else { res.classList.add('on'); st.textContent = 'Completado'; st.classList.add('done'); timer = setTimeout(() => { reset(); step(); }, 4200); }
  };
  new IntersectionObserver(([e]) => {
    if (e.isIntersecting && !running) { running = true; reset(); timer = setTimeout(step, 400); }
    else if (!e.isIntersecting && running) { running = false; clearTimeout(timer); }
  }, { threshold: .35 }).observe($('#flow'));
})();

/* ================= Fundacional: del boceto a la web lista (caso Ebert Prop) =================
   Ciclo de 11 s: boceto → marca (s1) → web (s2) → canales (s3) → landing recibiendo tráfico (s4) → vuelve a empezar. */
(function found() {
  const box = $('#found');
  if (!box) return;
  const checks = $$('.f-checks span', box), url = $('#fUrl'), STEPS = [.8, 2.6, 4.4, 6], CYCLE = 11;
  let stage = -1;
  loopWhenVisible(box, t => {
    const c = reduce ? 9 : t % CYCLE;
    const n = STEPS.filter(s => c >= s).length;
    if (n === stage) return;
    stage = n;
    for (let i = 1; i <= 4; i++) box.classList.toggle('s' + i, n >= i);
    checks.forEach(ch => ch.classList.toggle('on', n >= +ch.dataset.s));
    url.textContent = n >= 4 ? 'ebertprop.com.ar/casa-de-categoria-villa-del-lago' : 'ebertprop.com.ar';
  });
})();

/* ================= Acelerador: curva de lanzamiento animada ================= */
(function launch() {
  const box = $('#launch');
  if (!box) return;
  const line = $('#launchLine'), clip = $('#launchClipRect'), dot = $('#launchDot');
  const days = $('#launchDays'), pct = $('#launchPct'), goal = $('#launchGoal'), ms = $$('.ms', box);
  const L = line.getTotalLength(), CYCLE = 8, RUN = 5.5;
  const at = k => { const pt = line.getPointAtLength(L * k); return [pt.x / 4, pt.y / 2.6, pt.x]; }; // % del viewBox 400×260
  ms.forEach(m => { const [x, y] = at(+m.dataset.at); m.style.left = x + '%'; m.style.top = y + '%'; });
  const inOut = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  // La línea y el área se revelan juntas con el mismo recorte; el punto marca la punta.
  // Cada vez que la card vuelve a verse, el ciclo arranca de cero (D-30, 0%).
  let lastPct = -1;
  loopWhenVisible(box, t => {
    const k = reduce ? 1 : inOut(clamp01((t % CYCLE) / RUN));
    const [x, y, vx] = at(k);
    clip.setAttribute('width', vx);
    dot.style.left = x + '%'; dot.style.top = y + '%';
    const pc = Math.round(k * 100);
    if (pc !== lastPct) {
      lastPct = pc;
      pct.textContent = pc + '%';
      days.textContent = 'D-' + Math.round(30 * (1 - k));
      goal.classList.toggle('hit', pc === 100);
      ms.forEach(m => m.classList.toggle('on', k >= +m.dataset.at));
    }
  });
})();

/* ================= Cómo trabajamos: de ruido a estructura =================
   Las palabras llegan dispersas (data-x = desplazamiento en vw) y se alinean con el scroll.
   El recorrido se mide en "pasos" de scroll fijos (U ≈ 2 giros de rueda), no en % de la sección:
   0–1U se ordena el set A · 1.05–1.5U fundido al hombre · 1.1–2.1U se ordena el set B · 2.2U cierre.
   El avance sigue al scroll con un suavizado por tiempo, así no salta con cada giro de la rueda. */
(function words() {
  const sec = $('.words');
  if (!sec) return;
  const setA = $('.set-a'), setB = $('.set-b'), A = $$('.w', setA), Bw = $$('.w', setB);
  const phA = $('.ph-a'), phB = $('.ph-b');
  const STEPS = 2.2;            // largo total del bloque fijo, en U
  let U = 240;                  // px de scroll por set (se ajusta al alto de pantalla)
  const place = (ws, k) => ws.forEach(w => { w.style.transform = `translate3d(${+w.dataset.x * (1 - k)}vw,0,0)`; });
  const render = s => {
    const kA = ease(clamp01(s)), out = clamp01((s - 1.05) / .45), kB = ease(clamp01(s - 1.1));
    place(A, kA); place(Bw, kB);
    setA.style.opacity = 1 - out; setA.style.transform = `translateY(${-out * 6}vh)`;
    setB.style.opacity = out; setB.style.transform = `translateY(${(1 - out) * 6}vh)`;
    phB.style.opacity = out;
    phA.style.setProperty('--zoom', 1.06 - kA * .06);
    phB.style.setProperty('--zoom', 1.06 - kB * .06);
  };
  let target = 0, cur = -1, raf = 0, prev = 0;
  const tick = now => {
    const dt = Math.min(.05, (now - (prev || now)) / 1000);
    prev = now;
    cur = cur < 0 ? target : cur + (target - cur) * (1 - Math.exp(-dt / .3));
    if (Math.abs(target - cur) < .002) cur = target;
    render(cur);
    raf = cur !== target ? requestAnimationFrame(tick) : (prev = 0, 0);
  };
  const update = () => {
    target = reduce ? STEPS : Math.max(0, Math.min(STEPS, -sec.getBoundingClientRect().top / U));
    if (!raf) raf = requestAnimationFrame(tick);
  };
  const size = () => {
    U = Math.round(Math.min(320, Math.max(200, innerHeight * .28)));
    sec.style.height = innerHeight + STEPS * U + 'px';
  };
  // Que la palabra más larga entre en el ancho (por si la tipografía de respaldo es más ancha que la Myriad Condensed)
  const fit = () => [setA, setB].forEach(set => {
    set.style.fontSize = '';
    const max = Math.max(...$$('.w', set).map(w => w.offsetWidth)), room = innerWidth * .92;
    if (max > room) set.style.fontSize = parseFloat(getComputedStyle(set).fontSize) * room / max + 'px';
  });
  addEventListener('scroll', update, { passive: true });
  addEventListener('resize', () => { size(); fit(); update(); });
  document.fonts?.ready.then(fit);
  size(); fit(); update();
})();

/* ================= Casos: pestañas de clientes =================
   Cada botón muestra su panel; con flechas del teclado se pasa de cliente. */
(function cases() {
  const tabs = $$('.cs-tabs [role="tab"]'), panels = $$('.cs-panel');
  if (!tabs.length) return;
  const go = i => {
    tabs.forEach((t, k) => { t.classList.toggle('on', k === i); t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; });
    panels.forEach((p, k) => {
      p.hidden = k !== i; p.classList.toggle('on', k === i);
      const v = $('video', p);
      if (!v) return;
      if (k === i) { v.preload = 'auto'; v.currentTime = 0; if (!reduce && caseInView) v.play().catch(() => {}); } else v.pause();
    });
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => go(i));
    t.addEventListener('keydown', e => {
      const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
      if (!d) return;
      e.preventDefault();
      const n = (i + d + tabs.length) % tabs.length;
      go(n); tabs[n].focus();
    });
  });
  // el video del caso abierto corre solo mientras el bloque está en pantalla
  let caseInView = false;
  new IntersectionObserver(es => es.forEach(e => {
    caseInView = e.isIntersecting;
    const v = $('.cs-panel.on video');
    if (v) caseInView && !reduce ? v.play().catch(() => {}) : v.pause();
  }), { threshold: .2 }).observe($('#casos'));
  go(0);
})();

/* ================= Trabajos =================
   Los videos de la grilla corren solo mientras están en pantalla. */
(function work() {
  const vids = $$('.wk video');
  if (!vids.length) return;
  const vio = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target;
    if (e.isIntersecting) { v.preload = 'auto'; if (!reduce) v.play().catch(() => {}); } else v.pause();
  }), { rootMargin: '200px 0px' });
  vids.forEach(v => vio.observe(v));
})();

/* ================= Dónde trabajamos =================
   Países con varias ciudades: sus fotos se van alternando (cada país a su ritmo). */
$$('.place').forEach((p, k) => {
  const sets = ['.place-shape', '.place-full'].map(s => $$(s + ' img', p));
  const n = sets[0].length;
  if (n < 2 || reduce) return;
  let i = 0;
  setTimeout(() => setInterval(() => {
    i = (i + 1) % n;
    sets.forEach(imgs => imgs.forEach((im, j) => im.classList.toggle('on', j === i)));
  }, 1600), k * 400);
});

/* ================= Acordeón de servicios ================= */
(function services() {
  const items = $$('#acc .acc-item');
  if (!items.length) return;
  let inView = false;
  const sync = () => items.forEach(it => {
    const m = $('.acc-media', it); if (!m) return;
    const [vs, vf] = $$('video', m), on = it.classList.contains('open') && inView && !reduce, full = m.matches(':hover');
    [[vs, on && !full], [vf, on && full]].forEach(([v, play]) => { if (play) { v.preload = 'auto'; v.play().catch(() => {}); } else v.pause(); });
  });
  items.forEach(item => {
    item.querySelector('button').addEventListener('click', () => {
      const open = item.classList.contains('open');
      items.forEach(x => { x.classList.remove('open'); x.querySelector('button').setAttribute('aria-expanded', 'false'); });
      if (!open) { item.classList.add('open'); item.querySelector('button').setAttribute('aria-expanded', 'true'); }
      sync();
    });
    const m = $('.acc-media', item);
    if (m) { m.addEventListener('mouseenter', () => requestAnimationFrame(sync)); m.addEventListener('mouseleave', () => requestAnimationFrame(sync)); }
  });
  new IntersectionObserver(es => es.forEach(e => { inView = e.isIntersecting; sync(); }), { threshold: .1 }).observe($('#acc'));
})();

/* ================= Contadores del caso ================= */
const cio = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return;
  cio.unobserve(e.target);
  const el = e.target, to = +el.dataset.count, pre = el.dataset.prefix || '', suf = el.dataset.suffix || '';
  if (reduce) return;
  const t0 = performance.now();
  (function tick() {
    const k = ease(clamp01((performance.now() - t0) / 1600));
    el.textContent = pre + Math.round(to * k) + suf;
    if (k < 1) requestAnimationFrame(tick);
  })();
}), { threshold: .6 });
$$('[data-count]').forEach(el => cio.observe(el));

/* ================= Testimonios en video ================= */
(function lightbox() {
  const lb = $('#lightbox');
  if (!lb) return;
  const v = $('video', lb);
  const close = () => { v.pause(); v.removeAttribute('src'); lb.hidden = true; };
  $$('.t-card').forEach(c => c.addEventListener('click', () => {
    if (!c.dataset.video) return;
    v.src = c.dataset.video; lb.hidden = false; v.play().catch(() => {});
  }));
  $('.lb-close', lb).addEventListener('click', close);
  lb.addEventListener('click', e => { if (e.target === lb) close(); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && !lb.hidden) close(); });
})();
