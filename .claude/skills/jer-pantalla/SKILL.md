---
name: jer-pantalla
description: Arma la PANTALLA DEL CULTO de JER Iglesia — un deck de escenas vivas (HTML + GSAP) para la pantalla gigante del salón, con la misma línea gráfica de los artes (tokens de campaña, objetos táctiles de la librería, Playfair/Ballet/Archivo, grano). Cada diapositiva tiene una ENTRADA coreografiada (el texto sube desde una máscara, la caligráfica se escribe, los objetos llegan según su física) y un CICLO lento que se repite sin salto (terciopelo que deriva, estrella que se mece, vela que titila, partículas de luz). Se maneja en vivo desde la laptop por HDMI con una ventana de control y el clicker, sin que el salón vea nunca el escritorio; funciona abierto como archivo, sin servidor ni internet. Revisa cada escena con reglas de sala oscura (luminancia, tamaño de lectura, zona segura, costura del loop) y exporta cualquier escena a MP4 (loop perfecto, hasta 4K). Úsala cuando pidan las diapositivas, la pantalla, el proyector o los fondos animados de un culto, una serie o una campaña de JER; un fondo en movimiento o loop para la alabanza; una escena nueva (cuenta regresiva, letras, puntos de la prédica); o exportar un video para la pantalla.
argument-hint: plan [<campaña>] --culto <AAAA-MM-DD> · <AAAA-MM-DD-slug> ["qué lleva el culto"] · escena <tipo> "<qué hace>" · video <culto> <diapositiva> [--res 3840x2160] · revisar <culto>
allowed-tools: Bash, Read, Write, Edit, Agent, Skill
---

# jer-pantalla — el culto en la pantalla grande

Hereda el principio de `/eva-motion`: **el contenido decide QUÉ; las referencias y la marca, CÓMO; un motor
probado, el render**. Pero el destino no es un video de redes: es una **sala oscura**, en vivo, con un
operador que avanza cuando el culto lo pide. Por eso el producto principal es un **deck vivo**, y el MP4
es una exportación.

```
plan / pedido ──► cultos/<culto>/deck.json ──► build ──► pantalla/index.html (HDMI)  ◄── control.html (laptop)
                  (qué dice cada diapositiva)              escenas/<tipo>.html             (operador)
                                                                    └──► snap (QA) · video (MP4 loop)
```

Repo: `~/Repositorios/iglesia-brand`. Motor: `tools/pantalla.sh` (abajo, `P`). Marca: `brand/BRAND.md`
§12 (pantalla) manda sobre esta skill.

```
iglesia-brand/
├── pantalla/
│   ├── index.html · control.html        el deck (pantalla grande) y la ventana del operador
│   ├── prueba.html                      carta de prueba: resolución, recorte, negros, tamaños
│   ├── motor/escena.js · escena.css     runtime de escenas (contrato abajo) · vendor/gsap-3.15.1
│   └── escenas/<tipo>.html              reposo · bienvenida · titulo · versiculo · anuncio · …
└── cultos/<AAAA-MM-DD-slug>/
    ├── deck.json                        LO ÚNICO que se escribe por culto
    └── build/ revision/ videos/         generados (no van a git)
```

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Fondo claro** | En sala oscura una pantalla crema encandila, deja al predicador a contraluz y la cámara de YouTube se quema | Fondos oscuros siempre (terciopelo, fieltro, bordó, oliva, noche) con `velo`. El crema y el dorado van solo como acento. `snap` falla si la luminancia media pasa de 0,30 |
| **Texto de redes en pantalla** | Una etiqueta de 3u se lee en el teléfono pero no desde la última fila | Lectura ≥ 5u (1/20 del alto) y títulos de 12–24u. Etiquetas de 3u o más, y solo para datos cortos. Ballet solo en tamaños grandes (≥ 9u) |
| **Movimiento de reel** | Cortes rápidos y rebotes en plena oración distraen, y los destellos pueden afectar a personas fotosensibles | El ciclo es lento (24–30 s). `movimiento: 0.5` en oración y lectura. Nada parpadea más de 3 veces por segundo |
| **Loop que salta** | Cada 24 s el fondo da un «tirón» visible | El ciclo es función de una fase `p` con frecuencias ENTERAS (`aplicarCiclo`). No meter tweens sueltos en el ciclo. `snap` mide la costura |
| **El pasaje entero en una diapositiva** | Visto en el culto del 22 nov: título + subtítulo + 1 Cr 4:10 completo + un recuadro con Génesis = ~90 palabras a 2–3u en una pared LED. Nadie lo lee desde atrás | Una idea por pantalla: `puntos` para el bosquejo, `versiculo` (se parte solo en ≤ 24 palabras) para la lectura, y la frase clave entre `*asteriscos*`. El pasaje completo lo lee el predicador; la pantalla acompaña |
| **Inventar texto** | Un versículo con otra versión, una hora falsa | El texto sale del plan (`plan/<campaña>.csv`) o del pedido. Lo no confirmado va con `[EJEMPLO]` o `[POR CONFIRMAR]` en `notas` y se avisa. La versión de la Biblia se confirma con el equipo |
| **`tl.seek()` hacia Playwright** | `page.evaluate("…tl.seek(t)")` devuelve la línea de tiempo y Playwright se cuelga al serializarla (sin error, sin timeout) | Siempre `page.evaluate("t => { __escena.tl.seek(t, false); }", t)` (`seek()` en `pantalla.py`) |
| **Rutas absolutas** | En la laptop se abre como archivo (`file://`): un `/lib/…` o una máscara CSS a otro archivo no carga | Rutas relativas en escenas y deck. El logo va como data URI (`--logo-jer`, lo pone el build). El deck es `build/deck.js`, no un JSON que haya que pedir con `fetch` |
| **Dos canales por orden** | Si el control manda por postMessage y por BroadcastChannel, la pantalla avanza dos veces | Una orden, un canal (`mandar()` en `control.html`) |
| **El escritorio en pantalla** | Por «Duplicar», un alt-tab o una notificación, el salón ve Windows | Modo **Extender** (Win+P), pantalla en kiosco o con F, asistente de concentración activado. El deck arranca en reposo y nunca queda vacío |
| **Heredar sin mirar** | `desde_arte` trae objetos ubicados para el PNG: la estrella pisa el logo y la guirnalda cruza la caligráfica (visto en el lanzamiento) | Después de `plan`, siempre `snap` y la hoja. Lo que choca se sobrescribe en la diapositiva (`objetos`) |
| **Copiar la referencia** | Una referencia de Pinterest trae su rosa y su tipografía | Se toma la técnica y el ritmo; color, letra y objetos salen de los tokens y de la librería (CLAUDE.md de iglesia-brand, regla 1) |

## Flujo: un culto

```bash
P=~/Repositorios/iglesia-brand/tools/pantalla.sh
```

Esta skill es el último eslabón de la cadena de JER: **`/jer-plan` → `/jer-brief` → `/jer-arte` →
`/jer-pantalla` → `/jer-publicar`**. Una pieza se diseña una vez: la diapositiva hereda del arte su texto y
sus objetos, y aquí solo se le pone el movimiento y la sala oscura.

1. **Generar el deck desde el plan:** `$P plan [<campaña>] --culto <AAAA-MM-DD del domingo> [--slug x]` →
   `cultos/<fecha>-<slug>/deck.json` con reposo, bienvenida y una diapositiva por cada fila con canal
   `pantalla` de esa semana (lunes a domingo) de **todas** las campañas (`plan/*.csv`: la del mes `jer-AAAA-MM`
   más la de temporada). `<campaña>` solo elige los tokens; sin ella, los de la campaña con más filas.
   La escena sale del brief (sección «Pantalla en vivo») o de la pieza: `lanzamiento`/`predica` → `titulo`,
   el resto → `anuncio`. `versiculo` y `bienvenida` se agregan a mano:
   - Si la fila tiene arte (`artes/<campaña>/<id>/`) → `"desde_arte"`: hereda texto, fondo y objetos del
     **snapshot vigente** (`vN/data.json` según `manifest.vigente`; usa `objetos_screen`). Si no hay arte,
     se usa el texto del plan sin objetos; avisar que falta `/jer-arte`.
   - La escena sale de la sección **«## Pantalla en vivo»** del brief (`/jer-brief`). Si el brief no la
     tiene, sale de la `pieza`: lanzamiento o prédica → `titulo`, versículo → `versiculo`, lo demás → `anuncio`.
   - Un fondo claro del arte (`ficha.tono_fondo` sin `oscuro`) se cambia por `terciopelo-bordo` y se avisa.
   - Una fila con `[POR CONFIRMAR]` queda `"pendiente": true`: aparece en las notas pero no se proyecta
     hasta que `/jer-plan confirmar` la resuelva y se regenere.
   - No pisa un `deck.json` existente (`--forzar` para regenerarlo).
2. **Completar a mano lo que no está en el plan:** versículos, puntos de la prédica, letras, ofrenda y el
   orden real del culto (`# | momento | escena | texto exacto | notas`). Preguntar **solo** lo que cambia el
   resultado: versión de la Biblia, textos sin confirmar, fecha del culto.
3. **Ajustar lo heredado:** los objetos del arte están ubicados para el PNG estático y la escena tiene su
   propio layout, así que suelen chocar con el logo o con la caligráfica. Lo que declara la diapositiva
   **manda** sobre el arte: `objetos`, `fondo`, `texto`, `escena`. Para objetos nuevos, buscarlos en
   `assets/catalog.jsonl` por ficha (`tono_fondo` con `oscuro`, 1–2 por diapositiva); si no existen,
   `/jer-asset` (decir el costo antes: ≈ US$ 0,13 c/u). Las fotos reales van como
   `foto:<evento>/<slug>` (`/jer-foto`): el build usa el mismo candado de consentimiento que `render.py`.
   Una serie con identidad propia (`/jer-serie`) va con `"tokens": "series/<slug>/tokens.json"`. El deck
   tiene **una** capa de tokens: no mezclar diapositivas de dos series en un mismo deck sin decidirlo.
4. **Revisar:** `$P snap <culto>` → mirar `revision/hoja.jpg` (cada diapositiva en 0,8 s · 1,8 s · fin de
   la entrada · mitad del ciclo) y los avisos ⚠. Si hace falta mirar una al 100 %:
   `revision/<id>_<t>.png`. Corregir hasta que no haya avisos. **Mirar la hoja siempre**: el QA no ve
   composición, objetos que tapan el logo ni una caligráfica cortada.
5. **Probar el deck en vivo:** `$P serve` y abrir `http://127.0.0.1:8000/pantalla/control.html?culto=<culto>`
   → «Abrir pantalla». O como archivo: `pantalla/control.html?culto=<culto>`. Recorrer con → y R/B.
6. **Entregar** (`/jer-publicar` lo registra: en pantalla, «publicado» = el culto ocurrió): la ruta del control, la hoja y las notas con `[EJEMPLO]` o `[POR CONFIRMAR]`. Si piden
   videos: `$P video <culto> <id> --res 3840x2160` (paso «Exportar»).

## `deck.json`

```json
{
  "culto": "2026-12-06-lanzamiento",
  "titulo": "Domingo 6 de diciembre — lanzamiento de «Una Navidad más»",
  "tokens": "series/navidad-2026/tokens.json",
  "reposo": "reposo",
  "slides": [
    { "id": "campana", "escena": "titulo", "notas": "Lo que ve el operador en el control",
      "texto": { "etiqueta": "Navidad 2026", "titulo": ["Una", "Navidad"], "script": "más", "fecha": "Del 6 al 27 de diciembre" },
      "fondo": "asset:texturas/terciopelo-bordo", "velo": 0.38, "particulas": 26, "movimiento": 1,
      "entrada": null, "ciclo": 24,
      "objetos": [
        { "src": "asset:navidad/estrella-belen-papel", "x": 80, "y": 20, "w": 15, "rot": 4, "capa": "atras", "mov": "cuelga" },
        { "src": "asset:navidad/vela-encendida", "x": 85, "y": 82, "w": 15, "capa": "frente", "mov": "base",
          "luz": { "x": 37, "y": 4, "r": 70 }, "ajuste": { "brillo": 0.92 } }
      ] }
  ]
}
```

- `texto`: un valor por slot de la escena; una lista = una línea por elemento (se revela línea a línea).
  Slot sin valor = no aparece.
- `desde_arte`: `"<campaña>/<id>"` → hereda del arte vigente (ver Flujo 1). `pendiente: true` → no se proyecta.
- Objetos: los mismos campos que en `/jer-arte` (`x`, `y` = centro en %, `w`, `rot`, `flip`, `capa`, `ajuste`,
  `blur`, `sombra`) más `mov`: `cuelga` (se mece desde el hilo) · `base` (quieto, solo paralaje) · `flota`
  (sube y baja) · `ninguno`. Si no se da, sale de la ficha (`anclaje`). `prof` 0–1: cuánto paralaje.
  `luz`: resplandor que titila (vela, farol), en % del objeto, con radio `r`.
- `puntos` (escena `puntos`): lista de `{ "punto", "apoyo", "ref" }` o de textos → una diapositiva por punto.
- `qr` (escena `qr`): la URL; el build genera el código.
- `velo` 0–1 oscurece la textura. `movimiento` 0–1 escala todo el ciclo (0,5 en oración). `entrada` y
  `ciclo` sobrescriben los de la escena.

## Escenas

| Escena | Para | Slots | Entrada |
|---|---|---|---|
| `reposo` | Antes del culto, entre momentos (tecla R) | `lema` | Fondo, objetos, logo, el lema se escribe |
| `bienvenida` | Apertura | `titulo` `script` `pie` | Título desde máscara, caligráfica que se escribe |
| `titulo` | Serie o campaña | `etiqueta` `titulo[]` `script` `fecha` | Líneas escalonadas, objeto que cuelga baja y se asienta |
| `versiculo` | Lectura | `cita` `ref` (`paso` lo pone el build) | Palabra por palabra, al ritmo de quien lee en voz alta; la entrada dura lo que dura la lectura. Hasta 24 palabras por pantalla: un pasaje más largo se parte solo en fragmentos (`1/3`) cortando en la puntuación; `cita` como lista = fragmentos a mano. `*frase clave*` va en color acento. ≤ 14 palabras → letra más grande |
| `puntos` | Puntos de la prédica | `etiqueta` + lista `puntos` (`punto`, `apoyo`, `ref`) | Un punto por pantalla (el build hace `<id>-1…n`): número grande, el punto en display, UNA línea de apoyo. El versículo va aparte en `versiculo` |
| `qr` | Que el salón HAGA algo con el teléfono (oración, conexión, inscripción, ofrenda) | `etiqueta` `titulo` `subtitulo` `enlace` + `qr` (URL, en la diapositiva) | El QR (36u, se escanea desde la mitad del salón) lo genera el build: sin internet en el culto. Dejarlo ≥ 40 s |
| `anuncio` | Campaña, evento | `etiqueta` `titulo` `subtitulo` `fecha` | Título, frase, dato en una pastilla sólida |

**Escena nueva** (cuenta regresiva, puntos de la prédica, letras de canciones, ofrenda): copiar la más
parecida y respetar el **contrato**:

1. `.canvas.grano` > `.capa.atras` · `.safe` (todo lo legible) · `.capa.frente` · `.vineta`. Medidas en `--u`.
2. Carga `../../lib/base.css`, `../motor/escena.css`, `../motor/vendor/gsap-3.15.1.min.js` y `../motor/escena.js`,
   con rutas relativas.
3. `Escena.iniciar({ entrada, ciclo, armar(d, E), animar(tl, E) })`. `animar` agrega SOLO la entrada a la
   línea `tl`, en pausa (puede devolver su duración). El ciclo lo pone el motor. Ayudas de `E`:
   `entrarFondo`, `entrarObjetos`, `lineas`, `envolver`, `palabras`, `escribir`, `aparecer`, `logo`.
4. Determinista: nada de `Math.random`, `Date.now` ni CSS `transition` o `animation`; todo en `tl`. Una
   escena así renderiza igual en el deck, en `snap`, en `video` y en HyperFrames (es su mismo contrato:
   una línea de tiempo en pausa registrada en `window.__timelines`).
5. Lo que se mueve en el ciclo va en `aplicarCiclo` del motor (función de `p` con frecuencias enteras),
   nunca como tween suelto: así el loop no salta.
6. `snap` sin avisos y la hoja revisada antes de usarla en un culto.

Si la escena nueva sirve para otros cultos, se queda en `pantalla/escenas/` y se agrega a esta tabla.

## Exportar a video

```bash
$P video <culto> <id> --modo ciclo    --res 3840x2160   # loop perfecto (el último cuadro empalma con el primero)
$P video <culto> <id> --modo completo --res 1920x1080   # entrada + un ciclo (YouTube, otro operador)
```

Sale en `cultos/<culto>/videos/<id>-<modo>-<W>x<H>.mp4`: H.264 CRF 14 con `-tune grain` (el grano evita
el banding en los oscuros) y 30 fps. En 4K tarda unos 10 min por cada 30 s: correrlo en segundo plano.
Para un loop de alabanza sin texto: una diapositiva `reposo` sin `lema`, o una escena `fondo`.

## La pantalla en el culto (para el operador)

1. Laptop por HDMI en modo **Extender** (Win+P), con el asistente de concentración activado y la
   suspensión desactivada.
2. Chrome: `pantalla/control.html?culto=<culto>` → «Abrir pantalla» → arrastrar a la pantalla grande →
   **F**. O en kiosco: `chrome --kiosk --window-position=<ancho de la laptop>,0 "file:///…/pantalla/index.html?culto=<culto>"`.
3. Con el clicker o en el control: → siguiente · ← anterior · R reposo · B negro · 1–9 ir a. Si algo
   falla, **R**: el reposo siempre se ve bien.
4. La primera vez en una pantalla nueva: `pantalla/prueba.html` (resolución real, recorte de bordes,
   negros, tamaños de lectura desde la última fila).

## Referencias

La librería de imágenes `refs/` (`/jer-pinterest`) sirve para la composición de las escenas. Para el
movimiento, las referencias de EVA (`motion-resources/`, de `/eva-pinterest`) tienen técnicas de texto y
timing reutilizables, pero son de producto y UI. Si hace falta lenguaje de motion de iglesia (loops de
alabanza, títulos de series animados), bajar videos con `/eva-pinterest` a `iglesia-brand/refs/motion/`
y leer su **Receta** antes de escribir una escena nueva.

## Cerrar el ciclo

- Una escena o un movimiento que funcionó → queda en `pantalla/escenas/` o en el motor, y en la tabla de
  arriba. La segunda vez ya no se diseña: se reusa.
- Una regla de sala nueva (algo que se vio mal en la pantalla real) → `brand/BRAND.md` §12 y las trampas
  de esta skill.
