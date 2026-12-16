#!/usr/bin/env node
// Renderiza el reel cuadro a cuadro con Chromium y arma el MP4 final con voz + música de fondo.
// Uso: node render.cjs            → out/reel-claude-duet.mp4
//      node render.cjs --still 20 → out/still-20.png
//      node render.cjs --sheet    → out/sheet.png (hoja de contactos, 1 cuadro cada 2 s)
const path = require('path'), fs = require('fs'), { spawnSync } = require('child_process');
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node22/lib/node_modules/playwright')); }
const argv = process.argv.slice(2), arg = k => { const i = argv.indexOf('--' + k); return i < 0 ? undefined : (argv[i + 1] ?? true); };
const FPS = 30, WORKERS = Number(arg('workers') || 4);
const DIR = __dirname, OUT = path.join(DIR, 'out'), FR = path.join(DIR, 'work', 'render');
const VOICE = arg('voice') || path.join(DIR, 'work', 'source.mp4');
const MUSIC = arg('music') || path.join(DIR, 'work', 'music.wav');

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => { console.error('page error:', e); process.exit(1); });
  await page.goto('file://' + path.join(DIR, 'index.html') + '?capture');
  await page.evaluate(() => document.fonts.ready);
  return page;
}
const shot = (page, t, file, type = 'jpeg') => page.evaluate(t => window.seek(t), t)
  .then(() => page.screenshot({ path: file, type, ...(type === 'jpeg' ? { quality: 93 } : {}) }));

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  if (arg('still') !== undefined) {
    const page = await openPage(browser); const t = Number(arg('still'));
    await shot(page, t, path.join(OUT, `still-${t}.png`), 'png'); console.log(`out/still-${t}.png`);
    return browser.close();
  }
  if (arg('sheet')) {
    const page = await openPage(browser); const dir = path.join(DIR, 'work', 'sheet');
    fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const step = Number(arg('step') || 2), from = Number(arg('from') || 0), to = Number(arg('to') || 91);
    let n = 0; for (let t = from; t < to; t += step) await shot(page, t, path.join(dir, `s${String(n++).padStart(3, '0')}.jpg`));
    await browser.close();
    spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(dir, 's%03d.jpg'), '-vf', 'scale=216:384,tile=8x' + Math.ceil(n / 8), '-frames:v', '1', path.join(OUT, 'sheet.png')], { stdio: 'inherit' });
    return console.log('out/sheet.png');
  }
  const duration = await (await openPage(browser)).evaluate(() => window.DURATION);
  const total = Math.round(duration * FPS);
  if (arg('audio-only')) await browser.close();   // reusa los cuadros ya renderizados en work/render
  else {
  fs.rmSync(FR, { recursive: true, force: true }); fs.mkdirSync(FR, { recursive: true });
  let done = 0;
  await Promise.all([...Array(WORKERS)].map(async (_, w) => {
    const page = await openPage(browser);
    for (let f = w; f < total; f += WORKERS) {
      await shot(page, f / FPS, path.join(FR, `f${String(f).padStart(5, '0')}.jpg`));
      if (++done % 60 === 0) process.stdout.write(`\r${done}/${total}`);
    }
  }));
  await browser.close();
  console.log(`\r${total}/${total} cuadros`);
  }

  // Audio: voz normalizada + música baja que además se "agacha" cuando habla (sidechain)
  const file = path.join(OUT, 'reel-claude-duet.mp4');
  const fc = [
    `[1:a]aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=9,apad=whole_dur=${duration}[v]`,
    `[v]asplit=2[voz][key]`,
    `[2:a]aresample=48000,atrim=0:${duration},volume=0.16,afade=t=in:d=0.6,afade=t=out:st=${duration - 2.2}:d=2.2[mus]`,
    `[mus][key]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=450[musd]`,
    `[voz][musd]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]`,
  ].join(';');
  const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(FR, 'f%05d.jpg'),
    '-i', VOICE, '-i', MUSIC, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
    '-t', String(duration), '-movflags', '+faststart', file], { stdio: 'inherit' });
  if (r.status !== 0) process.exit(r.status);
  console.log(file);
})();
