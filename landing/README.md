# Landing · Rumor 2026

Landing estática (HTML + CSS + JS, sin build). Abrir `landing/index.html` servida por HTTP
(ej. `npx serve landing`) o subir la carpeta tal cual a cualquier hosting.

## Estructura
Orden pensado para conversión: primero quién somos y qué hacemos, después cómo y cómo contratarnos, y recién ahí prueba y contacto.
1. **Hero** – modo claro: fondo vivo en WebGL (niebla azul sobre crema + cinta de luz) con mensajes flotantes de logros en liquid glass.
2. **Marcas** – "Trabajamos con" + marquee de clientes.
3. **Nosotros** – fondo gaussiano claro en movimiento; las 3 cards de vidrio (+3 años, +60 clientes, 82%) aparecen juntas al entrar la sección.
4. **Reel** – marco que se expande al scrollear, con el claim "Lo que hacemos, en movimiento." encima. Video: `assets/reel-trabajos.mp4` (1920×1080, 24,6 s en loop, sin audio, ~7 MB) con portada `assets/reel-trabajos-poster.jpg`. Si el video no carga, se ve un placeholder animado.
5. **Cómo trabajamos (de ruido a estructura)** – sección fija: sobre la mujer se ordenan DIAGNÓSTICO · ESTRATEGIA · DATOS, funde al hombre y se ordenan MARCA · WEB · PAUTA · CRM; cierra con "De ruido a estructura." + botón de vidrio. Las palabras se editan en el HTML (`data-x` = cuánto arrancan desplazadas, en vw).
   - El bloque anterior (claim + animación de pasos) quedó guardado en `bloques/como-trabajamos.html` para la futura página "Cómo trabajamos / Nosotros".
6. **Packs** – 3 bloques estilo Fuel: Fundacional a todo el ancho (texto + animación del caso Ebert) y abajo Estrategia 360 y Acelerador lado a lado.
7. **Servicios** – acordeón de 9 servicios; a la izquierda claim + botón "Agendá un diagnóstico gratuito".
8. **Casos** – carrusel con 3 casos (Finteem, Tourkess Travel, Ebert Prop): pestañas, flechas, puntos y deslizar con el dedo. Los datos pendientes están marcados en amarillo con `class="falta"`: buscar "falta" en `index.html` para completarlos.
9. **Testimonios** – cards de video; completar `data-video="assets/testimonios/x.mp4"` en cada `.t-card`.
10. **Preguntas frecuentes** – acordeón cerrado por defecto (`<details>`). Las respuestas tienen que coincidir con el schema FAQPage del `<head>`.
11. **Hablemos** – bloque CTA con botón a WhatsApp (+54 9 3541 54-9822).

## Página de servicios (borrador)
`servicios.html` + `servicios.css` + `servicios.js`. Usa también `styles.css` y `script.js` del home, así que un cambio de estilo general impacta en las dos.
- Orden: header (niebla azul donde aparecen y se van los servicios, de a tres) · acordeón de servicios · método (animación de pasos) · plataformas · marcas · preguntas frecuentes (con su schema en el `<head>`) · Hablemos con dos caminos.
- Se puede linkear a un servicio puntual: `servicios.html#marca`, `#web`, `#social`, `#paid`, `#ia`, `#inbound`.
- Todavía no está linkeada desde el home y tiene `noindex`. Al publicarla: sacar `noindex`, sumarla a `sitemap.xml` y linkearla en el menú.

## Página Nosotros (borrador)
`nosotros.html` + `nosotros.css` + `nosotros.js`. Usa también `styles.css`, `servicios.css` y `script.js`.
- Header (reel de trabajos dentro de la R, que se abre al scrollear) · quiénes somos con tres datos · equipo · marcas · Hablemos.
- Tono: corto y de empresa. Se habla del equipo, no de "tres socios", y no se cuenta la historia.
- Fotos del equipo: blanco y negro, fondo oscuro, de frente, 4:5 (1200×1500), en `assets/equipo/`. Reemplazan a cada `.tm-falta`.
- Todavía no está linkeada desde el home ni desde servicios, y tiene `noindex`.

## Políticas (borrador) y 404
`politicas.html` (privacidad, cookies y aviso legal) y `404.html` comparten `legal.css`, además de `styles.css` y `script.js`.
- **Políticas:** está linkeada en el pie de todas las páginas. Antes de publicar: completar titular, CUIT y domicilio (buscar `class="falta"`), sacar `noindex` y sumarla a `sitemap.xml`.
- **Cookies:** el texto dice que el sitio no usa cookies ni medición. Si se suma Meta Pixel, Google Analytics o similar, hay que reescribir esa sección y el resumen del header, y pedir permiso antes de cargarlos. Lo mismo si se agrega un formulario (sección Privacidad).
- **404:** el servidor la muestra en cualquier dirección que no exista, por eso sus rutas empiezan con `/`. El cero es la forma de Rumor (`placeShape`).

## Editar
- Tarjetas del hero: lista `#heroMsgs` en `index.html` (texto real en el HTML). Cada una define tamaño (`data-size` lg/sm), color (`data-tone` light/dark/blue), si muestra "escribiendo…" (`data-typing`) y el avatar (`data-avatar` + `data-by`).
- Colores: variables en `:root` de `styles.css`.
- Tipografías: **Myriad Pro** para títulos y claims (Black; acentos en SemiExtended Light Italic; números y servicios en SemiExtended; Condensed Black en el bloque "de ruido a estructura") y **Arial** para párrafos.
  - Para que la vean todos los visitantes: en fonts.adobe.com crear un *Web Project* con Myriad Pro (Light, Regular, Semibold, Bold, Black y sus SemiExtended) y pegar el `<link>` del kit en `index.html` donde indica el comentario. Agregar el dominio al proyecto.
  - Alternativa: subir los `.woff2` (con licencia web) a `assets/fonts/` con los nombres de `fonts.css` (ej. `MyriadPro-Black.woff2`).
  - Si Myriad Pro está instalada en la compu, el navegador ya la usa localmente.

## SEO y seguridad (ya incluido)
- `index.html`: título y descripción para Google, URL canónica, vista previa al compartir (Open Graph / X con `og-image.jpg`), favicon y datos estructurados (schema.org) con teléfono, mail y redes.
- `robots.txt` y `sitemap.xml`: para que Google rastree el sitio. Dar de alta el sitemap en Google Search Console.
- `.htaccess`: fuerza HTTPS y dominio sin `www`, cabeceras de seguridad, compresión y caché. Incluye una CSP comentada para activar cuando estén definidos los scripts externos (Pixel, GA…).
- `404.html`: página de error con la marca (ver "Políticas y 404").
- **Dominio:** todo apunta a `https://rumoragencia.com/`. Si el dominio es otro, reemplazarlo en `index.html`, `robots.txt` y `sitemap.xml`.

## Liquid glass
Clase `.lg` en `styles.css`: desenfoque + tinte + brillo que sigue al mouse + bordes de luz. En Chrome/Edge se suma
la curvatura del fondo: `#lg-lens` (lente tipo Apple, el mapa lo genera `script.js`) en cards y botones, y `#lg-distort-soft`
en la barra y los packs. Cada elemento ajusta `--lg-tint`, `--lg-blur`, `--lg-filter` y `--lg-inset`.
El texto dentro de un `.lg` tiene que ir dentro de una etiqueta (ej. `<span>`) para quedar por encima del vidrio.

## Copy
Versión 2 (dic 2026, con SEO y GEO). Palabras que no se usan en la landing: ruido, orden (y variantes), criterio.
No publicar datos [PENDIENTE] ni imágenes ilustrativas como si fueran reales.
