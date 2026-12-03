# REVIEW — Hitos de ingeniería del tractor

## Decisiones creativas
- Se siguió el guion del usuario (6 bloques). No se escribieron storylines alternativas porque el guion ya define la estructura.
- Estética tomada de las 5 acuarelas del usuario: papel, tinta sepia y óxido como único acento. Cada hito se explica con un diagrama a tinta que se dibuja cuando la voz nombra cada pieza. Las acuarelas aparecen como insertos.
- Narración con Kokoro `ef_dora`, la única voz en español disponible, elegida por el usuario. Es femenina y con acento de España.
- Duración: 5:29. El guion marcaba unos 9 min, pero narrar su contenido completo da 5:29 y no se rellenó con datos que no estén en el guion.
- Datos: solo los del guion (1910, Fordson, Harry Ferguson, 99 %, gasolina y queroseno). Los diagramas son esquemáticos, no planos técnicos.
- `tools/build.py` genera `compositions/*.html` e `index.html` a partir de `tools/src/*.html` y de `vo_timing.json`. Para cambiar el texto de la voz: editar `narration.json`, correr `python3 tools/make_vo.py "$PWD"` y luego `python3 tools/build.py`.

## Qué se midió y qué solo se miró
- `check`: 0 errores. Quedan 5 avisos `timeline_track_too_dense` (4–6 capas por capítulo, intencional: cada capítulo es un solo archivo) y 3 avisos informativos `container_overflow`.
- Se revisaron cuadros de cada capítulo, las 5 costuras y la hoja de móvil.
- **No se escuchó la voz.** La transcripción automática falló porque este entorno no tiene acceso a huggingface.co, así que la pronunciación de Kokoro (por ejemplo "Fordson", "Ferguson", "cardán", "PTO") no se verificó.
- No hay música: requiere iniciar sesión en HeyGen (`npx hyperframes auth login`) para usar el catálogo. Efectos: barrido en cada cambio de capítulo e impacto grave en el vuelco.

- Render: `renders/hitos-tractor-final.mp4` (5:29, 1080p). Audio medido, no escuchado: −15.6 LUFS integrados y pico verdadero de −1.4 dBTP, sin recortes. Se normalizó con ffmpeg loudnorm porque el render salía a −20.1 LUFS.
- Voz de ElevenLabs lista (`tools/make_vo_el.py`, voz `TX3LPaxmHKxFdv7VOQHJ`, eleven_v3) pero no se generó: a la cuenta no le alcanzaban los créditos. Se entregó con Dora a pedido del usuario.

## Lo más débil y qué cambiaría
- ~~Hito 3: el giro del cardán no se leía como rotación.~~ Corregido: corte transversal del eje con yugo y marca que giran, flecha de giro y rayas helicoidales.
- ~~Hito 2: la biela no oscilaba.~~ Corregido: mecanismo biela-manivela real (manivela r=90, biela 350); el pistón sigue la cinemática y la biela oscila.
- La voz sintética suena plana en un video de 5 minutos. Una voz de HeyGen o una grabación propia mejoraría mucho el resultado.

## Avisos que se mantienen
- `timeline_track_too_dense`: se mantiene un archivo por capítulo para que la sincronía con la voz viva en un solo lugar.
