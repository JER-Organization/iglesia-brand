# Capacitación del lunes 7 de diciembre: práctica en vivo

Somos 3 personas y una sola cuenta de Claude. Una persona **pilotea** Claude en la computadora; la pantalla se
proyecta o se comparte para que todos vean. Las otras dos **dictan, deciden y actúan**. En cada ejercicio se
rota quién pilotea.

> La computadora tiene que ser la que ya tiene todo instalado (el repo, las herramientas de video y las
> conexiones a Drive). La cuenta Pro tiene límite de uso: los ejercicios son cortos a propósito.

## Ejercicio 1: planificar lo que falta de diciembre (30–40 min)

- **Qué:** completar diciembre desde el 8 con lo que falta: las series de la semana (Prédica en 60 s, Domingo en
  60 s, Anuncios JER, La pregunta, Café con los pastores) y la semana de Navidad y fin de año.
- **Cómo:**
  1. `/jer-plan` «revisa diciembre contra nuestras series y dime qué falta».
  2. El equipo decide en voz alta qué entra, quién lo graba y cuándo. Claude no rellena nada que no se apruebe.
  3. `/jer-publicar` «actualiza la hoja» y se abre la hoja «JER · Plan de contenido» en Drive para verlo.
- **Resultado:** la hoja con diciembre completo, cada pieza con su fecha y quién la hace. Lo que falte confirmar
  (horarios del 24 y el 31, temas de las prédicas) queda marcado `[POR CONFIRMAR]`.
- Para comparar al final: `ejercicio-diciembre-referencia.md` (lo que propuso Claude antes de la capacitación).

## Ejercicio 2: un short grabado y editado en vivo (40–50 min)

### Guion: «¿A quién vas a invitar?»

| | |
|---|---|
| Formato | Dúo de humor, reel vertical 9:16, 20–25 s |
| Elenco | **A**, la entusiasta · **B**, distraída con el celular (las dos personas que no pilotean) |
| Graba | Quien pilotea, con el celular **en vertical** (apoyado en algo firme o en trípode) |
| Lugar y utilería | Una pared limpia de la sala, buena luz de frente. Un celular |
| Kit de edición | `comedia` |
| Consentimiento | Las dos personas que salen dicen que sí antes de grabar |

**La idea:** A anuncia la campaña con mucha emoción; B, sin levantar la vista, responde con el remate.

**Gancho en pantalla (primer segundo):** «¿A quién vas a invitar esta Navidad?»

| Plano | Encuadre | Quién | Línea o acción | Tomas |
|---|---|---|---|---|
| 1 | Medio, las dos | A emocionada, B mirando su celular | A: «¡Esta Navidad vivimos *Una Navidad más*!» · B: «Ajá…» (sin mirar) | 2 |
| 2 | Cerrado a A | A | «¿Y tú… a quién vas a invitar el domingo?» | 2 |
| 3 | Cerrado a B (la reacción) | B | Levanta la vista, pausa de 1 s, mira el celular, sonríe: «…a todos mis contactos.» y gira la pantalla hacia la cámara | 3: seca, exagerada, mínima |
| 4 | Medio, las dos a cámara | A y B | Juntas: «Trae a alguien esta Navidad. Te esperamos en JER.» | 2 |

- En cada toma: **2 segundos de silencio antes y después** (para tener de dónde cortar).
- Sin horas ni fechas habladas: los horarios de Navidad todavía no están confirmados.
- Sonido (lo pone la edición): `sfx/redoble` en la pausa de B → `sfx/ta-da` en «a todos»; música
  `musica/alegre-divertido` que baja en el remate.

### En Claude (quien pilotea)

1. Pasar las tomas del celular a la computadora (cable, Quick Share o la carpeta «JER/Grabaciones» de Drive).
2. `/jer-clips` «Grabamos estas tomas en la capacitación, están en <carpeta>. Es un reel de humor con el guion
   de `docs/capacitacion/practica-en-vivo.md`: arma el short».
   Claude escucha las tomas, elige la mejor de cada plano y propone el orden.
3. Revisar juntos la propuesta: qué toma ganó y dónde cae el chiste.
4. `/jer-short` «móntalo». Sale el reel con subtítulos, sonidos y el cierre de JER.
5. Verlo en la pantalla y pedir un cambio con palabras («el remate más rápido», «sin la música») → versión 2.

**Resultado:** un reel terminado en menos de una hora, desde el celular hasta el video final, guardado en la
computadora y en «JER/Videos». **No se publica** salvo que el equipo lo apruebe: es una práctica.
