# Paleta de edición de JER

Todo lo que el motor (`tools/video.py`) sabe hacer, con **cuándo** usarlo. Es para los videos lo que
`assets/CATALOG.md` es para los artes: quien dirige una pieza (`/jer-clips`) elige de aquí; quien la monta
(`/jer-short`) lo ejecuta. Lo mantiene **`/jer-edicion`**: una capacidad nueva entra aquí el mismo día que
entra al motor, con la referencia que la originó. El oficio general (por qué funciona) está en
`jer-edicion/references/oficio.md`.

Cada valor se pide en `cortes.json` (por short o por segmento). El orden de precedencia es siempre:
**`--flag` de `armar` > segmento > short > kit > campaña (`series/<c>/tokens.json → video`) > valor por defecto**.

## Kits — el punto de partida (`shorts/_kit/kits.json`)

Un kit fija de una vez transición, movimiento, look, estilo de subtítulos y sonido. Elegir el kit es la
primera decisión de estilo; lo demás se ajusta encima solo si la pieza lo pide.

| Kit | Para | Transición | Movimiento | Look | Subtítulos | Sonido | Origen |
|---|---|---|---|---|---|---|---|
| `estandar` | Clips de prédica, recaps, ritmo de redes (todo el año) | corte seco + punch-in alterno 1,12; `barrido` en cambios de idea | deriva 3 % | `jer` | `jer` | `pulso-moderno` + whoosh | base |
| `navidad` | Campaña de Navidad (sale solo si la campaña lo es) | fundido 0,45 s con destello cálido | deriva 4 % | `jer` | `jer` | `navidad-calida` + destello | campaña 2026 |
| `calma` | Oración, momentos íntimos, alabanza | fundido 0,6 s, sin punch-in | deriva 2,5 % | `jer` | `jer` | `intimo-guitarra`, sin sfx | base |
| `conversacion` | Alguien hablando a cámara en interiores: anuncios, invitaciones, devocionales, testimonios | corte seco sin punch-in (o toma continua) | ninguno | `mate` | `revelado` | `esperanza-piano`, sin sfx | [editora, nov. 2026](referencias/2026-11-elecciones-editora/ficha.md) |
| `comedia` | Humor guionado (`/jer-guion`): sketch, POV, «cosas que pasan en la iglesia», expectativa vs. realidad | corte seco; punch-in 1,18 a la reacción (`cerrado fijo`) | ninguno | `jer` | `jer` (o `revelado` para el pensamiento del personaje) | `alegre-divertido`; sin efecto de transición — los efectos van anclados al remate (`sonidos`, uno por beat) | oficio §11, 2026-11-29 (sin referencia medida todavía) |

## Looks (acabado de color)

| Look | Qué es | Cuándo | Dónde se aplica |
|---|---|---|---|
| `jer` | Contraste y saturación apenas arriba, negros levemente levantados, calidez mínima, grano fino | Templo, eventos, exteriores, todo lo que tenga energía | Sobre el render entero |
| `mate` | −⅓ de paso, altas comprimidas (blanco ≤ 0,80), saturación −16 %, medios rosado-beige | A cámara en interiores con luz suave; lo íntimo y cercano | **Solo las tomas** (en el recorte); textos y gráficos quedan blancos puros |

Un look nuevo se calibra contra su referencia con `tools/video.sh referencia <ref> --slug … --contra <nuestro render>`
hasta que la diferencia de `YAVG`, `YHIGH`, `SATAVG`, `UAVG`, `VAVG` sea ≤ 3.

## Subtítulos

| Estilo | Qué hace | Cuándo | Pide |
|---|---|---|---|
| `jer` | Grupos de 2–4 palabras, Archivo 800 grande, la palabra dicha se enciende en el acento; `enfasis` quedan en el acento | Reels de prédica y de energía; mucho texto rápido | `"enfasis": ["palabra", …]` |
| `revelado` | Frase entera maquetada (hasta 7 palabras / 34 caracteres), cada palabra aparece al decirse; blanca, Archivo 600, sin fondo. Corta como un subtitulador: nunca deja «de», «la», «y», «que»… al final del renglón (pasan al siguiente), una palabra suelta vuelve a su frase, las mayúsculas que Whisper pone a mitad de frase se corrigen, y un renglón nunca cruza un corte de plano (en el corte se cierra la oración) | A cámara, tono cercano; deja respirar la imagen | `"subtitulos_estilo": "revelado"` |
| `enfasis_grande` (sobre `revelado`) | La frase sola, en mayúsculas, Archivo 800 ~3×, letra por letra; arrastra su artículo o preposición («EL CUIDADO PASTORAL», «EN SU PRESENCIA»); si en una línea quedaría chica, va en dos líneas parejas que bajan desde la línea de subtítulos (no suben a las caras) | 2–4 por pieza, ≤ 1 cada 5–7 s, solo lo que carga la idea | `"enfasis_grande": ["su presencia", …]` (texto como se dice) |
| sin quemar | Solo `.srt` | YouTube (sube el `.srt`), tomas sin voz, pantalla del culto | `"subtitulos": false` |

## Componentes en pantalla

| Componente | Qué es | Cuándo | Pide |
|---|---|---|---|
| Gancho | Pastilla clara con la fuente display, 0,15–3 s, bajo el 14 % superior | Reels: la promesa, la pregunta o el dato en 3–7 palabras y **≤ 30 caracteres** (2 líneas; más largo baja sobre la cabeza) | `"gancho": "…"` |
| Rótulo | Chip a 9° con nombre y papel | Quien habla por primera vez y no es obvio | `"rotulos": [{"t", "dur", "nombre", "cargo"}]` |
| Ventana | Tarjeta con barra de macOS (tres puntos y título): texto con referencia y resaltado, o una captura | Un versículo, una cita, un dato, una captura (post, nota, mensaje) que sostiene lo que se dice | `"insertos": [{"tipo": "ventana", "t", "dur", "titulo", "referencia", "texto", "resaltado", "imagen", "pos", "entrada"}]` |
| Inserto libre | Composición HyperFrames propia | Una animación que no existe como componente (si se repite, se vuelve componente) | `"insertos": [{"t", "dur", "src": "compositions/…html"}]` |
| Cierre | Textura de la campaña, lema «Mi casa, *mi familia*», logo; el dato (`cta`) solo si se pide | Siempre (lo pone el motor). **Anuncios e invitaciones: `dato: true`** (fecha, hora, lugar al final) | `"cta"`, `"cierre": {"dato": true}` |

**Ventana, detalles:** `pos` = `arriba-derecha` (16:9 por defecto) · `arriba` (9:16 por defecto) · `arriba-izquierda` ·
`abajo-derecha` · `abajo-izquierda` · `centro`; `entrada` = `suave` (sube y escala 0,42 s; el resaltado se barre
0,9 s) o `corte`; `resaltado_color` para otro color de selección. Entra **en la palabra que sostiene** y se queda
≥ palabras ÷ 2,5 + 1 s. El texto de un versículo es literal, con su versión.

## Transiciones (por segmento: la de entrada a ese segmento)

| Valor | Cuándo |
|---|---|
| `corte` | Siempre entre frases de la misma toma (un fundido ahí parece error) |
| `fundido` | Cambio de momento en lo íntimo (kit `calma`) |
| `luz` | Navidad: fundido con destello cálido |
| `barrido` | Cambio de idea en ritmo de redes; ≤ 2 por short, ≤ 1 cada ~20 s en horizontal |
| `zoom` | Entrada con golpe a una idea fuerte |
| `destello` | Cambio brusco con energía (alabanza, celebración) |

## Cámara y encuadre (por segmento)

| Valor | Qué hace | Cuándo |
|---|---|---|
| `plano`: `medio` · `cerrado` · `conjunto` | El motor calcula zoom y altura (cara en el tercio superior), con tope según la resolución de la fuente | Siempre en vez de `zoom` a ojo. Con proxies de 720p en 16:9 el medio queda abierto (toma de sala) y el cerrado es el único acercamiento: reservarlo para el anuncio o la idea |
| `camara`: `deriva` | Movimiento casi imperceptible | Contexto, explicación |
| `camara`: `fijo` | Plano quieto (punch-in si es `cerrado`) | La idea central, el dato |
| `camara`: `empuje` (+ `empuje` 0,06–0,10) | Acercamiento lento toda la frase | Lo íntimo, lo que pesa, el cierre |
| `encuadre`: `auto` | Sigue el rostro cuadro a cuadro | Solo grabaciones en vivo con cámara que se mueve |

## Sonido (de `sonidos/`, lo administra `/jer-sonido`)

Cama: `--musica` > `musica` del short (`null` = sin) > la del kit **si el short eligió kit** > `video.cama` de la campaña > la del kit. `musica_vol` · `ambiente` · `firma` · `sonidos: [{seg, en, id, vol}]` (anclado: `en` = segundo de la toma del segmento `seg`, 1…; así el efecto cae en la palabra aunque cambien los cortes. `{t}` absoluto solo para efectos del cierre o sin voz). Buscar con
`tools/sonido.sh buscar --uso <uso>`; lo que no existe se pide a `/jer-sonido`.

## Referencias aprendidas

| Referencia | Qué dejó | Ficha |
|---|---|---|
| Editora de JER — anuncio de elecciones (nov. 2026) | look `mate`, subtítulos `revelado`, `enfasis_grande`, ventana, kit `conversacion` | [ficha](referencias/2026-11-elecciones-editora/ficha.md) |

- **Contraste de subtítulos (motor):** si la franja detrás de los subtítulos es clara (camisa blanca, pared iluminada: ≥ 22 % de píxeles con luma > 165 en la franja, `LUZ_CLARA`), esos grupos llevan contorno oscuro firme. El gancho reparte sus líneas parejas (`text-wrap: balance`). [JER: comedia, nov. 2026]
