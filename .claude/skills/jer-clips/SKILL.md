---
name: jer-clips
description: Es el DIRECTOR de todo video de JER Iglesia para redes — reels, shorts, stories y piezas horizontales (YouTube, Facebook, comunicados, testimonios, resúmenes de evento) — a partir de la materia prima: un culto completo, un evento, tomas a cámara o tomas sueltas del celular. Analiza la fuente en local sin copiarla (Whisper large-v3 con tiempo por palabra, fotogramas, hojas, silencios, cortes de escena, rostros, quién habla, nitidez, volumen), elige los momentos y las mejores tomas, y DIRIGE cada pieza en `cortes.json`: destino y formato, kit de edición, estructura (gancho → idea → remate), el storyboard plano por plano, subtítulos y qué se enfatiza, insertos (versículo en ventana, capturas), rótulos, sonido de la librería, portada y quién aparece (consentimiento). Elige de la paleta de edición y del oficio (`/jer-edicion`) y de las librerías; lo que falta lo pide a su skill dueña. El montaje lo ejecuta `/jer-short`. Úsala cuando pidan sacar shorts, reels, clips o momentos de un culto o evento, «qué se puede publicar de la prédica», un video horizontal o un comunicado con las tomas que mandaron, revisar una grabación para redes, o cuando lleguen videos o tomas nuevas para hacer contenido.
argument-hint: <archivo|carpeta>... [--slug AAAA-MM-DD-slug] [--tipo culto|evento|tomas] [--cuantos N] [--campaña <c>] · dirigir <slug> <id> "<qué pieza>"
allowed-tools: Bash, Read, Write, Edit, Skill
---

# jer-clips — el director de video

```
materia prima ──► tools/video.sh ingerir ──► shorts/fuentes/<slug>/ (LEEME, transcripción, hojas, análisis)
                                                  │
   plan · oficio · paleta · librerías ──► esta skill LEE, ELIGE y DIRIGE
                                                  ▼
                                    cortes.json ──► tools/video.sh cortes (ajusta a la palabra, lámina, avisos)
                                                  ▼
                                    /jer-short (monta, renderiza, revisa) ──► /jer-publicar
```

| Skill | Rol | Aquí |
|---|---|---|
| `/jer-edicion` | Libro de estilo: qué herramientas existen y **cuándo** sirven | se **lee**: `shorts/_kit/CATALOG.md` y `jer-edicion/references/oficio.md` |
| **`/jer-clips`** | Director: **qué** se cuenta y **cómo** en esta pieza | se **escribe**: `cortes.json` |
| `/jer-short` | Montador: ejecuta, renderiza, revisa la técnica | recibe `cortes.json` y no decide estilo |

Repo: la raíz de este repositorio (rutas relativas a ella). Motor: `tools/video.sh` (`tools/video.py`).
**Desacoplada:** su única salida es `cortes.json`; uno escrito a mano («toma 2 del 0:04 al 0:11») sirve igual.
Si la paleta no tiene lo que la pieza pide, no se inventa en el `cortes.json`: se pide a `/jer-edicion`.

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Voz fuera de cámara** | El video abre con charla, risas o indicaciones: la voz suena pero nadie en cuadro habla | `cortes` lo avisa («nadie en cuadro mueve los labios»). Ese tramo se descarta; el video abre en la primera frase dicha a cámara |
| **Cortar por la transcripción sin mirar** | El texto es perfecto pero el pastor está de espaldas, la cámara se mueve o entra el público | Por cada candidato, mirar su hoja (`hojas/<toma>_<s>.jpg`) y `analisis.json` (rostros, nitidez, movimiento) **en ese tramo** |
| **Frase sin contexto** | «Y por eso es tan importante» abre el short: nadie sabe de qué | El primer segmento se entiende solo. Si la idea empieza 20 s antes, dos segmentos saltando el relleno |
| **Dos ideas en una pieza** | El clip explica una cosa y empieza otra: no se comparte ninguna | Una idea por pieza. Reel 30–60 s (rara vez < 15 s completa la idea; > 60 s pierde), tope 90. Un horizontal de 2 min no se vuelve reel cambiando el formato: se elige la idea que se sostiene sola |
| **La toma repetida** | La grabación de campaña repite cada frase 3–5 veces; en orden de archivo entran las repeticiones | Una sola toma por frase: la que se entiende sin tropiezo, mira a cámara y tiene más energía. Las demás quedan en `por_que` como respaldo. Comparar contra el guion: anotar lo que falta o cambió |
| **Fuente en baja resolución** | La fuente normal de JER es el **proxy de las Sony** (`C0064S03.MP4`, 1280×720): quien graba manda esos por peso, y se trabaja con ellos. En 9:16 todo plano va ampliado ≥ 2,7× | Dirigir para 720p: en 9:16 el `cerrado` llega a zoom 1,5 y el `medio` queda más abierto; en 16:9 el `medio` es la toma de sala y el `cerrado` (zoom 1,33) es el único acercamiento: reservarlo para el anuncio o la idea. El motor limita y realza solo. Descargas de YouTube < 720p: no sirven. Nunca reencodear una descarga de TikTok/CapCut (Instagram baja el alcance a lo no original) |
| **Encuadre o estilo a ojo** | `zoom` escrito a mano; un filtro o un tamaño inventado | `plano` + `quien` (el motor encuadra). Estilo: valores de `CATALOG.md`. Lo que no existe se pide a `/jer-edicion` |
| **Todo enfatizado** | 10 palabras de color o 6 frases en grande: nada destaca | `enfasis` 2–4 palabras; `enfasis_grande` 2–4 frases y ≤ 1 cada 5–7 s (oficio §4) |
| **Segmentos ⚠** | Whisper inventa o repite texto sobre música y alabanza | No cortar dentro de un segmento `⚠` sin escucharlo (`ffplay -ss <t> <archivo>`) |
| **Inventar la cita** | El gancho «parafrasea» y cambia lo que dijo el predicador; un versículo de memoria | El gancho puede resumir; entre comillas es literal. Versículos copiados de la versión que se nombra (la que leyó el predicador; si no se sabe, NTV y decirlo). Whisper se equivoca en citas («Romanos 8:28»): revisarlas en `correcciones` |
| **Personas sin permiso** | Un plano del público con niños termina en Instagram; una captura con nombres y números | `personas` y `consentimiento` (`/jer-foto`, regla 4; menores: oficio §8). Sin eso se arma pero **no se publica**. Capturas: tapar o recortar datos de terceros |
| **Copiar el original** | Un culto de 2 h son 6–20 GB | `ingerir` **no copia**: `fuente.json` guarda ruta y huella |

## Flujo

`V=tools/video.sh`

1. **Ingerir.** `$V ingerir <archivo|carpeta>... --slug <AAAA-MM-DD-slug> --tipo culto|evento|tomas`
   - Originales de cámara desde la carpeta privada de Drive «JER/Grabaciones», bajados a una carpeta local. Nunca
     a git ni a `shorts/`.
   - El slug lleva la fecha: `2026-11-29-culto`, `2026-12-13-bautizos`. Varias tomas → una carpeta (`t01`, `t02`…).
   - `--vocab` con nombres propios (predicador, serie, lugares, libros de la Biblia que se citan). Un culto de 2 h ≈
     10 min en la GPU. Se puede repetir: no rehace lo analizado.
2. **Leer, en este orden** (el «antes de soñar» del director):
   0. si la pieza tiene guion (`shorts/guiones/<id>/guion.md`, de `/jer-guion`): es el storyboard. Se siguen sus beats,
      su gancho y su intención de edición (remate, punch-in, efectos); se elige la mejor toma de cada plano. Si una
      toma improvisada es más graciosa o más clara, gana la toma y se anota en `por_que`;
   1. la fila del plan si existe (`plan/<campaña>.csv`: `id`, `tematica`, `formatos`, `fuente`, `notas`): el plan
      dice qué pieza y para qué; las filas de video de la semana se cubren primero;
   2. `jer-edicion/references/oficio.md` (las secciones del tipo de pieza) y `shorts/_kit/CATALOG.md`;
   3. `series/<serie>/SERIE.md` o los tokens de la campaña (`video`: kit, cierre) si la pieza es de una serie;
   4. `shorts/fuentes/<slug>/LEEME.md` → `tomas/<id>/transcripcion.md` entero → las hojas de los tramos candidatos.
      Sin voz (`--tipo tomas`), mandan la hoja y `analisis.json`.
3. **Elegir las piezas** (por defecto 3–6 de un culto; `--cuantos N`; la calidad cae pasadas ~5). Qué recortar de
   una prédica y qué no: oficio §8. Variedad en la semana: una enseñanza, la alabanza o la gente (sin voz, con
   música), un llamado de la campaña, un testimonio.
4. **Dirigir cada pieza**, en este orden (cada decisión queda en `cortes.json`):

   | # | Decisión | Campo | De dónde sale |
   |---|---|---|---|
   | 1 | Destino, tipo y formato | `tipo` (`reel`·`short`·`story`·`video`), `subtitulos` | El plan. Tabla «Destino» abajo |
   | 2 | Estilo base | `kit` (`null` = el de la campaña) | `CATALOG.md` → Kits |
   | 3 | Estructura: gancho → idea → remate | orden de `segmentos` | oficio §1. Escribir primero el gancho y la última línea; la frase más fuerte puede ir primero si el sentido no cambia; terminar justo cuando el punto aterriza (la última palabra entera: el motor le deja 0,6 s de cola antes del cierre) |
   | 4 | Storyboard plano por plano | `plano`, `quien`, `camara`, `empuje`, `transicion` por segmento + `por_que` | oficio §2 (talking head, dos personas, ritmo) |
   | 5 | Texto en pantalla | `gancho`, `enfasis`, `subtitulos_estilo`, `enfasis_grande`, `rotulos` | oficio §3–4; `CATALOG.md` |
   | 6 | Insertos | `insertos` (ventana con versículo o captura; inserto libre) | `CATALOG.md` → Componentes. Entra en la palabra que sostiene |
   | 7 | Sonido | `musica`, `musica_vol`, `ambiente`, `sonidos`, `firma` | oficio §6; `tools/sonido.sh buscar --uso …`; si falta, `/jer-sonido` |
   | 8 | Cierre y portada | `cta`, `cierre`, `portada {toma, t, titulo}` | Kit/campaña; un cuadro nítido con la cara y la emoción de la idea |
   | 9 | Personas | `personas`, `consentimiento` | `/jer-foto` (fichas); oficio §8 |
   | 10 | Lógica del montaje | `notas_edicion` | Una o dos frases: por qué este ritmo. El montador lo lee |

5. **Validar:** `$V cortes <slug>` → `cortes.md` y avisos, mirar `cortes.jpg`. Hasta 0 avisos o avisos explicados.
   Pasar el **test de la pieza** (oficio §9): ¿los 3 primeros segundos funcionan sin contexto y sin sonido? ¿una
   sola idea? ¿la compartiría un desconocido? Un «no» = recortar de nuevo o descartar.
6. **Entregar:** `cortes.md` (para que el equipo elija) y la lámina. Si piden el video ya, `/jer-short <slug> <id>`.
   Después del render, **mirar la hoja de `/jer-short` como director**: ¿el gancho se entiende sin sonido? ¿el
   énfasis cae donde pesa? ¿la ventana tapa algo? Lo que no funcione se corrige aquí, en `cortes.json`.

### Destino → tipo, formato y subtítulos

| Destino / pieza | `tipo` | Formato | Subtítulos quemados |
|---|---|---|---|
| Reel, short de YouTube, story | `reel` · `short` · `story` | 9:16 | **sí** |
| Horizontal para Instagram/Facebook (feed), WhatsApp, comunicado | `video` | 16:9 | **sí** |
| Horizontal para YouTube | `video` | 16:9 | **no** (`"subtitulos": false`); se sube el `.srt` |
| Tomas sin voz (b-roll, alabanza cantada) | cualquiera | — | **no** (la letra, si hace falta, como texto en pantalla) |
| Pantalla del culto | — | — | no es de aquí: `/jer-pantalla` |

Una misma idea para dos destinos = dos piezas con su `id` (y su fila del plan). El mismo material en otro
formato sin cambiar la dirección: `/jer-short … --formato`.

## Recursos primero

Antes de pedir algo nuevo, buscar en la librería que corresponde; si no está, pedirlo a su dueña (que lo versiona,
lo ficha y lo cataloga para la próxima vez). Nunca se genera un recurso suelto dentro de una pieza.

| Necesito | Busco en | Si no existe |
|---|---|---|
| Un estilo, un componente, un efecto en pantalla | `shorts/_kit/CATALOG.md` | `/jer-edicion` (kit, opción del motor o componente) |
| Música, ambiente, efecto, firma | `tools/sonido.sh buscar` · `sonidos/CATALOG.md` | `/jer-sonido` |
| Objeto o textura (cierre, fondo de un inserto) | `assets/CATALOG.md` | `/jer-asset` |
| Foto de una persona (portada, inserto) | `fotos/CATALOG.md` (con consentimiento) | `/jer-foto` |
| Portada o miniatura | — | `/jer-arte` (con el fotograma de `/jer-short portada`) |
| Voz en off | — | `tools/sonido.sh voz` con la voz de JER (`JER_VOZ_ID`; sin elegir → `[POR CONFIRMAR]`) |

## `cortes.json`

```json
{
  "fuente": "2026-11-29-culto",
  "campana": "navidad-2026",
  "shorts": [
    {
      "id": "2026-12-01-casa-perfecta",            // id del plan si existe; si no, <fecha de publicación>-<slug>
      "titulo": "Dios no espera una casa perfecta",
      "tipo": "reel",                                // reel (≤ 90 s) · short (≤ 60 s) · story (≤ 60 s) · video (16:9, ≤ 15 min)
      "serie": "predica-60s",                        // serie de /jer-serie, si aplica
      "kit": null,                                   // null = el de la campaña o «estandar» (CATALOG.md → Kits)
      "look": null,                                  // null = el del kit (jer · mate)
      "subtitulos": true,                            // false = solo .srt
      "subtitulos_estilo": null,                     // null = el del kit (jer · revelado)
      "gancho": "La primera Navidad no fue perfecta", // 3–7 palabras, primeros 3 s; opcional en «video»
      "por_que": "Idea completa en 22 s, contraste y remate personal",
      "enfasis": ["Navidad", "perfecta"],            // 2–4 palabras
      "enfasis_grande": [],                          // 2–4 frases, solo con «revelado»: ["su presencia", …]
      "segmentos": [
        { "toma": "t01", "in": 1217.8, "out": 1224.2, "plano": "medio", "camara": "deriva", "por_que": "contexto" },
        { "toma": "t01", "in": 1224.2, "out": 1232.0, "plano": "cerrado", "camara": "fijo", "transicion": "corte",
          "ajustar": false, "por_que": "la idea central" }
      ],
      "insertos": [
        { "t": 5.55, "dur": 4.7, "tipo": "ventana", "titulo": "Biblia", "referencia": "Santiago 1:5 · NTV",
          "texto": "«Si necesitan sabiduría, pídansela a nuestro generoso Dios…»", "resaltado": "pídansela a nuestro generoso Dios" }
      ],                                              // t y dur en tiempo de la pieza
      "rotulos": [ { "t": 0.6, "dur": 3.5, "nombre": "Roxana", "cargo": "Equipo Más Cerca" } ],
      "musica": "musica/esperanza-piano",           // null = sin cama · omitido = la del kit
      "sonidos": [ { "seg": 3, "en": 14.7, "id": "sfx/disco-raya" } ],   // anclado: segundo de la TOMA del segmento 3
                                                                       // (sobrevive a recortes); { "t": 0.2 } = absoluto
      "correcciones": [ ["el es mas que", "él es más que"] ],
      "portada": { "toma": "t01", "t": 1229.0, "titulo": "Dios no espera una casa perfecta" },
      "personas": ["predicador", "publico"],         // predicador, pastor, alabanza, publico, ninos, <nombre>…
      "consentimiento": { "predicador": "si", "publico": "de_espaldas" },  // si · no · pendiente · de_espaldas
      "cta": "Una Navidad más · JER Iglesia",       // texto del cierre; null = el del kit
      "notas_edicion": "Cortes entre frases con medio ↔ cerrado; empuje lento en el cierre."
    }
  ]
}
```

- `in`/`out` en segundos **de la toma** (los de `transcripcion.md`). `ajustar: false` en un segmento sin voz o en
  habla continua (no lo mueve a la palabra).
- Valores válidos de `kit`, `look`, `subtitulos_estilo`, `transicion`, `plano`, `camara`, insertos y su cuándo:
  **`shorts/_kit/CATALOG.md`** (no se repiten aquí).
- `voz` (`limpia` · `fuerte` · `natural`) y `encuadre` (`auto` · `centro` · 0–1) son técnicos: los explica `/jer-short`.

## Lo que el análisis sabe de cada toma

`ingerir` (y, la primera vez, `cortes`) deja por toma:

- **`color`** en `fuente.json`: el perfil de la cámara (las Sony graban **HLG**). Lo convierte el motor en el
  recorte; el director no lo toca (ver `/jer-short`).
- **`personas.json`**: quién está en cuadro (x, y de la cara y su ancho, en 0–1) y **quién habla** cada medio
  segundo (labios con MediaPipe FaceMesh, comparado con su movimiento sin voz). `cortes` escribe en cada segmento
  `habla` (índice o `?`) y avisa «nadie en cuadro mueve los labios».
- **`analisis.json`**: nitidez, movimiento, rostros y volumen por segundo; `hojas/`: contactos con su tiempo.

## Referencias

- Paleta y oficio: `/jer-edicion` → `shorts/_kit/CATALOG.md`, `references/oficio.md`.
- Siguiente paso: `/jer-short`. Consentimiento: `/jer-foto`. Calendario: `/jer-plan`. Sonido: `/jer-sonido`.
- La transcripción es local: Whisper large-v3 con `faster-whisper` dentro de `tools/video.sh` (nada sale de la máquina).

| Cierre azul (aviso «paleta BASE» de `armar`) | La campaña de la pieza (`jer-AAAA-MM`, `ayuno-…`) no tiene capa de tokens en `series/`, y el cierre cae en la base de la marca | Poner `"tokens": "<campaña de la temporada>"` (en diciembre, `navidad-2026`): toda pieza que sale en una temporada lleva su paleta |
| Tramo «dudoso» (aviso de `cortes`) | Whisper marca una frase idéntica a la anterior como posible alucinación; en tomas de grabación suele ser un segundo intento real | Escucharlo; si es real, sirve: `armar` subtitula todo tramo elegido (incluidos los dudosos) |
| Palabra estirada (aviso de `cortes`) | Whisper alineó mal un tramo con trabas: una palabra dura segundos y las demás quedan comprimidas; subtítulos y bordes salen mal | `tools/video.sh realinear <slug> <toma> <desde> <hasta>`: re-transcribe el tramo por partes (entre silencios, sin VAD) y corrige `transcripcion.json` (segmento marcado `realineado`). También cuando Whisper va adelantado 0,3–0,6 s en toda una toma (subtítulos antes que la voz): realinear la toma entera. En prédicas lentas, una palabra larga puede ser real (se estira al hablar) |
