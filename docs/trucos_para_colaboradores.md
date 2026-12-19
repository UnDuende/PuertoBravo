# Los trucos de Puerto Bravo: guía para colaboradores

*English version: [trucos_for_contributors.md](trucos_for_contributors.md).*

Desde la versión 1.8.2 el juego tiene un sistema de trucos propio, dentro del juego. Nació de dos propuestas de la comunidad: una con decenas de trucos y sistemas dentro del juego, y otra con un programa aparte que cambiaba valores por una conexión local. El sistema recoge lo que traían las dos, con unas reglas que hacen que se pueda mantener, traducir y repartir con seguridad. Esta guía explica cómo está hecho y cómo añadir un truco con una PR pequeña.

## Las reglas

1. **Todo dentro del juego.** Nada de programas aparte, ejecutables, conexiones de red, puertos abiertos ni código que se descargue. El juego se actualiza firmado; un truco que abriera otra puerta no se puede aceptar.
2. **Contenido en JSON, mecánica en código.** El nombre, la ayuda, la categoría, la cantidad y si un truco está disponible van en `data/datos/trucos.json`. El código solo hace lo que el truco hace.
3. **Todo texto con `tr()`.** Nada de textos dobles en español e inglés en el código: el texto se escribe en español con `tr("...")` y se traduce desde los catálogos a todos los idiomas.
4. **Accesible.** Lo que hace un truco se dice por voz y suena; cada opción tiene su ayuda F1; Escape sale; no se añaden teclas nuevas salvo que no haya otra forma, y entonces sin chocar con las que hay (`juego/teclado.py`, `data/docs/teclas_es.html`).
5. **Sin derechos de otros.** Los sonidos se sintetizan en `juego/sintesis.py` o tienen licencia libre (CC0). No se aceptan grabaciones de otros juegos.
6. **Opcional y marcado.** Todo truco va apagado de serie, solo existe con «Permitir trucos» puesto, y la partida que lo usa queda marcada y no gana logros.
7. **No rompe el juego en línea.** En un servidor solo valen los trucos que no dan ventaja ni crean dinero, y solo si su dueño lo permite.

## Cómo está hecho

| Archivo | Qué hace |
|---|---|
| `data/datos/trucos.json` | Secciones `ajustes_trucos` (números y frases), `categorias_trucos`, `trucos` y `armas_trucos` (la mina, el lanzallamas y el extintor). |
| `juego/trucos.py` | La tabla `TIPOS` (qué trucos existen en el código, de qué clase son y hasta dónde pueden valer), la carga de los datos (`configurar`), el mixin `Trucos` de la partida con el estado, la marca, los permisos (`trucos_motivo`), los enganches (`truco_*`) y las acciones al momento (`ACCIONES`). |
| `juego/trucos_mundo.py` | Lo que se mueve solo: recoger, enemigos al contacto, vehículos que embisten, volar, pilotos del GPS, minas, lanzallamas, extintor, fuego que se extiende, helicópteros, guerras que siguen, noticias, mercado, negocios a plazos y la vida de los conocidos. `paso(p, dt)` cada fotograma y `dia(p)` cada medianoche. |
| `juego/menus_trucos.py` | La sección de Opciones, la sección del móvil, las categorías y los pequeños menús (`SUBMENUS`). |
| `editor/esquema_trucos.py` | Cómo se editan los datos de los trucos en el editor de mods. |
| `pruebas/test_182_trucos.py` | Una prueba, al menos, por cada truco. |

El estado va en el jugador, en `Jugador.trucos` (un diccionario): `activos` (los interruptores puestos), `marcada`, `avisado`, `usos` y lo que necesite cada truco (`espiritu`, `bajas`, `minas`, `noticias`, `mercado`...). Siempre con `setdefault` o `get`, para que una partida antigua cargue igual.

### Las tres clases de truco

- **Interruptor** (`"interruptor"`): se queda puesto en la partida. En el juego se pregunta con `self.truco("id")`, que solo da sí si está puesto **y** se permite ahora (opción puesta, servidor, amigos).
- **Acción** (`"accion"`): se hace al momento. Es una función `_a_id(p, t)` en `juego/trucos.py`, registrada en `ACCIONES`, que devuelve la frase que se dice. Si ahora no se puede, lanza `_NoSePuede(tr("motivo"))`: se dice el motivo y la partida no se marca.
- **Menú** (`"menu"`): abre un menú pequeño para elegir. Es una función `_id(p, t)` en `juego/menus_trucos.py`, registrada en `SUBMENUS`. Cuando hace algo, llama a `p.truco_hecho(texto)`, que marca la partida, suena y lo dice.

### Dónde vale cada truco

Cada truco tiene `"donde"`: `"solo"` (solo sin conexión), `"amigos"` (también con amigos, si quien abre la partida lo permite) o `"servidor"` (también en un servidor que lo permita). En `TIPOS` está el máximo de cada truco; los datos, y por tanto los mods, pueden bajarlo pero nunca subirlo. Un truco que crea dinero o da ventaja sobre otros jugadores nunca pasa de `"amigos"`.

## Cómo añadir un truco

Un ejemplo: «Que llueva siempre», un interruptor.

1. **El código lo conoce.** En `juego/trucos.py`, añádelo a `TIPOS`: `"lluvia_siempre": (I, "solo"),` (cambia el mundo de todos: solo sin conexión).
2. **Los datos.** En `data/datos/trucos.json`, en `trucos`, una entrada:
   ```json
   {"id": "lluvia_siempre", "categoria": "mundo", "tipo": "interruptor", "donde": "solo",
    "nombre": "Que llueva siempre", "ayuda": "Mientras esté puesto, llueve en toda la comarca."}
   ```
   Si necesita un número (cuánto da, cada cuánto...), va en la entrada (`"cantidad"`) o en `ajustes_trucos`, con su valor de serie en `AJ` en `trucos.py`, y en `_NUMEROS` de `editor/esquema_trucos.py`.
3. **El enganche.** En el punto concreto del juego donde actúa, una línea con un comentario que diga qué es: por ejemplo, en `trucos_mundo.paso`, `if p.truco("lluvia_siempre"): p.lluvia = True`. No reescribas el combate ni la conducción: busca el sitio exacto (cómo lo hacen `truco_municion` en `combate.py` o `truco_sin_gasto` en `combustible.py`).
4. **Si hay que hacer algo al ponerlo o quitarlo**, va en `_truco_al_poner` o `_truco_al_quitar`.
5. **Sonido.** Si suena algo propio, se sintetiza en `juego/sintesis.py` con su semilla, se registra en `juego/catalogo_sonidos.py` (grupo `trucos`), se sube `VERSION_CACHE` y se genera en todos los packs (`herramientas/crear_packs.py anadir nombre`) y en los packs Genny y Modelado físico.
6. **Traducción.** `herramientas/i18n/extraer.py --idioma en` (y pt, ru, vi, pl, zh) saca los textos nuevos; se traducen en `traduccion/<idioma>/correcciones.json` y se instalan con `herramientas/i18n/fusionar.py --idioma <idioma> --instalar`. Al acabar, 0 sin traducir.
7. **La prueba.** En `pruebas/test_182_trucos.py`: ponlo con `_poner(p, "lluvia_siempre")`, deja pasar unos fotogramas con `robot.frames(...)` y comprueba el efecto. Comprueba también que sin el truco no pasa nada. La prueba `test_los_datos_tienen_cada_truco_con_su_codigo_y_su_categoria` falla si un truco está en el código y no en los datos, o al revés.
8. **El manual.** Una línea en el apartado Trucos de `data/docs/manual_*.html`, en todos los idiomas del juego (español, inglés, vietnamita, portugués, ruso, polaco, chino y alemán).

Para una acción es igual, pero en el paso 3 escribes `_a_lluvia(p, t)` y la añades a `ACCIONES`; para un menú, `_lluvia(p, t)` en `menus_trucos.py` y la añades a `SUBMENUS`.

## Lo que se quedó fuera de las propuestas, y por qué

- **Descargar código desde el juego** (actualizar el código desde un repositorio colaborativo): abre un canal para repartir código fuera del actualizador firmado.
- **El programa aparte con su puerto local**: lo que hacía está dentro, en el móvil.
- **Editar cualquier campo a mano** (un inspector de valores en bruto) y cambiar cualquier opción de configuración: lo primero puede dejar la partida rota y lo segundo ya está en Opciones. En su lugar hay menús concretos (tus estadísticas, tu vehículo, la gente de alrededor) con sus límites.
- **Borrar las partidas guardadas** desde un menú de trucos: no es un truco y borra datos del jugador.
- **La grabación del extintor de otro juego**: el sonido del extintor se sintetiza.
- **Poner el número de día**: muchos sistemas cuentan los días; se puede hacer pasar horas.
- **Teclas nuevas que chocaban con las de siempre** (Espacio al volante es el freno de mano, Mayúsculas Q fija a cualquiera): convertir el vehículo en dinero es una acción del móvil, y las categorías de la Q y de la E se eligen en el móvil.
- **Atracar al agente que te detiene** y **el trabajo de ambulancia con un helicóptero**: tocan a fondo la detención y el trabajo de ambulancia; quedan como ideas para una PR pequeña.

Si quieres proponer un truco nuevo, abre una incidencia o una PR pequeña con un solo truco y su prueba. Gracias por ayudar.
