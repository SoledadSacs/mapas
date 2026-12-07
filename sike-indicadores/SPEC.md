# SPEC — «Los 5 indicadores que todo Director de Operaciones debe dominar» (SIKE)

Video explicativo 16:9, 1920×1080, 30 fps, ~10 min. Voz en off Kokoro `ef_dora` con seseo (público mexicano).
El guion del usuario manda: no se agregan datos que no estén en él.

## Identidad (del manual de SIKE)
- Fondo: Azul profundo `#0B132B`; tarjetas `#121C3B` con borde `#22305A` y radio 18 px.
- Texto: blanco `#FFFFFF`; secundario `#C7D0E0`; apagado `#7D89A6`.
- Acentos: Teal `#00A69C` (estructura, indicador activo), Azul SIKE `#0D47A1` (rellenos), Verde `#00A651` (meta cumplida),
  Rojo `#E30613` (desviación / pérdida), Amarillo `#FFA400` (énfasis: «La decisión directiva»).
- Tipografía: Noto Sans (Black 900 títulos, Bold 700 cifras, Medium 500 texto). Sin sombras ni brillos en el logo.
- Logo: versión negativa (fondo oscuro), sin deformar; marca de agua horizontal 210 px abajo a la derecha (≥120 px mínimo digital);
  logo vertical negativo al inicio y al cierre.

## Números
- Entradas: 0.6 s, `power3.out`, desplazamiento 30 px. Salidas: 0.4 s `power2.in`.
- Cifras que cuentan: 1.2 s `power2.out`. Barras: 0.9 s `power3.inOut` desde la izquierda.
- Cada elemento entra cuando la voz lo nombra (tiempos de `vo_timing.json`), nunca antes.
- Tarjeta «La decisión directiva» al final de cada indicador: se sostiene 5 s sin voz para leerla.
- Texto mínimo en pantalla 28 px; títulos 72–96 px; cifras héroe 150–220 px.
- Márgenes: todo dentro del 90 % (96 px a los lados, 54 px arriba/abajo); texto clave dentro del 80 %.

## Prohibido
- Gradientes de neón, glow, sombras sobre el logo, emojis, íconos de stock, clip-art.
- Mostrar todo de golpe: cada fila de tabla entra con su frase.
- Cifras distintas a las del guion.

## Capítulos
| id | contenido | recurso principal |
|---|---|---|
| gancho | tablero en verde → utilidad −33 % | 3 tarjetas KPI que pasan a rojo |
| mentalidad | gestionar procesos vs dirigir operaciones | tabla de dos columnas |
| ind1 | OTIF | cuadrícula de 100 pedidos (90 a tiempo) |
| ind2 | demanda vs capacidad efectiva | barras 1,200 / 1,000 / 800 y brecha −200 t |
| ind3 | recuperación económica | barras apiladas A/B y tabla de valor (−$85,000) |
| ind4 | COGS | composición, tabla de desviaciones y puente 14 → 16 M |
| ind5 | rentabilidad | estado de resultados, 4 conceptos, producto A vs B |
| revelacion | cómo se conectan | cadena 01–05, condiciones no negociables, árbol, silos |
| cierre | llamado a la acción | 4 preguntas, cita, suscripción, logo |

## Sonido
Música de fondo sintetizada (pad suave en La menor, 84 bpm), −22 dB bajo la voz; whoosh corto en cada cambio de capítulo;
«tick» suave al entrar cada cifra clave; golpe grave al −33 %.
