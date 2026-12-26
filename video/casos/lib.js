// Utilidades de escena: render(t) se llama con el segundo exacto de cada cuadro.
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const out = x => 1 - Math.pow(1 - cl(x), 3);
// progreso 0..1 entre a y b (segundos)
const seg = (t, a, b) => cl((t - a) / (b - a));
// aparece (0→1) en [a, a+d] y desaparece en [b, b+d]
const life = (t, a, b, d = .45) => Math.min(out(seg(t, a, a + d)), 1 - ease(seg(t, b, b + d)));
const set = (el, o) => { for (const k in o) el.style[k] = o[k]; };
