// Logos en PNG para imprimir sobre el celular. Uso: node textures.cjs <carpeta_tmp>
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node22/lib/node_modules/playwright')); }
const path = require('path'), out = process.argv[2], A = path.join(__dirname, '../assets');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'final.html'));
  for (const [n, f, w] of [['logo', 'logotipo-blanco', 1200], ['iso', 'isotipo-blanco', 700], ['logo_fin', 'logotipo-agencia-azul', 1600]]) {
    await p.evaluate(([s, w]) => { document.body.dataset.solo = 1; document.body.innerHTML = `<img id=i src="${s}" style="width:${w}px;display:block">`; return document.getElementById('i').decode(); }, ['../assets/' + f + '.svg', w]);
    await (await p.$('#i')).screenshot({ path: `${out}/${n}.png`, omitBackground: true });
  }
  await p.goto('file://' + path.join(__dirname, 'final.html')); await p.evaluate(() => document.fonts.ready);
  await p.setViewportSize({ width: 2400, height: 2600 });
  for (const n of ['web', 'ad', 'wa']) { const e = await p.$('#' + n); if (e) await e.screenshot({ path: `${out}/${n}.png` }); }
  await b.close();
})();
