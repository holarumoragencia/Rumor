// Graba un recorrido corto de cada artefacto (1440x900) para el video de "Automatizaciones con IA".
const { chromium } = require('playwright');
const fs = require('fs');
const D = '/tmp/claude-0/-home-user-Rumor/5432ccf3-9810-58db-af3a-5d6aefc7c302/scratchpad/ia/';
const W = 1440, H = 900;
const wait = ms => new Promise(r => setTimeout(r, ms));

// scroll suave hasta y (px) en ms
const glide = (p, y, ms) => p.evaluate(([y, ms]) => new Promise(res => {
  const y0 = scrollY, t0 = performance.now();
  const e = x => x * x * (3 - 2 * x);
  (function f(t) { const k = Math.min(1, (t - t0) / ms); scrollTo(0, y0 + (y - y0) * e(k)); k < 1 ? requestAnimationFrame(f) : res(); })(t0);
}), [y, ms]);

const steps = {
  async pluni(p) {
    await p.locator('text=Más tarde').first().click().catch(() => {});
    await wait(600);
    return async () => { await wait(500); await p.mouse.move(700, 300); await glide(p, 220, 2400); await wait(400); };
  },
  async 'umami-calc'(p) {
    return async () => { await wait(400); await glide(p, 520, 2600); await wait(400); };
  },
  async gemini(p) {
    return async () => { await wait(400); await glide(p, 420, 2600); await wait(400); };
  },
  async bf(p) {
    return async () => {
      await wait(500);
      await glide(p, 520, 1400);
      const toggles = p.locator('input[type=checkbox], [role=switch], button[aria-pressed]');
      const n = Math.min(await toggles.count(), 3);
      for (let i = 0; i < n; i++) { await toggles.nth(i).click({ force: true }).catch(() => {}); await wait(450); }
      await wait(400);
    };
  },
};

(async () => {
  const b = await chromium.launch();
  for (const n of Object.keys(steps)) {
    // primero se carga la página sin grabar (para no grabar la carga), después se graba en un contexto nuevo
    const ctx = await b.newContext({ viewport: { width: W, height: H }, recordVideo: { dir: D + 'rec-' + n, size: { width: W, height: H } } });
    const p = await ctx.newPage();
    const t0 = Date.now();
    await p.goto('file://' + D + n + '.html', { waitUntil: 'load' });
    await wait(2500);
    const run = await steps[n](p);
    const start = (Date.now() - t0) / 1000;
    await run();
    const end = (Date.now() - t0) / 1000;
    const vid = p.video();
    await ctx.close();
    const path = await vid.path();
    fs.writeFileSync(D + 'rec-' + n + '.json', JSON.stringify({ path, start, end }));
    console.log(n, start.toFixed(1), end.toFixed(1), path);
  }
  await b.close();
})();
