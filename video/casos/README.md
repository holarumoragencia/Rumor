# Presentación de clientes (bloque "Lo que construimos junto a nuestros clientes")

Una sola animación de Rumor (`presenta.html`, 540×1080, 9 s en loop) que cambia el logo y la paleta según el cliente:
la forma de Rumor (cuadrado → hexágono → R → rombo) con el isotipo, la pasarela de logos y el cierre con nombre y rubro.

```
node grabar.cjs 'presenta.html#ebert' ../../landing/assets/casos/caso-ebert.mp4
node grabar.cjs 'presenta.html#tourkess' ../../landing/assets/casos/caso-tourkess.mp4
node grabar.cjs 'presenta.html#finteem' ../../landing/assets/casos/caso-finteem.mp4
```

Para sumar un cliente: agregar sus logos en `l/` y una entrada en el objeto `C` de `presenta.html` (fondo, forma, texto, isotipo, filas).
