# Oficio de edición de video — JER Iglesia

El **criterio** (cuándo, cuánto, por qué) para dirigir video. Lo lee `/jer-clips` antes de dirigir y lo mantiene
`/jer-edicion`. Las herramientas concretas y su sintaxis están en `iglesia-brand/shorts/_kit/CATALOG.md`; cómo las
ejecuta el motor, en `/jer-short`.

Marcas: **[consenso]** varias fuentes independientes · **[oficial]** documentación de la plataforma ·
**[opinión]** una sola fuente · **[JER]** aprendido de una referencia propia (ficha en `shorts/_kit/referencias/`).
Investigación base: 2026-11-29 (fuentes al final de cada línea). Una regla nueva entra con su marca y su fuente.

## §1 Gancho y estructura

- **El mensaje en los primeros 3 s**; el gancho completo puede llegar a 6 s. [oficial: TikTok creative best practices]
- **Tres ganchos alineados**: lo que se ve, lo que se dice y el texto en pantalla (3–7 palabras) plantean **un
  solo tema y una sola pregunta**. [consenso: Kallaway (resúmenes), Jenny Hoyos]
- El gancho **se entiende sin sonido**. [consenso: Hoyos, TikTok]
- **Escribir primero el gancho y la última línea**; encadenar los beats con «pero» / «entonces»; adelantar lo que
  viene (presagio). Forma: gancho rápido → desarrollo medio → pico → resolución → final rápido. [opinión: Hoyos]
- **Terminar justo cuando el punto aterriza.** No anunciar el cierre («para terminar…»): se pierde gente. [consenso:
  documento de producción de MrBeast, REACHRIGHT]
- **Pero la última palabra entera, y que respire.** Terminar rápido es no agregar nada después del punto, no cortar la palabra: entre que la voz se apaga y entra el logo van ~0,5–0,7 s de la persona en cuadro (el remate se asienta; un corte sobre la sílaba se siente apurado y amateur). Lo aplica el motor (`COLA_FINAL`). [JER: pedido del equipo, nov. 2026]
- El título y la portada prometen algo; la pieza lo cumple en los primeros segundos o la gente se va. [MrBeast]
- En horizontal: el tema claro **antes de 10 s**; cada bloque de ~30 s debe sostenerse solo; un re-enganche (pregunta,
  giro, cambio visual) hacia el minuto 3 y el 6 en piezas largas. [opinión: editores en descript.com; MrBeast]
- **Duración:** reel/short de prédica **30–60 s** (25–45 lo más común); < 15 s rara vez completa una idea; > 60 s
  pierde en Reels/Shorts; tope 90. Anuncios: lo que dure el dato + la invitación (15–30 s). [consenso: REACHRIGHT,
  Church Tech Today; TikTok dice 21–34 s para anuncios]
- Instagram Reels y YouTube Shorts ya admiten **hasta 3 min**: es un límite, no una meta. [oficial]

## §2 Montaje: el storyboard

### Una persona a cámara (talking head)

Un solo plano largo pierde a la gente. Cuatro herramientas; el director decide cuál va en cada frase:

| Herramienta | Qué es | Cuándo | En `cortes.json` |
|---|---|---|---|
| **Corte entre frases** (jump cut) | Un segmento por frase; se quitan pausas, «eh», repeticiones | Siempre que la toma tenga relleno | segmentos contiguos; en toma continua `in` = `out` anterior, en el hueco entre palabras, y `ajustar: false` |
| **Plano medio con deriva** | Pecho arriba, movimiento casi imperceptible | Contexto, explicación, lo que va entre planos cerrados | `plano: "medio"` · `camara: "deriva"` |
| **Plano cerrado fijo** (punch-in) | El corte salta a hombros arriba y se queda quieto | La idea central, el dato (hora, lugar), una palabra fuerte. Esconde el salto del corte | `plano: "cerrado"` · `camara: "fijo"` |
| **Empuje lento** | La cámara se acerca despacio toda la frase | Lo íntimo, lo que pesa: oración, presencia de Dios, testimonio, reflexión final | `camara: "empuje"`, `empuje` 0,06–0,10 |

- **Punch-in escaso y anclado al inicio de una frase**, no alternando por costumbre; un zoom que se nota distrae.
  [consenso: vizard.ai, foros de editores] No hay cifra fiable de «cada N s» (ver §10).
- **Una toma continua buena no se corta para «dar ritmo»**: si la persona está bien encuadrada, habla sin relleno y
  la pieza es corta, el movimiento lo pone el texto (subtítulos `revelado`, énfasis grande, ventana). [JER: editora,
  nov. 2026 — 27 s, un solo plano, 2,9 palabras/s]
- Un tema sensible pide menos cortes y empujes largos; un anuncio con energía, cortes más seguidos y planos cerrados.
  Decidir primero **qué emoción** debe dejar la pieza. [opinión: Dan Hinz]
- Entre frases de la misma toma la transición es **corte** (un fundido ahí parece error).

### Dos o más personas en cuadro

1. **Abre en `conjunto`**: presenta a quienes van a hablar.
2. **Cada frase, plano de quien habla** (`medio` o `cerrado`, `quien: "hablante"`); si cambia quien habla, el corte
   va directo a la nueva persona.
3. **Entre dos planos de la misma persona, un `conjunto`** (muestra a quien escucha); nunca más de dos individuales
   seguidos de la misma persona.
4. **Cierra en `conjunto`** con empuje: el lema o la despedida son de todas.
5. `habla: ?` (dos a la vez o no se distingue) → `conjunto`; una frase con dos voces → dos segmentos.
6. Tres personas en vertical no caben: el `conjunto` toma a quien habla y a su vecina.
7. Nunca abrir con un tramo «voz fuera de cámara».

### Ritmo

1. **Alternar planos**: dos cortes seguidos con el mismo plano se ven como un salto. Medio → cerrado → medio → empuje.
2. **Cortar entre palabras, nunca dentro** (el motor ajusta a la palabra; en habla continua `ajustar: false`).
3. **J-cut / L-cut** (la voz entra antes del plano o sigue sobre el siguiente) para unir planos sin que se note el
   corte; unos pocos cuadros, a oído. [consenso: Adobe, Premiumbeat]
4. **B-roll con propósito, no genérico**, y nunca mudo: con su sonido ambiente bajo la voz. En clips de un solo orador
   no es imprescindible. [consenso: Moreland, Hollyland; Opus (vendedor): 6 % de los clips que rinden]
5. Anotar `por_que` en cada segmento y `notas_edicion` en la pieza.

Ejemplos: anuncio de 27 s, una persona, con cortes → contexto `medio deriva` → idea `cerrado fijo` → invitación
`medio deriva` → «estar en su presencia» `medio empuje 0,07` → el dato `cerrado fijo` → reflexión `medio empuje 0,09`.
El mismo anuncio en toma continua (kit `conversacion`) → sin cortes, `revelado` + 4 frases grandes + ventana. Dos
personas, 15 s → `conjunto` → `cerrado` de 1 → `conjunto` → `medio` de 0 → `conjunto empuje`.

## §3 Subtítulos

- Van quemados en redes: mejoran el tiempo de visionado (+5 % a +12 % según el estudio) y la accesibilidad; **sin
  subtítulos** es el error más grave en clips de iglesia. [consenso: Facebook/instapage; REACHRIGHT]
- **Velocidad de lectura en español: ≤ 17 caracteres/s** en adultos; ≤ 2 líneas, ≤ 42 caracteres por línea, cortar
  por unidad de sentido (no separar artículo de sustantivo). Un subtítulo dura ≥ 0,83 s y ≤ 7 s y sale ≥ 0,5 s
  después de la voz. [oficial: Netflix, castellano/latinoamericano] El motor agrupa con estas reglas.
- **Un solo sistema**: no quemar subtítulos y además activar los automáticos de la app. [opinión: reap.video]
- **Zona segura en 9:16 (1080×1920)**: ninguna plataforma publica cifras orgánicas y las de anuncios discrepan.
  Síntesis: texto entre y ≈ 1100 y 1380, nunca por debajo de y ≈ 1420 (botones y descripción), ≥ 140 px del borde
  derecho (íconos), ≥ 220 px del borde superior. [consenso flojo: Meta y Google ads, TikTok, revid, syllaby] El motor
  pone el borde inferior a 540 px del fondo.
- **Una fuente, un color de acento**; contraste con sombra o placa, nunca texto blanco sin sombra sobre pared clara.
  [consenso]
- Estilos: `jer` (palabra encendida, grande: energía, mucho texto) y `revelado` (cercano, deja respirar la imagen).
  El karaoke heavy en mayúsculas tipo Hormozi es un estilo de marca ajeno, no una norma. [opinión]
- **Revisar las citas bíblicas y los nombres** en la transcripción antes de quemar (Whisper falla en «Romanos 8:28»).
  [opinión: REACHRIGHT; JER]
- **Sin subtítulos**: YouTube (se sube el `.srt`), tomas sin voz, alabanza cantada (si hace falta, la letra como
  texto), pantalla del culto.

## §4 Énfasis, texto en pantalla e insertos

- **Tiempo en pantalla de un texto: 1 s por cada 2–3 palabras** (≈ palabras ÷ 2,5 + 1 s); que se pueda leer dos
  veces. [consenso flojo: Biteable, BBC citado]
- **El énfasis es escaso**: 2–4 palabras de color o 2–4 frases grandes por pieza, ≤ 1 grande cada 5–7 s, y siempre lo
  que carga la idea (en JER, casi siempre lo que se dice de Dios). El tamaño cambia para marcar; el resto queda igual.
  [JER: editora — UNA PAUSA · SU PRESENCIA · SU GUÍA · SU DIRECCIÓN]
- **El texto del gancho va además de los subtítulos** en los primeros segundos. [opinión: Kallaway]
- **Lo real gana a lo genérico**: una captura, una cita, un dato concreto antes que una animación decorativa. [consenso:
  Moreland, Shuback]
- **El versículo como ventana**: entra en la palabra que sostiene, lejos de la cara (arriba, del lado opuesto al que
  mira), el texto literal con su versión y la parte clave resaltada. [JER: editora]
- **Sin intro de logo a pantalla completa** al inicio (daña la retención temprana); la marca va al cierre. [consenso:
  REACHRIGHT, Opus ~1 %]
- Flechas, emojis: no hay reglas de expertos; en JER no se usan salvo que una serie los pida.

## §5 Color

- **Primero corregir** (balance, exposición, igualar tomas), **después el look**. [consenso: Adobe]
- **La piel manda**: en el vectorscopio cae sobre la línea de piel (entre rojo y amarillo) en cualquier etnia; se
  ajusta al final. Rostro claro ≈ 60–70 IRE, oscuro ≈ 40–55. [consenso flojo: Adobe, StudioBinder, Hollyland]
- **Un look por pieza** y del catálogo (`jer` o `mate`); el look se calibra contra su referencia con números
  (`tools/video.sh referencia --contra`), no a ojo. [JER]
- **Interior con luz suave y alguien a cámara → `mate`**: altas comprimidas, saturación baja, rosado-beige; los textos
  quedan blancos sobre una imagen más quieta. [JER: editora]
- **Etiquetar no es convertir**: HLG/PQ se convierte a Rec.709 de verdad (lo hace el motor); tags ausentes o rango
  completo/limitado mal puestos dan el look «lavado». [consenso: trac.ffmpeg, cined]
- **Contra el banding** de la compresión de las apps: grano fino antes de exportar (lo pone el motor), evitar
  degradados lisos, no recomprimir. [consenso: Premiumbeat, Boris FX]

## §6 Audio

- **−14 LUFS integrado, pico ≤ −1 dBTP** para todo (YouTube normaliza a −14; Instagram y TikTok no publican cifra).
  El motor deja −14 / −1,5. [consenso]
- **Música bajo la voz 10–15 dB** (el motor: `volumen` 0,10–0,15 ≈ 14–18 dB). Público mayor prefiere más diferencia:
  en prédicas y anuncios para toda la iglesia, del lado bajo (0,08–0,10). [consenso: descript, Adobe; Universidad de
  Salford/AES: mayores de 50 prefieren ≥ 7 LU]
- **Música quirúrgica**: sin voces, debajo, y solo si suma; un clip de prédica puede ir sin cama. En piezas largas
  0,06–0,08. [opinión: Moreland; Opus <2 % con música]
- **Cadena de voz**: pasa-altos 80–100 Hz → de-esser (4–12 kHz) → compresión 2:1–4:1 con ~3 dB de reducción (es el
  preset `limpia`). Antes que todo: sin recorte, ruido bajo, el mismo volumen entre tomas. [consenso: Rode, tutsplus]
- **SFX: uno por función** (whoosh = movimiento lateral, pop = aparición), nunca de relleno. [opinión] La firma
  sonora solo en el cierre.
- Grabar con micrófono de solapa, no de sala, siempre que se pueda. [opinión: REACHRIGHT]

## §7 Plataformas y exportación

| Destino | Formato | Duración | Notas |
|---|---|---|---|
| Instagram Reels | 1080×1920, 30 fps, H.264 High, AAC 48 kHz | hasta 3 min (desde ene-2025) | Cuadrícula del perfil en **3:4**: la portada se piensa para el recorte central. Sin marcas de agua de otras apps |
| TikTok | 1080×1920 | — | Mismo MP4 que Reels |
| YouTube Shorts | 1080×1920 | hasta 3 min | La portada es un cuadro del video: el primer cuadro y el de `portada.t` deben funcionar como miniatura |
| YouTube (largo) | 1920×1080, H.264 High, BT.709, 4:2:0, 8 Mb/s a 30 fps, AAC 48 kHz | — | Miniatura 1280×720 < 2 MB (`/jer-arte`); `.srt` aparte |
| Facebook / WhatsApp | 16:9 o 9:16 | — | Subtítulos quemados |

[oficial: YouTube 1722171 y 15424877, Instagram vía prensa; consenso secundario TikTok]

## §8 Iglesia

- **Qué recortar** de una prédica: el contraste («el mundo dice X, Jesús dice Y»), el versículo **con su aplicación en
  una línea**, el **giro** de una historia (no su preparación), una definición citable, un reto o una confesión.
  Una prédica suele tener ≥ 3. [opinión: REACHRIGHT]
- **Qué no**: anuncios y logística dentro del culto, chistes internos, oraciones (se ven actuadas fuera del culto),
  lectura sin aplicación, el pastor leyendo notas, una frase fuera de contexto que cambie lo que quiso decir, humor o
  picos emotivos que necesitan lo anterior. [opinión: REACHRIGHT]
- **Cadencia**: 3–6 clips por prédica; el primero domingo en la noche o lunes, después uno por día (lo calendariza
  `/jer-plan`; no se publica todo el lunes). [opinión: REACHRIGHT]
- **Menores** [consenso: guías eclesiales; Ecuador]:
  - nunca sin consentimiento de su representante; mayores de 15 dan además el suyo (Código de la Niñez, art. 52);
  - no nombrarlos ni etiquetarlos; el permiso dice qué se filma y dónde aparece; se retira si lo piden;
  - **el art. 52 num. 2 del Código de la Niñez prohíbe usar a niños y adolescentes en programas de proselitismo
    religioso**: una pieza donde un menor es protagonista de un llamado o una invitación se consulta antes (pendiente de
    revisión legal). Un menor de fondo, de espaldas o no identificable, con el criterio de `/jer-foto`.
- Las iglesias grandes (Elevation, Life.Church) no publican cómo editan: lo que circula con cifras es marketing de
  agencias. Se aprende de lo que se puede medir (`/jer-edicion aprender`).

## §9 Revisión y resultados

- **Test de la pieza** antes de montar (lo hace el director): ¿los 3 primeros segundos funcionan sin contexto y sin
  sonido? ¿una sola idea? ¿la compartiría un desconocido? ¿se entiende en silencio con los subtítulos? Un «no» =
  recortar de nuevo o descartar. [opinión: REACHRIGHT]
- **Ver el render en el teléfono** (la hoja de `/jer-short` y el MP4), y mirar los subtítulos en su momento más ancho.
  [consenso: captions.ai, reap.video]
- **Medir con el primer día** y comparar piezas parecidas; mirar retención (vistas vs. deslizadas, tiempo medio) más
  que vistas. Lo que funcione se vuelve aprendizaje (`/jer-edicion`). [MrBeast; YouTube]

## §10 Mitos — no usar como regla

- «Un cambio visual cada 3 s»: sin estudio que lo respalde (las cifras van de 1,5 a 60 s).
- «Punch-in de 110–120 %»: sin fuente; el motor usa 1,12 y solo donde la frase lo pide.
- «El 85 % ve sin sonido»: dato de Facebook de 2016. Los subtítulos van por accesibilidad y retención, no por esa cifra.
- «Instagram y TikTok normalizan a −14 LUFS»: no está publicado (solo YouTube).
- «Música a −20 dB bajo la voz»: sin fuente; lo medido es 10–15 dB.
- Zonas seguras «oficiales» en px: salen de guías de anuncios y discrepan hasta 300 px.
- Estadísticas de «clips que rinden» de vendedores (Opus): sin metodología; orientan, no mandan.

## §11 Humor (piezas guionadas)

El criterio de escritura vive en `jer-guion/references/humor.md`; aquí, lo que toca a la edición. [oficio: práctica
habitual de edición de comedia; validar con la primera pieza de JER y medirla con `aprender`]

- **El remate decide el corte.** Pausa de 0,4–0,8 s antes del remate (no se recorta aunque «sobre»); después, corte en
  seco en ≤ 0,5 s **o** la reacción sostenida ~1 s. Nunca un fundido después de un chiste.
- **Reacción > acción**: el plano de quien escucha es tan importante como el de quien habla. Punch-in (`cerrado fijo`)
  a la cara que reacciona.
- **Efectos de sonido**: uno por beat como máximo, anclado a la palabra (`sonidos: [{seg, en, id}]`), nunca encima de
  una línea que hay que entender. La cama baja o se va en el remate: el silencio es parte del chiste.
- **Sin risas grabadas** salvo ironía explícita.
- **Cortar 2–4 cuadros antes** de lo que parece «correcto» en los cambios de plano dentro de un beat: el humor vive
  del ritmo apretado (no en el remate: ahí va la pausa).
- El guion es el storyboard, pero **si una toma improvisada es más graciosa, gana la toma** (anotarlo en `por_que`).
- Kit: `comedia`. Recursos que el humor pide y el motor todavía no tiene: congelar imagen con texto, rampa de
  velocidad, zoom dramático rápido → `componente`.
