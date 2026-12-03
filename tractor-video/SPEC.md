# SPEC — Hitos de ingeniería del tractor

GOAL:    Que el espectador entienda que el tractor se volvió resistente resolviendo cuatro fallos de física y diseño, no haciendo piezas más grandes.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps.
TIME:    ~328 s (narración Kokoro ef_dora, 6 capítulos) = ~9 840 frames. El guion marca ~9 min; la narración completa del contenido dura 5:28 y no se rellena.

LOOK:    El medio es acuarela y tinta sobre papel, tomado de las 5 ilustraciones del usuario.
         - Papel #EEE7D8 con fibra (feTurbulence, 14 % de opacidad, multiply). Sin degradados.
         - Tinta #2A231D: todo trazo estructural y todo texto que se lee. Trazo de 4 px, con temblor de mano (desplazamiento de 2.5 px).
         - Óxido #A2502A: el único acento, un foco por cuadro (la fuerza peligrosa, el número que cae, la palabra clave).
         - Aguadas: tierra #8A6844 al 35 %, acero #6F7378 al 30 %, aceite #C08A2E al 40 %, cielo #A9B9C4 al 30 %. Bordes irregulares (desplazamiento de 10 px).
         - Títulos: Oswald 700, en mayúsculas, tracking 0.02em, 72–96 px. Etiquetas: Oswald 500, 30–36 px, sobre la pieza que nombran. Números: League Gothic, 300–560 px.
         - Sobre las ilustraciones, el texto va en una tira de papel rasgado (#EEE7D8, sombra de 0 6 18 de rgba(0,0,0,.25)).
OBJECTS: El Fordson primitivo (ruedas de hierro con orejetas, capó, radiador, chimenea, volante, conductor), el arado con su cuchilla, la piedra, el enganche de tres puntos (2 brazos inferiores, 1 superior, cilindro hidráulico), el cilindro con pistón y biela, el grano de sílice, el filtro ciclónico, el filtro en baño de aceite, el cardán con crucetas, la trilladora/segadora, la rueda de hierro, el neumático en espiga.
MOTION:  Tinta que se dibuja (strokeDashoffset, power1.inOut, 0.8–1.6 s). Texto que se imprime de izquierda a derecha (clip-path, power3.out, 0.6 s). Sellos (escala 1.35→1, expo.out, 0.35 s), solo para palabras clave. Cámara sobre ilustraciones: sine.inOut a lo largo del plano, escala 1.0→1.12 como máximo. Salidas: power2.in, 0.4 s. Rotaciones mecánicas: lineales.
SHOTS:   Cada pieza aparece cuando la voz la nombra. Cada capítulo empieza con un cartel de hito (número grande en óxido y título) en la línea "Hito N".
         intro: el suelo se transforma de asfalto, a piso de fábrica, a terreno irregular; tractor de 1910 que vibra y se parte; ilustración de polvo; mito tachado "piezas más grandes" → 4.
         hito1: diagrama lateral del vuelco (el arado choca con la piedra, aparece la flecha de torque y el tractor gira sobre el eje trasero), inserto de la cuchilla, POTENCIA tachada → GEOMETRÍA, taller de Ferguson, diagrama de tres puntos con el peso hacia abajo y el hidráulico levantando.
         hito2: polvo → lupa con sílice → cilindro que se raya → manómetro que cae → tacómetro diésel → filtro ciclónico → baño de aceite → 99 %.
         hito3: correa plana peligrosa → rueda del implemento que patina en el barro → cardán girando → suelo seco/mojado/suelto → central de energía móvil.
         hito4: rueda de hierro con sismógrafo de impactos y tornillos que se aflojan → suelo compactado → neumático en espiga → huella ancha.
         cierre: los cuatro diagramas reaparecen en el mismo cuadro, atardecer, identificar/iterar/aplicar, tarjetas finales.
SOUND:   Voz (1.0). Barrido en cada cambio de capítulo (3 tomas rotadas). Un impacto grave cuando vuelca el tractor. Música: catálogo de HeyGen si el usuario inicia sesión (cama acústica sobria, ~80 bpm, a 0.12 bajo la voz).
BANNED:  fondo oscuro; brillos o partículas decorativas; serif display con etiquetas monoespaciadas; rótulos "01 / 02"; tres tarjetas en fila; todo entrando con fundido hacia arriba; viñetas; títulos que se mueven mientras se leen; la frase hablada repetida palabra por palabra en pantalla.
QA:      intro 10 s (terreno + 12 h), hito1 33 s (tractor volcado), hito1 56 s (flecha de peso), hito2 52 s (filtro ciclónico), hito2 64 s (99 %), hito3 35 s (cardán), hito4 30 s (espiga), cierre 30 s (tarjeta final).
