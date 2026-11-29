# Humor para el contenido de JER — criterio

Lo lee `/jer-guion` antes de escribir. Marcas como en `jer-edicion/references/oficio.md`: **[oficio]** práctica
habitual de escritura y edición de comedia, sin una fuente única (validar con piezas propias); **[JER]** aprendido
de una pieza nuestra. Una regla que se confirma (o se cae) con las métricas de JER se actualiza aquí con el ejemplo.

## Para qué el humor en JER

«Cercana, con movimiento, sin solemnidad acartonada» (BRAND §1). El humor dice «aquí hay gente como tú» antes de
decir nada más: abre la puerta a quien no va a una iglesia. No reemplaza el mensaje; lo hace llegar.

## Formatos que sirven

| Formato | Mecánica | Duración | Ejemplo para JER |
|---|---|---|---|
| **Cosas que pasan en la iglesia** | Observación reconocible + exageración | 15–30 s | El que guarda 6 asientos con una sola Biblia |
| **POV** | La cámara es el espectador; el elenco le habla | 10–25 s | «POV: es tu primer domingo en JER y todos te saludan» |
| **Sketch en 3 tiempos** | Planteo → escalada → giro | 20–35 s | Llegar tarde: entrar agachada → tropezar con todo → el pastor la saluda por el micrófono |
| **Expectativa vs. realidad** | Dos planos que contrastan, mismo encuadre | 10–20 s | «Cómo creo que canto en la alabanza / cómo canto» |
| **Tipos de…** | Una fila de personajes, uno por plano, el último rompe el patrón (regla de 3) | 20–40 s | Tipos de personas en la cena de Navidad de la iglesia |
| **Dúo** | Dos personajes opuestos (la ordenada y la caótica) | 15–30 s | Rosita y Roxana preparan el anuncio del culto |
| **Pregunta rápida** | Una pregunta, respuestas cortas, la mejor al final | 20–45 s | «¿Qué es lo primero que haces el domingo?» (consentimiento de cada persona en cuadro) |
| **Tendencia adaptada** | El formato o audio de moda con una situación de JER | lo que dure | La busca `/jer-guion ideas` (WebSearch) o la manda el equipo con el enlace |

## La mecánica del chiste [oficio]

1. **Especificidad.** «Llegar tarde» no es gracioso; «llegar tarde con el café en la mano justo cuando dicen
   "pongámonos de pie"» sí. Detalles reales de JER (el salón, la canción, el anuncio de siempre) valen más.
2. **Regla de 3.** Dos cosas establecen el patrón, la tercera lo rompe. El remate es la tercera.
3. **La palabra que hace reír, al final** de la frase. Nada después.
4. **Reacción > acción.** Lo gracioso suele estar en la cara de quien mira. Siempre grabar la reacción aparte.
5. **Pausa antes del remate** (0,4–0,8 s). **Corte en seco después** (≤ 0,5 s) o sostener la reacción ~1 s; nunca las dos.
6. **Callback.** Algo del principio vuelve al final (el café, la Biblia que guardaba asientos).
7. **Subestimar.** El personaje no sabe que es gracioso; actuarlo serio hace reír más que actuarlo «chistoso».
8. **El giro hacia el mensaje es corto** y sincero, sin bajar el tono de golpe: «Llegues como llegues, aquí hay
   lugar para ti.»

## Edición del humor (cómo se pide en el guion)

| Recurso | Cuándo | Cómo se pide hoy |
|---|---|---|
| Corte en seco | Después del remate; entre beats | Kit `comedia` (transición `corte`) |
| Punch-in a la reacción | La cara que «responde» al chiste | `plano: cerrado`, `camara: fijo` (punch 1,18 en `comedia`) |
| Efecto en la palabra | Remate (`boing`), «a ver, retrocedamos» (`disco-raya`), revelación (`redoble` → `ta-da`), espera (`reloj-tictac`) | `sonidos: [{seg, en, id}]` anclado a la toma. Uno por beat como máximo; nunca bajo una línea importante |
| Rótulo de personaje | Presentar a alguien con ironía («Rosita · 3 años llegando tarde») | `rotulos` |
| Frase grande | El pensamiento del personaje, el dato absurdo | `enfasis_grande` (con subtítulos `revelado`) |
| Risas grabadas | Casi nunca: se sienten baratas. Solo como ironía explícita | `sfx/risas` |
| Congelar imagen + texto («yo, en ese momento») | Clásico del humor en redes | **Todavía no existe en el motor** → `/jer-edicion componente` |
| Rampa de velocidad / zoom dramático | Revelación exagerada | **Todavía no existe** → `/jer-edicion` |

Música: `musica/alegre-divertido` (su ficha: nunca en temas serios). En el remate, la cama se va o baja: el silencio
también es un efecto.

## Límites (no se negocian)

- **Nunca de una persona real identificable** sin que haya visto el guion y diga que sí (y se ría primero).
- **Nunca de otra iglesia, denominación o religión**, ni de quien no cree.
- **Nunca de lo sagrado:** la oración, la Santa Cena, el bautismo, la Biblia, Dios. Sí de nosotros: nuestras
  costumbres, nuestras prisas, nuestras manías de domingo.
- **Nunca estereotipos:** edad, cuerpo, acento, región, género, discapacidad, plata.
- **Niños:** no como protagonistas del chiste ni del llamado (oficio §8).
- **Nada de Papá Noel** en Navidad (BRAND §9), ni siquiera en broma.
- Test final: ¿lo compartiría el pastor? ¿lo vería una abuela de la iglesia sin incomodarse? ¿un visitante se
  sentiría bienvenido o señalado?
