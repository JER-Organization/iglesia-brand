---
name: jer-edicion
description: Es el LIBRO DE ESTILO de edición de video de JER Iglesia y el que lo hace crecer. Administra la paleta de edición (`iglesia-brand/shorts/_kit/`: kits, looks, estilos de subtítulos, componentes en pantalla, transiciones, con cuándo usar cada uno) y el oficio (`references/oficio.md`: gancho, ritmo, subtítulos, color, audio, plataformas, contenido de iglesia, con fuentes). APRENDE de referencias — un video que editó alguien bien (la editora de JER, un reel que funcionó, un ejemplo de otra iglesia) —: lo mide con el motor (ritmo, color, audio, gráficos que entran y salen, hojas a 4 fps), escribe su ficha, decide si el aprendizaje es un kit, una opción nueva del motor o una regla del oficio, lo implementa, lo calibra contra la referencia y lo deja en el catálogo para que `/jer-clips` y `/jer-short` lo usen desde ese día. Úsala cuando manden un video «de referencia» o «así quiero que se vea», pidan actualizar la forma de editar, crear o cambiar un kit, un look o un estilo de subtítulos, un componente nuevo (tarjeta, contador, título animado), revisar o explicar el estilo de edición, o cuando una pieza necesite algo que la paleta no tiene.
argument-hint: aprender <video> [--slug AAAA-MM-slug] [--contra <render nuestro>] · kit <nombre> "<para qué>" · componente "<qué>" · revisar
allowed-tools: Bash, Read, Write, Edit, Skill, Agent
---

# jer-edicion — el libro de estilo de edición

Tres skills hacen un video y cada una tiene un solo trabajo:

| Skill | Rol | Decide | Escribe |
|---|---|---|---|
| **`/jer-edicion`** | Libro de estilo | **Qué herramientas existen y cuándo sirven** (kits, looks, subtítulos, componentes) y cómo se aprende una nueva | `shorts/_kit/` (kits, `CATALOG.md`, `referencias/`), `references/oficio.md`, el motor cuando falta una capacidad |
| `/jer-clips` | Director | **Qué se cuenta y cómo en esta pieza**: momentos, orden, planos, kit, énfasis, insertos, sonido | `shorts/fuentes/<slug>/cortes.json` |
| `/jer-short` | Montador | **Nada creativo**: ejecuta `cortes.json` con el motor, renderiza, revisa la calidad técnica | `shorts/<id>/` y el MP4 |

Es la misma división que en los artes (`/jer-pinterest` + librerías → `/jer-brief` dirige → `/jer-arte` produce).
Si una regla dice **cuándo** usar algo, vive aquí. Si dice **qué se usa en esta pieza**, la escribe `/jer-clips`
en `cortes.json`. Si dice **cómo lo ejecuta el motor o qué revisar técnicamente**, vive en `/jer-short`.

```
referencia (video bien editado)
   └─► tools/video.sh referencia <archivo> --slug <s> [--contra <nuestro>] [--texto]
          shorts/_kit/referencias/<s>/ medidas.json · hojas/ (4 fps, con tiempo) · palabras.json
   └─► esta skill MIRA las hojas y escribe ficha.md (qué hace, con números)
   └─► decide el destino de cada aprendizaje:
          valor nuevo de algo que existe ──► kits.json / tokens de campaña
          capacidad nueva ──────────────► tools/video.py (+ calibrar contra la referencia)
          regla de criterio ────────────► references/oficio.md
   └─► CATALOG.md (+ fila en «Referencias aprendidas») ──► /jer-clips la usa en la próxima pieza
```

Repo: la raíz de este repositorio (rutas relativas a ella). Motor: `tools/video.sh` (`tools/video.py`). Oficio:
[`references/oficio.md`](references/oficio.md).

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Copiar la referencia entera** | Se replica también lo que está mal (su audio recortando, una captura borrosa) | La ficha separa «qué adoptamos» de «lo que NO se copia». Lo técnico del motor (LUFS, zonas seguras, Rec.709) no se negocia |
| **La regla en la skill equivocada** | El cuándo de un componente queda escrito en `/jer-short`, el director no lo ve y el montador decide estilo | Cuándo → `CATALOG.md`/`oficio.md` (aquí). Qué en esta pieza → `cortes.json` (`/jer-clips`). Cómo se ejecuta → `/jer-short`. Nunca la misma regla en dos lugares: se enlaza |
| **Un kit por video** | `kits.json` se llena de variantes de una sola pieza | Un kit es un estilo que se repite (≥ 3 piezas previsibles). Un ajuste puntual va en el `cortes.json` de esa pieza |
| **Medir a ojo** | «Más cálido», «más chico» sin números: el look nuevo no se parece a la referencia | `referencia --contra` da la diferencia de color; tamaños y posiciones se miden en las hojas en px y % del alto. Calibrar hasta ≤ 3 de diferencia en `YAVG/YHIGH/SATAVG/UAVG/VAVG` |
| **Capacidad nueva sin catálogo** | El motor sabe hacer algo que nadie usa porque no está en `CATALOG.md` | Una opción nueva del motor no está terminada hasta que tiene su fila en `CATALOG.md` con el cuándo |
| **Cambiar el valor por defecto en silencio** | Se cambia `estandar` y todos los videos de la semana salen distintos | Cambiar un kit o el look `jer` es decisión de marca: proponerlo con la comparación y esperar el sí. Lo nuevo entra como opción (kit o valor nuevo) |
| **Borrar** | Un kit o un look viejo que usaba una pieza publicada | No se borran: se marcan `"obsoleto": "<por qué y qué lo reemplaza>"` en `kits.json`. Las piezas ya armadas guardan el suyo en `short.json` |
| **Generar recursos sin buscar** | Música o un objeto que ya existían | Sonidos → `/jer-sonido buscar`; objetos y texturas → `assets/CATALOG.md` (`/jer-asset`); fotos → `fotos/CATALOG.md` (`/jer-foto`). Solo se generan si no existen, por su skill dueña |

## `aprender <video>` — de una referencia a la paleta

1. **Medir:** `tools/video.sh referencia <archivo> --slug <AAAA-MM-slug> --texto` (y `--contra <nuestro render>` si
   hay una versión nuestra del mismo material). Deja `medidas.json` (cortes y planos/min, color medio por
   `signalstats`, LUFS y pico, silencios, **gráficos que entran y salen** por zona de una grilla 3×3, palabras/s)
   y las hojas a 4 fps con el tiempo impreso. Videos de Pinterest/Instagram: bajarlos antes con `yt-dlp` a una
   carpeta de trabajo (no se redistribuyen: son referencia).
2. **Mirar todas las hojas** (Read) y los cuadros clave a resolución completa (`ffmpeg -ss <t> -frames:v 1`).
   Recortar y apilar cuadros cada 0,1 s para ver una animación (`-vf fps=10,crop=…,tile=3x2`).
3. **Escribir `ficha.md`** (la plantilla la deja el comando): qué es, lo medido, tabla «Lo observado»
   (recurso, qué hace, tiempos, cómo: tamaño en px y % del alto, posición, animación, duración), «Qué adoptamos y
   dónde quedó» y «Lo que NO se copia».
4. **Decidir el destino de cada aprendizaje** (tabla de abajo) y llevarlo a cabo.
5. **Probar:** una pieza real con el cambio (armar + `render --borrador` + hoja), comparada con la referencia.
   Si es un look: `referencia … --contra` hasta ≤ 3 de diferencia.
6. **Registrar:** `CATALOG.md` (la fila del recurso y una fila en «Referencias aprendidas»), `oficio.md` si es
   criterio, y la tabla de la ficha con «hecho».
7. **Entregar:** qué se aprendió, la comparación (cuadros lado a lado) y lo que necesita aprobación.

| El aprendizaje es… | Destino | Ejemplo |
|---|---|---|
| Un valor distinto de algo que ya existe | `kits.json` (kit nuevo o valor en uno) o los tokens de la campaña (`video`) | fundido de 0,8 s en lugar de 0,6 |
| Algo que el motor no sabe hacer | `tools/video.py` (composición HyperFrames, ver Conexiones) + fila en `CATALOG.md` | subtítulos que se revelan, ventana macOS, look mate |
| Un criterio (cuándo, cuánto, por qué) | `references/oficio.md`, sección que corresponda, con la fuente | «el versículo entra en la palabra que sostiene» |
| Un recurso (música, objeto, textura) | La skill dueña: `/jer-sonido`, `/jer-asset` | una cama de piano como la de la referencia |
| Algo que no sirve para JER | Solo la ficha («lo que NO se copia») | audio recortando |

## `kit <nombre>` · `componente "<qué>"`

- **Kit:** entrada en `shorts/_kit/kits.json` (`descripcion`, `transicion {tipo, dur}`, `punch`, `deriva`, `cierre`,
  `sfx`, `sfx_vol`, `look`, `subtitulos`, `audio {cama, transicion, firma}` con ids de `sonidos/`, `cta`) + su fila
  en `CATALOG.md` + una pieza de prueba. Una campaña o serie lo fija con `"video": {"kit": "<kit>"}` en sus tokens
  (`/jer-serie`).
- **Componente:** una composición generada por `armar` (como `html_ventana`): parámetros en `cortes.json`, posición
  por zonas con nombre (no px a mano), seek-safe (todo en la línea de tiempo GSAP, sin `Math.random`/`Date.now`),
  fuentes y colores de los tokens. Primero buscar en el registro de bloques de HyperFrames (`npx --yes hyperframes@0.8.148 catalog`) si existe uno base. Si un
  inserto libre (`src`) se repite en 2 piezas, se vuelve componente.

## `revisar`

Recorre `kits.json` contra `CATALOG.md` (cada kit, look y estilo del motor tiene su fila y viceversa), las
fichas de `referencias/` (todo «hecho» o con su porqué) y `oficio.md` contra las skills (`/jer-clips` y
`/jer-short` enlazan, no repiten). Lista lo que falta.

## Referencias

- Paleta: `iglesia-brand/shorts/_kit/CATALOG.md` · kits: `shorts/_kit/kits.json` · fichas: `shorts/_kit/referencias/`.
- Oficio: [`references/oficio.md`](references/oficio.md).
- Usan esto: `/jer-clips` (dirige con la paleta y el oficio) · `/jer-short` (ejecuta) · `/jer-serie` (fija el kit
  de una serie) · `/jer-pantalla` (motion de la sala: tiene sus propias reglas, BRAND §12).
- HyperFrames (motor de render, se baja solo con `npx`): la documentación de HyperFrames (hyperframes.heygen.com; `npx --yes hyperframes@0.8.148 --help`). Si el plugin de HyperFrames
  para Claude está instalado, sus skills `/hyperframes*` ayudan, pero no hacen falta.
