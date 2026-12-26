// node grabar.cjs <escena> <salida.mp4> [fps]  → dibuja render(t) cuadro por cuadro y lo manda a ffmpeg
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const [, , escena, salida, fpsArg] = process.argv;
const FPS = +(fpsArg || 30);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 1080 } });
  await p.goto('file://' + __dirname + '/' + escena.replace(/#.*/, '') + (escena.includes('#') ? '#' + escena.split('#')[1] : ''), { waitUntil: 'load' });
  await p.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
  const dur = await p.evaluate(() => window.DUR);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '24',
    '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', salida], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(dur * FPS);
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => window.render(t), i / FPS);
    const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await b.close();
  console.log(escena, n, 'cuadros ->', salida);
})();
