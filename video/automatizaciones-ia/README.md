# Automatizaciones con IA · video de la grilla de Trabajos

Recorrido corto (~12 s, cuadrado, en loop) por cuatro herramientas hechas con IA:

1. Pluni (sistema comercial para agencias de viaje) · zoom suave sobre el inicio
2. Calculadora de rentabilidad y punto muerto · The Umami Way · baja a los números
3. Cotizador Gemini Travel · recorre el formulario de cotización
4. Checklist Black Friday · Rumor · se tildan los checks de la primera etapa

Cómo se hizo: se bajó el HTML de cada artefacto, se abrió con Playwright a 1440×900 y se grabó con `grabar.cjs`
(la carga queda afuera). Cada grabación se recortó a un cuadrado de 900 px, se llevó a 640 px y se encadenaron
con fundidos de 0,4 s. Salida: `landing/assets/servicios/ia.mp4` y `ia.jpg` (portada).
