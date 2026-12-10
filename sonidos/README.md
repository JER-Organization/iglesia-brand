# Sonidos de JER: qué necesitamos y por qué

Esta librería es para los videos lo que `assets/` es para los artes: material propio, con versiones y
ficha, que se elige por lo que significa. Se genera con ElevenLabs (`/jer-sonido`). Para escuchar los
sonidos, abrir `escuchar.html`; la lista completa está en `CATALOG.md`.

## La dirección sonora (BRAND.md en sonido)

- **Cálida, orgánica, acústica.** Piano de fieltro, guitarra acústica y de nylon, cuerdas, pads suaves,
  palmas y percusión de mano. Moderna, pero sin la electrónica fría de un comercial de tecnología.
- **Táctil, como los objetos.** Los efectos suenan a lo que se ve en los artes: tela de terciopelo, papel
  que se rasga, una página de la Biblia, madera, un cerillo que enciende la vela, la pluma de la caligrafía.
  Así el sonido refuerza la marca en lugar de ser un «whoosh» genérico.
- **Siempre debajo de la voz.** En un short manda la palabra del predicador. Las camas van a 0,10–0,15 y sin
  voces cantadas (todas son instrumentales). La música sola, sin voz encima, es para recaps y montajes.
- **Nunca:** cascabeles de trineo ni nada de Papá Noel (BRAND, regla 9), risas grabadas de burla, ni efectos
  de terror, alarma o de videojuego agresivo.

## Qué sonidos necesita una iglesia en redes (y qué cubre el lote base)

El contenido de JER que se publica cada semana se repite en estos tipos de video. Para cada uno, lo que
necesita en sonido:

| Video | Qué necesita | Lote base |
|---|---|---|
| **Clip de prédica** (el 60 % de los shorts) | Una cama que no compita con la voz, y otra con más pulso para los clips rápidos | `musica/esperanza-piano`, `musica/pulso-moderno` |
| **Anuncio, lanzamiento o serie nueva** («sonido de motivación») | Una música que crezca hasta un clímax, un impacto y una subida para el título | `musica/motivacion-cinematica`, `sfx/subida-luz`, `sfx/impacto-suave`, `sfx/redoble` |
| **Evento, bautizo o resumen del domingo** | Celebración y comunidad, palmas, aplausos, el agua del bautizo | `musica/celebracion-acustica`, `sfx/aplausos`, `sfx/agua-bautizo`, `sfx/camara-foto` |
| **Testimonio** | Intimidad: guitarra sola, un latido en el gancho | `musica/intimo-guitarra`, `sfx/latido` |
| **Oración, devocional, Santa Cena** | Sin ritmo, solemne, ambientes de paz | `musica/oracion-pad`, `musica/solemne-cuerdas`, `ambiente/lluvia-ventana`, `ambiente/amanecer-pajaros` |
| **Humor, detrás de cámaras, jóvenes** | Divertido y con medida | `musica/alegre-divertido`, `musica/jovenes-energia`, `sfx/disco-raya`, `sfx/boing`, `sfx/risas`, `sfx/ta-da` |
| **Niños** | Juego, marimba, inocencia | `musica/ninos-juego`, `sfx/pop-suave`, `sfx/ding-idea` |
| **Navidad** (campaña vigente) | Calidez de hogar y la noche del pesebre | `musica/navidad-calida`, `musica/navidad-alegre`, `ambiente/chimenea`, `ambiente/mesa-familiar`, `ambiente/establo`, `ambiente/noche-grillos`, `sfx/campanitas`, `sfx/cerillo-vela`, `firma/jer-navidad` |
| **Relato bíblico o escena** | Lugares: desierto, mar, campo, ciudad | `ambiente/viento-desierto`, `ambiente/olas-mar`, `ambiente/ciudad-calle`, `ambiente/salon-antes-del-culto` |
| **Textos y tipografía en movimiento** | El texto que entra, la palabra que se escribe en Ballet, el objeto que se apoya | `sfx/tic-texto`, `sfx/pluma-escribe`, `sfx/golpe-madera`, `sfx/pasa-pagina`, `sfx/papel-rasgado`, `sfx/tela-barrido` |
| **Recordatorio o cuenta regresiva** | Notificación, reloj | `sfx/notificacion`, `sfx/reloj-tictac` |
| **Cierre de todo video** | Un logo sonoro propio, siempre el mismo (así se reconoce sin ver la pantalla) | `firma/jer`, `sfx/campana-iglesia` |

## Lo que falta (próximos lotes)

- **Semana Santa:** cama de reflexión (Viernes) y de victoria (Domingo de Resurrección). Ambiente de multitud.
- **Aniversario de la iglesia:** una versión larga de la firma, orquestada (60–90 s) para el video del año.
- **Variantes de la firma:** larga, corta y solo piano. Primero hay que aprobar `firma/jer`.
- **Camas en 30 s exactos** con final, para stories que no se cortan a la mitad.
- **Pantalla del culto:** loops largos de 2–5 min (prelude, ofrenda, oración) que sirvan de fondo para
  `/jer-pantalla`. Hoy la pantalla no tiene audio, y el sonido del salón lo maneja el equipo de alabanza.
- **Voz:** locución para anuncios con una voz propia de JER (`tools/sonido.sh voz`, con `JER_VOZ_ID` en `.env`). Es una
  decisión de marca que todavía no se ha tomado.

## Cómo se decide si un sonido sirve

Al generarlo, el motor mide su sonoridad (LUFS), el pico y el BPM, y en los loops la costura (el salto de
nivel al repetir). Eso no dice si suena bien. Lo dice el equipo al escucharlo en `escuchar.html`, y pone la
`calidad` (1–5) en la ficha. Un sonido con calidad ≤ 2 se rehace como versión nueva
(`generar … --nueva`): nunca se borra el anterior.
