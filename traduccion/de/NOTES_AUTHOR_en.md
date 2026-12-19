# Notes from the German translation of Puerto Bravo

**Unofficial** German translation, based on Puerto Bravo 1.8.6 (content 1.8.7). The German texts were created with the help of artificial intelligence. Game license: CC BY-NC 4.0, Héctor J. Benítez Corredera (hxebolax).

**Scope:** all 68,134 catalogue texts, the Marisma Negra mod, the HTML manuals and the key list. The release notes (novedades) are still in English.

**What has been tested:** automated checks of placeholders and gender marks, and a start of the game up to the main menu. Only a small part has been played; most texts have not been heard inside the game.

Some points may have changed in newer versions.

## One text with two meanings

The game looks up every translation by the Spanish text. If the same text is used for two things, there can be only one translation.

### `baja`: "low" and "goes down"

- As an option value, for example `respiracion_volumen`, `llevar_confianza`, `joyeria_seguridad` (config) and gang pay (capo).
- As a verb in `vuelo_pantalla` (`Crucero._sucesos`): «El piloto {v} cien metros para dejar paso.»
- As a verb in `menus_extra` (`bolsa`, `cambio_txt`): «{v} un {pct} por ciento desde ayer».
- Effect: German says "niedrig" (low) where it should say that something goes down. English uses "down", which in turn does not fit the option values.
- Suggestion: separate texts for the verb.

### `caballo`: playing card and chess piece

- German uses "Reiter" (the card) for both, although the chess knight is called "Springer". The chess rules in the game announce it that way.
- Suggestion: a separate text for the chess piece.

### `primero`: "first of all" and "first place"

- German has the adverb ("zuerst"). Places two to eight are therefore worded as "in place two" and so on.
- Suggestion: separate texts for the ranking.

## Grammar and placeholders

- Names such as `{nombre}`, `{lugar}`, `{vehiculo}`, `{animal}` or `{lesion}` are inserted in the nominative, often with an article and of unknown gender. German needs other cases, so many sentences were rebuilt with a colon.
- `[masculine|feminine]` always follows the protagonist. There is no such choice for other people, so those sentences were written without pronouns.
- `{el}` becomes "er" or "sie" and therefore only works as a subject.
- Suggestion: let each language state the case or gender of inserted words.

## Online play

- Ranking titles (`Agente ejemplar`, `As del volante` and so on) are also shown for other players. There is no gender choice there, so they were translated neutrally.
- Words like `un barrio` or `una propiedad` are inserted into «{nombre}, con {valor}». German would need the dative there, so a colon is used.
- Chat commands (`/yo`, `/ep`, `/fp`, `/ayuda`, `/jugadores`, `/aviso`, `/expulsar`, `/vetar`, `/invitar`, `/guardar`, `/ficha`, `/ajustes`) are Spanish in every language. Suggestion: allow additional names per language.

## New Calder

- Agent Callery says «usted» in `nc06`, `nv2`, `ns2` and `nk2`, and «tú» in `nc10`, `ncf3` and `ncf4`. The German version follows the original. If this is not intended, it should be made consistent.
- Place and street names are translated into Spanish (`Calle del Hielo`). The German version uses English street names for the American city.

## Errors in the English version

- «falta {v}» means an offence of that severity, not "{v} to go".
- Keywords for typed sentences in `juego/charla`: the code looks for the entry literally inside the sentence, so the English entries containing `|` are never found.
- `Pulsa Intro para atracar{v}.` appears in English as "rob", but it means docking a boat. Also, `{v}` is built from ` en` plus the text of ` a {nombre}` without its first two characters; that only works in languages built like Spanish. German works around it with ` – es geht b` + `is …`.

## Texts that are missing or cannot be translated well

- The English catalogue lacks words the game shows: the bosses' characters (`exigente`, `paciente`, `sec[o|a]`, `campechan[o|a]`, `justo`) and the stain `grasa`. The German version adds them.
- The unit `copa` (field `unidad`) is not translated because the game treats it as an identifier. The German sentence leaves the unit out.
- `Está` and `Están` serve as a name on the radar («Está, 60 metros»). Suggestion: a separate text.
- Names such as a robber or a gang member are inserted without an article. German has to rebuild these sentences with a colon.
- At noon the clock says «de la mañana», in German "12 o'clock in the morning". Suggestion: a separate text for noon.
- Singular and plural are not separated ("In 1 Tagen", "1 Sekunden", that is "in 1 days", "1 seconds").

## Adult content

- In the scene with Vera, «Quieto. Ahora mando yo.» has no gender choice; the version with Adrián has `Quiet[o|a]`. A female protagonist is addressed as male there.
- Texts such as `Le regalas {lower}.` and `Tomar {lower}` insert names in lower case (judging by the placeholder's name; not checked in the game). German capitalises nouns; this is not audible but visible on screen.

## Key list (`teclas_*.html`)

- For the helicopter only the first word appears as a key: `<kbd>Helicóptero</kbd>: y avioneta: ...`, apparently because the generator splits at the first colon or "y". Fixed by hand in German.
- `Control M`, `Control S` and so on appear the same way on the English page as on the Spanish one, not as "Ctrl".

## Server guide (`servidor_*.html`)

- The English page lacks 7 `<code>` elements that the Spanish one has. The German version follows the English structure.

## Mod editor and server

- Some help texts quote values that must be typed by hand (for example `ciudad, campo, costa, montaña`, `madre, padre`, `bebidas`, `calle, deporte, elegante`). The English version translates them, so typing the English word does not have the intended effect. Suggestion: insert them as placeholders or mark them as fixed in the catalogue.
- wxPython only understands menu shortcuts written as "Ctrl" and "Shift". A note for translators (or separating text and shortcut) would stop them from being translated.
- Some editor fields ask for a word «en minúscula» (in lower case). German capitalises nouns, so the German version says "as in the middle of a sentence".

## New in 1.8.9 (countryside, hunting, fishing, partner, bank)

- Pronoun and ending placeholders (`{el}`, `{o}`, `{lo}`, `{pa}`) force a gender form for third persons in German. The German version avoids them by rephrasing without pronouns; `{el}` could not be dropped and sits in the first position of its sentence.
- `aspecto_gente`: German forms depend on case and gender, so the fragments are fixed in dative or accusative.
- Several texts quote option values in quotation marks ("only if you flirt", "with spare ammunition"). Whoever translates the option label must change the description too. Suggestion: insert the values as placeholders.
- Different meanings that need separate German words: `reportaje`, `crónica` and `noticia`; `aviso` (call, warning, notice, alert); `armero` (place and person); `pruebas`; `cuidado`, `cariño` and `confianza` as stand-alone labels.
- `{enf}` has no article. German disease names usually need one.
- `Lleva una baliza … parad[o|a]` uses the protagonist's gender mark but refers to the vehicle.
- `Pasan de lo que llevas encima al banco.` (deposit cap) is hard to read, also in the English version ("They go from what you carry into the bank").
- `Tienes {euros} de gratificación`: "Te dan {euros} de gratificación" is meant.
- In the mod editor the English version translates seasons the user has to type ("spring, summer, autumn or winter"). The German version follows the English; if that does not match the identifiers, the text should stay Spanish.
- `En femenino: una perdiz` and `En masculino: un conejo` are hints about Spanish grammar; they stay Spanish in German.
- The nicknames of the ring fighters (`el Callado de la lonja`, `la Pantera` …) stay Spanish, as do `Manos de Piedra` and `Puño de Ancla`.
