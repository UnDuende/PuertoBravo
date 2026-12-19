# Notas de la traducción alemana de Puerto Bravo

Traducción **no oficial** al alemán, hecha a partir de Puerto Bravo 1.8.6 (contenido 1.8.7). Los textos alemanes se han creado con ayuda de inteligencia artificial. Licencia del juego: CC BY-NC 4.0, Héctor J. Benítez Corredera (hxebolax).

**Alcance:** los 68.134 textos del catálogo, el mod Marisma Negra, los manuales HTML y la lista de teclas. Las novedades siguen en inglés.

**Qué está probado:** comprobaciones automáticas de marcadores y géneros, y arranque del juego hasta el menú principal. Solo se ha jugado una parte pequeña; la mayoría de los textos no se han oído dentro del juego.

Algunos puntos pueden haber cambiado en versiones más nuevas.

## Un mismo texto con dos significados

El juego busca cada traducción por el texto en español. Si el mismo texto sirve para dos cosas, solo puede haber una traducción.

### `baja`: «de nivel bajo» y «desciende»

- Como valor de opción, por ejemplo `respiracion_volumen`, `llevar_confianza`, `joyeria_seguridad` (config) y la paga de la banda (capo).
- Como verbo en `vuelo_pantalla` (`Crucero._sucesos`): «El piloto {v} cien metros para dejar paso.»
- Como verbo en `menus_extra` (`bolsa`, `cambio_txt`): «{v} un {pct} por ciento desde ayer».
- Efecto: en alemán se oye «niedrig» (nivel bajo) también donde debería decir que algo desciende. El inglés usa «down», que a su vez no encaja en los valores de opción.
- Propuesta: textos propios para el verbo.

### `caballo`: naipe y pieza de ajedrez

- En alemán es «Reiter» en los dos casos, aunque en ajedrez la pieza se llama «Springer». Las reglas de ajedrez del juego lo anuncian así.
- Propuesta: un texto propio para la pieza de ajedrez.

### `primero`: «en primer lugar» y «el primero de la clasificación»

- En alemán está como adverbio («zuerst»). Los puestos del segundo al octavo se han resuelto como «en el puesto dos», etc.
- Propuesta: textos propios para la clasificación.

## Gramática y marcadores

- Nombres como `{nombre}`, `{lugar}`, `{vehiculo}`, `{animal}` o `{lesion}` se insertan en nominativo, a menudo con artículo y sin saber su género. El alemán necesita otros casos, así que muchas frases se han rehecho con dos puntos.
- `[masculino|femenino]` sigue siempre al protagonista. Para otras personas no hay elección de género, así que esas frases se han escrito sin pronombres.
- `{el}` se convierte en «er» o «sie» y por eso solo sirve como sujeto.
- Propuesta: permitir que cada idioma indique el caso o el género de las palabras insertadas.

## Juego en línea

- Los títulos de las clasificaciones (`Agente ejemplar`, `As del volante`, etc.) también se ven en otros jugadores. Ahí no hay elección por género, así que se han traducido de forma neutra.
- Palabras como `un barrio` o `una propiedad` se insertan en «{nombre}, con {valor}». El alemán necesitaría ahí el dativo, por eso se usa dos puntos.
- Los comandos del chat (`/yo`, `/ep`, `/fp`, `/ayuda`, `/jugadores`, `/aviso`, `/expulsar`, `/vetar`, `/invitar`, `/guardar`, `/ficha`, `/ajustes`) están en español en todos los idiomas. Propuesta: admitir nombres adicionales por idioma.

## New Calder

- La agente Callery trata de «usted» en `nc06`, `nv2`, `ns2` y `nk2`, y de «tú» en `nc10`, `ncf3` y `ncf4`. La versión alemana sigue el original. Si no es intencionado, convendría unificarlo.
- Los nombres de lugares y calles están traducidos al español (`Calle del Hielo`). La versión alemana usa nombres de calles en inglés para la ciudad estadounidense.

## Errores en la versión inglesa

- «falta {v}» es una infracción de esa gravedad, no «faltan {v}» («{v} to go»).
- Palabras clave de las frases escritas en `juego/charla`: el código busca la entrada literal dentro de la frase. Por eso las entradas inglesas con `|` nunca se encuentran.
- `Pulsa Intro para atracar{v}.` aparece en inglés como «rob», pero se trata de atracar un barco. Además, `{v}` se forma con ` en` más el texto de ` a {nombre}` sin sus dos primeros caracteres; eso solo funciona en idiomas construidos como el español. En alemán se ha resuelto con ` – es geht b` + `is …`.

## Textos que faltan o que no se pueden traducir bien

- El catálogo inglés no incluye palabras que el juego muestra: los caracteres de los jefes (`exigente`, `paciente`, `sec[o|a]`, `campechan[o|a]`, `justo`) y la mancha `grasa`. La versión alemana los añade.
- La unidad `copa` (campo `unidad`) no se traduce porque el juego la trata como un identificador. La frase alemana omite la unidad.
- `Está` y `Están` hacen de nombre en el radar («Está, 60 metros»). Propuesta: un texto propio.
- Nombres como los de un ladrón o un miembro de banda se insertan sin artículo. En alemán hay que rehacer la frase con dos puntos.
- A mediodía el reloj dice «de la mañana», en alemán «12 Uhr morgens». Propuesta: un texto propio para el mediodía.
- No se distingue singular y plural («In 1 Tagen», «1 Sekunden», es decir, «en 1 días», «1 segundos»).

## Contenido para adultos

- En la escena con Vera, «Quieto. Ahora mando yo.» no tiene elección de género; la versión con Adrián tiene `Quiet[o|a]`. A una protagonista se le habla ahí en masculino.
- Textos como `Le regalas {lower}.` y `Tomar {lower}` insertan el nombre en minúscula (según el nombre del marcador; no comprobado en el juego). En alemán los sustantivos van en mayúscula; al oírlo no se nota, en pantalla sí.

## Lista de teclas (`teclas_*.html`)

- En el helicóptero solo la primera palabra aparece como tecla: `<kbd>Helicóptero</kbd>: y avioneta: ...`, al parecer porque el generador corta en los primeros dos puntos o en la «y». En alemán se ha corregido a mano.
- `Control M`, `Control S`, etc. aparecen igual en la página inglesa que en la española, no como «Ctrl».

## Guía del servidor (`servidor_*.html`)

- A la página inglesa le faltan 7 elementos `<code>` que la española sí tiene. La versión alemana sigue la estructura de la inglesa.

## Editor de mods y servidor

- Algunos textos de ayuda citan valores que hay que escribir a mano (por ejemplo `ciudad, campo, costa, montaña`, `madre, padre`, `bebidas`, `calle, deporte, elegante`). La versión inglesa los traduce, y quien los escriba en inglés no obtiene el efecto esperado. Propuesta: insertarlos como marcadores o señalarlos en el catálogo como invariables.
- wxPython solo entiende los atajos de menú como «Ctrl» y «Shift». Una nota para traductores (o separar el texto del atajo) evitaría que se traduzcan.
- Algunos campos del editor piden una palabra «en minúscula». En alemán los sustantivos van en mayúscula, así que la versión alemana dice «como en mitad de una frase».

## Novedades de la 1.8.9 (campo, caza, pesca, pareja, banco)

- Los marcadores de pronombre y terminación (`{el}`, `{o}`, `{lo}`, `{pa}`) obligan en alemán a una forma de género para la tercera persona. La versión alemana los evita reformulando sin pronombres; `{el}` no se pudo omitir y va en la primera posición de la frase.
- `aspecto_gente`: en alemán la forma depende del caso y del género; los fragmentos van fijados en dativo o acusativo.
- Varios textos citan valores de opciones entre comillas («solo si ligas», «con munición de reserva»). Quien traduzca la etiqueta de la opción debe cambiar también la descripción. Propuesta: insertar los valores como marcadores.
- Significados distintos que en alemán necesitan palabras separadas: `reportaje`, `crónica` y `noticia`; `aviso` (llamada, amonestación, noticia, alerta); `armero` (lugar y persona); `pruebas`; `cuidado`, `cariño` y `confianza` como etiquetas sueltas.
- `{enf}` va sin artículo. Los nombres alemanes de enfermedades suelen necesitarlo.
- `Lleva una baliza … parad[o|a]` usa la marca de género del protagonista, pero se refiere al vehículo.
- `Pasan de lo que llevas encima al banco.` (tope al ingresar) es difícil de interpretar, también en la versión inglesa.
- `Tienes {euros} de gratificación`: se quiere decir «Te dan {euros} de gratificación».
- En el editor de mods: la versión inglesa traduce las estaciones que se escriben a mano («spring, summer, autumn or winter»). La alemana sigue al inglés; si no coincide con los identificadores, el texto debería quedar en español.
- `En femenino: una perdiz` y `En masculino: un conejo` son ayudas de gramática española; quedan en español en alemán.
- Los apodos de los púgiles del ring (`el Callado de la lonja`, `la Pantera`…) quedan en español, igual que `Manos de Piedra` y `Puño de Ancla`.
