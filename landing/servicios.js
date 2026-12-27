/* Rumor · Página de servicios. Usa $, $$ y reduce de script.js. */

/* Header: las piezas están sueltas con su rótulo, se unen en la R y vuelven a soltarse.
   Con el mouse encima (o un rótulo en foco) quedan sueltas, para poder elegir un servicio. */
(function pieces() {
  const box = $('#pzs');
  if (!box) return;
  if (reduce) return; // sin animación: quedan las piezas con sus rótulos
  const LOOSE = 4200, JOINED = 3400;
  let timer = 0, hold = false, seen = false;
  const set = joined => {
    clearTimeout(timer);
    box.classList.toggle('joined', joined);
    if (seen && !hold) timer = setTimeout(() => set(!joined), joined ? JOINED : LOOSE);
  };
  const pause = v => () => { hold = v; set(false); };
  box.addEventListener('mouseenter', pause(true)); box.addEventListener('mouseleave', pause(false));
  box.addEventListener('focusin', pause(true)); box.addEventListener('focusout', pause(false));
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; set(false); }, { threshold: .2 }).observe(box);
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
  $$('.pz-tag').forEach(a => a.addEventListener('click', () => { if (a.hash === location.hash) open(); }));
  open();
})();
