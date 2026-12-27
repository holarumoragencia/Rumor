/* Rumor · Página Nosotros. Usa clamp01, reduce y $ de script.js.
   Header: el video ocupa toda la pantalla y se ve a través de la R; al scrollear, la R se abre hasta mostrarlo entero. */
(function openR() {
  const sec = $('.nh'), win = $('.nh-win');
  if (!sec) return;
  const copy = $('.nh-copy'), vid = $('video', win);
  // Los mismos 15 puntos en las dos formas, en una caja de 0 a 1 (salen de placeShape, en styles.css)
  const R = [[0, 0], [.715, 0], [1, .24], [.9, .415], [.5, .685], [.76, .685], [1, .98], [.65, 1], [.46, .72], [0, 1], [0, .74], [.29, .5], [.54, .33], [.51, .25], [0, .25]];
  const Q = [[0, 0], [.34, 0], [.68, 0], [1, 0], [1, .32], [1, .68], [1, 1], [.75, 1], [.5, 1], [.25, 1], [0, 1], [0, .75], [0, .5], [0, .25], [0, .125]];
  const draw = () => {
    const w = innerWidth, h = $('.nh-pin').offsetHeight, phone = w <= 760;
    const p = reduce ? 0 : clamp01(-sec.getBoundingClientRect().top / (sec.offsetHeight - h) * 1.2);
    const e = p * p * (3 - 2 * p);
    const rh = phone ? Math.min(h * .4, w * .92) : Math.min(h * .72, w * .46), rw = rh * .8;
    const x = phone ? (w - rw) / 2 : Math.min(w - 40, (w + 1280) / 2) - rw, y = phone ? h - rh - 36 : (h - rh) / 2 + 30;
    win.style.clipPath = 'polygon(' + R.map((r, i) => {
      const X = (x + r[0] * rw) * (1 - e) + Q[i][0] * w * e, Y = (y + r[1] * rh) * (1 - e) + Q[i][1] * h * e;
      return X.toFixed(1) + 'px ' + Y.toFixed(1) + 'px';
    }).join() + ')';
    // Adentro de la R el video se ve entero, en chico; crece junto con la forma
    const z = Math.max(rh * 1.06 / h, rw * 1.06 / w), k = z + (1 - z) * e;
    vid.style.transform = `translate(${((x + rw / 2 - w / 2) * (1 - e)).toFixed(1)}px, ${((y + rh / 2 - h / 2) * (1 - e)).toFixed(1)}px) scale(${k.toFixed(4)})`;
    const o = clamp01(1 - p * 3.2);
    copy.style.opacity = o;
    copy.style.visibility = o ? 'visible' : 'hidden';
  };
  // Arranca en el cartel "llevá tu marca a otro nivel", pasa a "¿Hablan de vos?" y sigue en loop
  const start = () => { vid.currentTime = 21.9; };
  if (vid.readyState) start(); else vid.addEventListener('loadedmetadata', start, { once: true });
  let raf = 0;
  const ask = () => { raf = raf || requestAnimationFrame(() => { raf = 0; draw(); }); };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', ask);
  if (reduce) { vid.removeAttribute('autoplay'); vid.pause(); }
  draw();
})();
