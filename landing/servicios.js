/* Rumor · Página de servicios. Usa $, $$ y reduce de script.js. */

/* Header: los servicios aparecen dentro de la niebla y se van, de a tres y desfasados.
   Cada fila alterna dos servicios (1 y 4, 2 y 5, 3 y 6). La misma fuerza mueve el texto y la sombra del shader. */
(function clouds() {
  const box = $('#clouds'), fog = $('#svFog');
  if (!box) return;
  const names = $$('.cloud', box), LANES = 3;
  if (reduce) { box.classList.add('still'); return; }
  const LIFE = 8.4, IN = 1.4, OUT = 1.3;                  // segundos que vive cada nombre
  const smooth = x => x * x * (3 - 2 * x);
  fog.clouds = new Float32Array(LANES * 4);
  // Lugar de cada nombre en coordenadas del shader (0 a 1, con el cero abajo)
  let spots = [];
  const measure = () => {
    const f = fog.getBoundingClientRect(), b = box.getBoundingClientRect();
    spots = names.map(n => [(b.left - f.left + n.offsetLeft) / f.width, 1 - (b.top - f.top + n.offsetTop) / f.height, n.offsetWidth * .62 / f.width]);
  };
  new ResizeObserver(measure).observe(fog); document.fonts?.ready.then(measure); measure();
  loopWhenVisible(box, t => {
    const shown = new Map();
    for (let l = 0; l < LANES; l++) {
      const time = t + (LANES - 1 - l) * LIFE / LANES * .85; // las filas van desfasadas
      const turn = Math.floor(time / LIFE), a = time - turn * LIFE, i = l + turn % 2 * LANES;
      const k = Math.min(smooth(clamp01(a / IN)), smooth(clamp01((LIFE - a) / OUT)), smooth(clamp01((t - l * .35) / 1.4)));
      const [x, y, w] = spots[i], drift = a / LIFE - .5;
      fog.clouds.set([x + drift * .012, y + drift * .02, w, k], l * 4);
      shown.set(i, [k, a > LIFE / 2, drift]);
    }
    names.forEach((n, i) => {
      const [k, leaving, drift] = shown.get(i) || [0];
      n.style.visibility = k > .01 ? 'visible' : 'hidden';
      if (k <= .01) return;
      const txt = smooth(clamp01((k - .25) / .75));       // primero la sombra, después el nombre
      n.style.opacity = txt;
      n.style.filter = txt < 1 ? `blur(${((1 - txt) * 14).toFixed(1)}px)` : 'none';
      n.style.transform = `translate(-50%, -50%) translateY(${(-drift * 16).toFixed(1)}px) scale(${leaving ? 1 + (1 - txt) * .06 : .96 + txt * .04})`;
    });
  });
})();

/* Links a un servicio (servicios.html#web): abre su fila y la lleva arriba */
(function deepLinks() {
  const open = () => {
    const item = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    if (!item || !item.classList.contains('acc-item')) return;
    if (!item.classList.contains('open')) $('button', item).click();
    setTimeout(() => item.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' }), 580); // cuando terminó de abrirse
  };
  addEventListener('hashchange', open);
  $$('.cloud').forEach(a => a.addEventListener('click', () => { if (a.hash === location.hash) open(); }));
  open();
})();
