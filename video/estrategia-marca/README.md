# Estrategia de marca · video de la grilla de Trabajos

Capturas de los sistemas de gestión que compartimos con los clientes, pasadas a la paleta Rumor y encadenadas en un video cuadrado.

1. Capturas de sistemas (se pasan a la paleta Rumor): `originales/`. Piezas de marca de clientes (van con sus colores): `marcas/`. En las dos carpetas el orden lo da el número del nombre, así se intercalan.
   Poner la captura original en `originales/` (el orden lo da el nombre: `01-…`, `02-…`).
2. Para que quede en fondo claro, sumarla a `CLARO` en `recolor.py` (conviene alternar oscuras y claras). Si tiene el logo de un cliente, sumar su recuadro en `PROTEGER` dentro de `recolor.py` para no recolorearlo.
3. Correr:

```
python3 recolor.py
python3 compilar.py
```

Sale `landing/assets/servicios/marca.mp4` (y `marca.jpg`, la portada), que es lo que muestra el cuadrado "Estrategia de marca".
