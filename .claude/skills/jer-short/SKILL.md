---
name: jer-short
description: Es el MONTADOR de todo video de JER Iglesia para redes — reels, shorts, stories y piezas horizontales 16:9 (YouTube, Facebook, comunicados) —. Ejecuta el `cortes.json` que dirigió `/jer-clips` con el motor (`tools/video.sh`): recorta y encuadra cada segmento (vertical siguiendo el rostro, planos medio/cerrado/conjunto), convierte el color de cámara (HLG → Rec.709) y aplica el look, limpia la voz, arma el proyecto HyperFrames editable en Studio (transiciones del kit, subtítulos, gancho, rótulos, insertos como la ventana del versículo, cierre de la campaña, sonido de la librería), renderiza a −14 LUFS, deja el `.srt`, revisa la técnica en la hoja (encuadre, zona segura, volumen, picos, duración) y saca los fotogramas para la portada. No decide estilo: lo que se cuenta y cómo está en `cortes.json`; las herramientas y su cuándo, en `/jer-edicion`. Úsala cuando pidan armar, montar, renderizar o re-renderizar un short, reel o video de JER, sacarlo en otro formato (9:16, 4:5, 1:1, 16:9), quitarle o ponerle subtítulos quemados, ajustarlo en Studio, revisar un render o sacar la portada, o «hacer rápido un video» con unas tomas (junto con `/jer-clips`).
argument-hint: <slug-fuente> <id> [--formato 9x16|4x5|1x1|16x9] [--kit …] [--sin-subtitulos] · render <id> [--borrador] · revisar <id> · portada <id>
allowed-tools: Bash, Read, Write, Edit, Skill
---

# jer-short — el montador

```
cortes.json (dirigido por /jer-clips)
   └─► tools/video.sh armar ──► shorts/<id>/  proyecto HyperFrames: index.html + compositions/ + assets/
          recortes encuadrados y con color · kit · subtítulos · gancho · rótulos · insertos · cierre · sonido
   └─► tools/video.sh render ──► HyperFrames ──► look + grano · −14 LUFS ──► renders/<id>.mp4 + .srt
          + renders/<id>-drive.mp4 (≤ 6,8 MB: lo que sube a Drive «JER/Videos/<campaña>»; `entrega` la rehace)
   └─► tools/video.sh revisar ──► revision/hoja.jpg + QA técnica     └─► portada ──► /jer-arte ──► /jer-publicar
```

| Skill | Rol |
|---|---|
| `/jer-edicion` | Libro de estilo: kits, looks, subtítulos, componentes y **cuándo** (`shorts/_kit/CATALOG.md`, `oficio.md`) |
| `/jer-clips` | Director: **qué** se cuenta y **cómo** en esta pieza → `cortes.json` |
| **`/jer-short`** | Montador: **ejecuta** `cortes.json`, renderiza y revisa la técnica. Si algo de estilo no funciona, lo devuelve al director |

Repo: la raíz de este repositorio (rutas relativas a ella). Motor: `tools/video.sh` (`tools/video.py`, docstring con todos los comandos).
HyperFrames va **fijo en 0.8.148** (lo baja `npx`); el contrato de la composición, el lint y el render están en
la documentación de HyperFrames (hyperframes.heygen.com; `npx --yes hyperframes@0.8.148 --help`).
Vale igual para 9:16 y para 16:9: el formato sale del `tipo` (`video` → 16:9, el resto → 9:16) o de `--formato`.

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Decidir estilo en el montaje** | Se cambia un kit, un énfasis o un inserto «porque se ve mejor» y la pieza ya no es la que se dirigió | El cambio va a `cortes.json` (es de `/jer-clips`) y se re-arma. Si falta una herramienta, `/jer-edicion` |
| **Editar el render** | Se retoca el MP4 en otro programa y el próximo cambio lo pisa | Todo cambio va a `cortes.json` o al proyecto en Studio. El MP4 se regenera |
| **Re-armar pisa Studio** | `armar` reescribe `index.html` y `compositions/` | Ajuste fino en Studio = último paso. Si después cambia un corte, pasar el ajuste a `cortes.json` o rehacerlo |
| **Filtro por clip o en CSS** | Un `filter:` en CSS (HyperFrames lo prohíbe) o cada toma con otro color | El look sale de `LOOKS` en `tools/video.py` (por short o kit). `jer` va sobre el render entero; `mate` solo sobre las tomas, en el recorte |
| **Varias cámaras en un segmento** | El culto en vivo cambia de plano dentro de un tramo; un encuadre fijo deja al predicador fuera | `encuadre: "auto"` (por defecto en vivo) sigue la cara (5 fps, frontal y de perfil), salta en los cortes de cámara y se mueve suave con zona muerta. «centro» o 0–1 lo fija |
| **Voz del salón** | Retumbe grave, «caja», picos que recortan, silencio de compuerta entre frases | `voz`: `limpia` (por defecto: pasa-altos, ruido leve, EQ, de-esser, compresor; `adeclip` si recorta), `fuerte` para salas ruidosas, `natural` solo quita graves. Comparar antes/después si se cambia |
| **Corte que se come la última palabra** | Whisper cierra la última palabra antes de tiempo y cortar ahí deja «futu…» | `cortes` mide la salida en el audio (`borde_voz`). Nunca bajar un `out` a mano al final de la palabra de Whisper; si algo suena cortado, subir el `out` y `armar` |
| **Final apurado** | El cierre (logo) entra encima de la última palabra: no termina de decirla y ya está el logo | `armar` alarga solo el **último** segmento: mide en el audio dónde se apaga la voz y deja `COLA_FINAL` (0,6 s) de imagen y sala, sin tomar lo que se dice después; el audio de ese plano se apaga en 0,4 s y el cierre entra 0,25 s antes del final del plano (ya sin voz). `"sin_cola": true` en el segmento lo desactiva (un corte seco a propósito) |
| **Entrada en silencio** | El tramo empieza con «…só» y 3 s mudos | `cortes` lo detecta, mueve la entrada y anota `reubicar`: `armar` devuelve esas palabras a los subtítulos |
| **Errores de Whisper en los subtítulos** | «el es mas que» sin tildes; una cita mal oída | `"correcciones": [["oído", "correcto"]]` en `cortes.json` (con el mismo número de palabras cada una guarda su tiempo). Nunca en el HTML: `armar` lo reescribe |
| **Subtítulos o ventana tapando la cara** | En un plano cerrado los subtítulos caen sobre la boca; en 9:16 la ventana toca el pelo | Lo arregla el encuadre (`plano`/`zoom` menor) o la `pos` de la ventana, en `cortes.json`; no se mueve nada en el HTML |
| **Rótulo sobre la cara** | En un plano con dos personas el rótulo de la izquierda pisa a la de la izquierda | Mover `t` del rótulo a un plano con aire, en `cortes.json` |
| **Cierre que no es de la campaña** | El logo solo sobre fondo liso en plena Navidad | `"campana"` en `cortes.json`: el cierre sale de `video.cierre` en los tokens. Sin campaña, el de la marca |
| **Sin cama musical** | `armar` avisa «SIN cama musical» | Si el director no la quitó a propósito (`"musica": null`), avisarle |
| **Volumen o picos** | Un reel suena fuerte y el siguiente bajo; el AAC sube el pico real 1–1,7 dB | `render` masteriza el audio aparte (`audio_master`): ganancia + limitador sobremuestreado ×4, codifica AAC, **mide** y corrige ganancia y techo hasta −14 ± 0,5 LUFS con pico ≤ −1,5 dBFS. `revisar` avisa si se aleja > 1 LU o el pico pasa −1,4 |
| **Disco lleno** | HyperFrames se niega con < ~1 GB libre (`Low disk space`) | `df -h /`. Liberar espacio es decisión del usuario: decirlo, no borrar cachés por cuenta propia |
| **Publicar con gente sin permiso** | El short sale con público reconocible | Si `personas` tiene a alguien sin `consentimiento`, decirlo en la entrega; `/jer-publicar` no lo publica |

## Flujo

`V=tools/video.sh`

1. **Armar:** `$V armar <slug> <id> [--formato 9x16] [--kit …] [--musica <id>] [--sin-subtitulos]` → `shorts/<id>/`
   (otro formato → `shorts/<id>-<formato>/`, proyecto hermano). Re-armar es barato: un recorte se rehace solo si
   cambió su entrada, salida, encuadre, zoom, voz o look. Leer la línea final (recortes, duración, kit, sonido).
2. **Renderizar:** `$V render <id>` (≈ 1 min por 30 s). `--borrador` para una vista rápida. Corre `hyperframes check`
   antes y no renderiza con errores.
3. **Revisar:** `$V revisar <id>` → **mirar** `revision/hoja.jpg` (un cuadro cada 1,5 s) con la lista técnica:
   encuadre (aire sobre la cabeza, nadie cortado), subtítulos legibles y en zona segura, nada tapando la cara, el
   cierre. Leer los avisos (duración, LUFS, picos). Los cuadros donde aparece un inserto o un énfasis grande, a
   resolución completa (`ffmpeg -ss <t> -i renders/<id>.mp4 -frames:v 1`). Lo que sea de estilo, al director.
4. **Portada:** `$V portada <id>` → 3 fotogramas nítidos cerca de `portada.t` en `shorts/<id>/portada/` → `/jer-arte`
   hace la portada del reel y la miniatura de YouTube; la foto pasa por `/jer-foto` (personas reales).
5. **Entregar:** la ruta del MP4 (y del `.srt`), la hoja, la portada y los avisos. El registro y la publicación son de
   `/jer-publicar`.
6. **Ajuste fino (opcional):** `cd shorts/<id> && npx --yes hyperframes@0.8.148 preview` abre Studio: estirar un
   recorte (cada uno trae 0,6 s de margen), volúmenes. Después, `$V render <id>`.

**Modo rápido** («hazme un video con estas tomas»): `/jer-clips` ingiere (`--tipo tomas`) y escribe un `cortes.json`
corto (3–8 segmentos de 1,5–4 s; `"ajustar": false` sin voz; sin voz la cama es obligatoria); aquí `cortes`, `armar`,
`render`, `revisar`.

## Qué hace el motor con cada campo de `cortes.json`

| Campo | Qué arma | Dónde queda |
|---|---|---|
| `segmentos` (`toma`, `in`, `out`, `plano`, `quien`, `zoom`, `encuadre`, `voz`) | Recorte encuadrado al formato con ±0,6 s de margen, color de cámara → Rec.709, grado del look si es de tomas, voz procesada | `assets/clips/sNN.mp4` (+ `.firma` con lo que lo define) |
| `camara`, `empuje`, `transicion`, `kit` | Movimiento dentro del plano y transición de entrada (script de `index.html`) | `index.html`; kits en `shorts/_kit/kits.json` |
| `subtitulos`, `subtitulos_estilo`, `enfasis`, `enfasis_grande`, `correcciones` | Subtítulos palabra por palabra (`html_subtitulos` o `html_subtitulos_revelado`) y siempre el `.srt` | `compositions/subtitulos.html`, `subtitulos.srt` |
| `gancho` | Pastilla 0,15–3 s | `compositions/gancho.html` |
| `rotulos` | Chip a 9° con nombre y papel | `compositions/rotulos.html` |
| `insertos` (`tipo: ventana` o `src`) | Ventana macOS generada (`html_ventana`; captura copiada a `assets/insertos/`) o la composición indicada | `compositions/ins<N>.html` |
| `campana`, `cta`, `cierre` | Cierre con la textura, el lema y el logo de la campaña | `compositions/cierre.html`, `assets/cierre/` |
| `musica`, `ambiente`, `firma`, `sonidos`, `musica_vol` | Pistas de la librería `sonidos/` | `assets/audio/` |
| `look` | `jer` → sobre el render · `mate` → en el recorte + grano al final | `short.json → look` |

Precedencia: **`--flag` de `armar` > segmento > short > kit > campaña (`tokens → video`) > por defecto**. Sonido:
`--musica` > `musica` del short (`null` = sin) > la del kit si el short lo eligió > `video.cama` de la campaña > la del kit; la firma solo si el short
la pide. Cada recorte entra con 30 ms y sale con 80 ms de fundido de volumen.

## Encuadre (lo aplica el motor)

| Regla | Qué hace |
|---|---|
| **Aire sobre la cabeza** | La cara queda en el tercio superior (`cara_y` 0,36 en vertical, 0,34 en horizontal). Si la persona está chica, el plano se cierra hasta su tamaño |
| **Tamaño de plano** | Ancho de la cara / ancho del cuadro: vertical medio 0,27 · cerrado 0,36; horizontal medio 0,10 · cerrado 0,13 (`PLANOS`) |
| **Nadie cortado en el borde** | En el plano de una persona el zoom sube hasta dejar al vecino fuera; en el conjunto, todas con aire |
| **Sin paneo en cámara fija** | En `--tipo tomas` el cuadro no se mueve dentro del segmento: el cambio de encuadre es el corte |
| **Tope de zoom según la fuente** | 1,8 (vertical) · 2,0 (horizontal), y además la fuente no se amplía más de 4× (9:16) o 2× (16:9) (`ESCALA_MAX`). Un proxy de 720p en 16:9 queda en zoom ≤ 1,33: el cerrado va al tope y el medio se abre en proporción (sigue habiendo contraste). El recorte lo anota («zoom limitado …»). Al ampliar, después de lanczos va un `unsharp` suave en luma que crece con la ampliación (`realce`) |
| **Zona de subtítulos** | Borde inferior a 540 px del fondo en 9:16 (sobre los botones de las apps), ≈ 24 % del alto en 16:9 |

## Color y tiempo de render

El color de **origen** (HLG de las Sony → Rec.709; `COLOR` en `tools/video.py`, por el perfil guardado en
`fuente.json`) se aplica en la pasada del recorte, solo sobre los segundos usados. Una cámara nueva con otro perfil
(S-Log3, PQ) → entrada nueva en `COLOR`. El **look** (`LOOKS`) es lo que elige el director. Si un render sale con
`-color_trc arib-std-b67` o tarda más de ~2× la duración por minuto, alguna toma no pasó por `COLOR`: revisar `color`
en `fuente.json`. El render es secuencial (un HyperFrames a la vez); en lote, correr con `</dev/null` y revisar las
hojas a medida que salen.

## Referencias

- `/jer-clips` (el `cortes.json`) · `/jer-edicion` (paleta `shorts/_kit/CATALOG.md`, oficio, kits nuevos, componentes
  nuevos en el motor) · `/jer-sonido` (la librería) · `/jer-arte` (portada) · `/jer-foto` (consentimiento) ·
  `/jer-publicar` (registro y paquete).
- HyperFrames: la documentación de HyperFrames (hyperframes.heygen.com; `npx --yes hyperframes@0.8.148 --help`). Si el plugin de HyperFrames para Claude está instalado, `/hyperframes*`
  ayuda, pero no hace falta.
- Los looks (`LOOKS`), el color de origen (`COLOR`) y el volumen (`LUFS`) están en `tools/video.py`: cambiarlos es
  decisión de marca y pasa por `/jer-edicion`.
