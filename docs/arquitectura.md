# Cómo está hecho Puerto Bravo por dentro

Para quien va a programar. Las normas de trabajo (pruebas, tamaños, qué se genera) están en `AGENTS.md`; lo que hace el
juego, en `README.md`. Aquí: el mapa de los módulos, el ciclo de vida de los datos, cómo se arma `Partida`, cómo prueban
las pruebas y por dónde pasa una traducción. Al final, los siguientes pasos de la arquitectura (issue 127).

## El mapa de los módulos

Todo el juego está en `juego/` (unos 290 módulos). Por capas, de abajo arriba:

| Capa | Módulos | Qué hacen |
|---|---|---|
| Base, sin nada del juego | `rutas`, `i18n`, `registro`, `formato`, `eventos`, `cifrado`, `ed25519` | dónde está cada carpeta, traducir (`tr`), el registro de sesión, cómo se dicen las cantidades, el bus de eventos, los archivos protegidos, la firma |
| Datos | `mundo`, `ajustes`, `entidades`, `config`, `opciones_dep` | leer `data/datos` y los mods, los mapas y el mundo (`mundo.Mundo`), los números y frases de cada parte (`Ajustes`), el jugador (`Jugador`) y los vehículos, las opciones |
| Sonido y voz | `audio`, `audio_al`, `sintesis`, `sintesis_*`, `catalogo_sonidos`, `packs`, `musica`, `voz`, `voces`, `vozgen`, `lector`, `salidas` | los dos mezcladores (pygame y OpenAL), los sonidos de serie sintetizados, los packs, la música y la radio, la voz del lector de pantalla y las voces grabadas o generadas |
| Reglas de juego | `partida` y sus mixins (`conduccion`, `combate`, `misiones`, `vida`, `honrado`, `golpes`, `justicia`...), y los subsistemas (`loteria`, `presente_pausa`, `ventanillas`, `desarme`, `votar`, `bano`) | lo que pasa en una partida |
| Menús y pantallas | `menus` (las clases `Menu`, `Dialogo`, `Opcion`), `menus_*`, `pantallas`, `vuelo_pantalla` | lo que se elige y lo que se lee |
| Aplicación | `app`, `mando`, `teclado` | el bucle, la pila de pantallas, el teclado y el mando |
| Red | `enlinea`, `menus_enlinea` (servidor dedicado); `red`, `online`, `menus_online` (jugar con amigos); `actualizador`, `actualizacion_cambios` (descargar solo lo que cambia de una versión a otra), `componentes`, `comunidad` | conexiones, actualizaciones y lo que se descarga aparte |

Fuera de `juego/`: `servidor/` (el servidor dedicado, con su núcleo en `nucleo.py`), `panel_servidor/` (su panel),
`editor/` (el editor de mods, con wxPython; los esquemas de cada sección en `esquema*.py`), `herramientas/` (compilar,
generar, traducir, publicar) y `pruebas/`.

Los módulos de la capa base no importan nada del resto del juego en su cabecera, así que cualquiera los puede importar
arriba sin crear un ciclo (`pruebas/test_importaciones.py`). Del resto, muchos se importan unos a otros dentro de las
funciones: ver «Siguientes pasos».

## El ciclo de vida de los datos

1. **Carga.** `App` llama a `mundo.cargar_datos()` al abrirse (`juego/app.py`). Lee cada archivo de `data/datos` (cada uno
   con sus secciones, las tuplas `SECCIONES_*` de `juego/mundo.py`), pone encima los mods activos de `data/mods` por
   identificador, traduce los textos al idioma del juego (`i18n.traducir_datos`) y devuelve un diccionario `d` con todo.
2. **Configuración.** Al final de la carga, `mundo.configurar_modulos(d)` llama a `configurar(d)` de cada parte del juego
   (casi noventa módulos) y `ajustes.configurar_todos(d)` pone al día cada `Ajustes`. Cada `configurar` vacía y vuelve a
   llenar las tablas de su módulo (`justicia.CARGOS`, `combustible.PRECIOS`...): variables globales en MAYÚSCULAS.
3. **Uso.** Las reglas leen esas tablas y los `Ajustes` (`AJ("clave")`, `AJ.entero(...)`) en cada momento. Todas las
   partidas de un mismo proceso comparten las mismas tablas.
4. **Otra carga.** Al activar un mod, cambiar de idioma o mandar el mundo a un servidor, se vuelve a cargar y todo se
   reconfigura. Una carga sin traducir (el mundo en español que se manda a un servidor) deja las tablas en español; por
   eso `mundo.restaurar_configuracion()` las vuelve a poner con los últimos datos del juego.

Para el contenido nuevo: el dato va en `data/datos`, su clave en `SECCIONES_*` y su formulario en `editor/esquema*.py`
(`pruebas/test_esquemas_de_datos.py` lo comprueba).

## Partida: mixins, subsistemas y estados

`Partida` (`juego/partida.py`) hereda de 102 clases (mixins), una por tema, que comparten el mismo `self`. Desde la 1.8.5
no gana más:

- Una mecánica nueva es un **subsistema** (`juego/subsistemas.py`): una clase con `@registrar` que vive en
  `p.sis.<nombre>`; la partida crea uno de cada al empezar y él se apunta a los **eventos** que le interesan
  (`p.eventos`, `juego/eventos.py`).
- Lo que una mecánica guarda del jugador va en un **Estado**, en `j.<nombre>`, que sabe pasarse a la partida guardada y
  leerse de ella (también de las antiguas, con las mismas claves sueltas de siempre).

**El orden de las bases importa.** Cuando dos mixins definen el mismo método, Python usa el del primero de la lista, y
el otro solo se ejecuta si aquel llama a `super()`. `PoliciaGolpes` va la primera a propósito: sus `detener`, `morir`,
`atacar`, `delito`... miran antes lo suyo (un atraco con rehenes, una policía que te rodea) y luego pasan a lo de siempre
de `Combate`, `Calle` o `Atracos`. `pruebas/test_orden_de_partida.py` fija el orden de las bases y la lista de nombres
que se pisan a propósito: un cambio en el orden, o un método nuevo con el nombre de otro, cambia lo que pasa en el juego
sin aviso, y esa prueba lo hace visible.

### Los subsistemas de la 1.8.6 y cómo se hablan (issues 141 y 143 a 148)

Cada uno en su módulo de `juego/`, con su Estado en `j.<nombre>` (`estado_evolucion.py`), sus números y frases en
`evolucion.json` (sección `ajuste_<nombre>`, editable en el editor) y su opción en Opciones:

- `oficios_jugados.py` (`p.sis.oficios`): los oficios honrados, los trabajos turbios (`"turbio"`, desde el móvil con
  `"movil"`) y los de la noche (`"adultos"`), todos con el mismo motor de casos y `efectos`.
- `bajos_fondos.py`, `heridas.py`, `combate_mas.py`: el crimen que no es de un día, las heridas y las armas, rehenes y remates.
- `vehiculos_mas.py`, `negocios_vivos.py`, `pesca_mas.py`, `ciudad_mas.py`: conducir, los negocios, el mar y la ciudad.
- `vida_mas.py`, `mundo_vida.py`, `sonido_mas.py`, `historia_mas.py`, `adultos_ciudad.py`: la vida, el tiempo libre y la
  sociedad, el sonido, la historia y la noche para adultos.
- `vigia.py` y `reglas.py`: los eventos públicos y las reglas del mundo de los datos y los mods (con sucesos en dominó). `sucesos_fases.py` (lo que dura varios días) y
  `acciones_lugar.py` (opciones en el menú de un sitio desde los datos) usan sus mismas condiciones y efectos.
- `cruces.py`: los cruces entre sistemas. No es un subsistema: son funciones pequeñas que leen uno y devuelven lo que otro
  necesita (el tiempo para los vuelos, las heridas para el trabajo, los antecedentes para el banco...), con la opción
  `cruces`. Un cruce nuevo va ahí, y el sistema que decide lo llama.

Se enganchan al resto con una línea donde el resto decide: `clientela.factor` multiplica por `negocios_vivos.factor`, que
junta la ciudad, la catástrofe, la noche para adultos y los cruces; `combate.atacar` y `danar_jugador` llaman a
`p.sis.heridas` y `p.sis.combate_mas`; `conduccion` a `p.sis.vehiculos_mas`; `mente.mv_al_sonar` a `p.sis.sonido_mas`;
y los menús de los sitios pasan por `oficios_jugados.con_lugar`, que reúne las opciones de cada subsistema. En línea, la
comunidad de un servidor es `servidor/comunidad.py` (un mixin más del servidor) y `juego/comunidad_red.py`. Los encargos entre jugadores con la
paga en depósito (1.8.9) son `servidor/encargos.py` y `juego/encargos_red.py` (`p.sis.encargos_red`); ahí está también el pago
que se cobra una sola vez aunque se corte la conexión: cada uno lleva su número y espera a que un personaje guardado lo traiga.

## Las pruebas y el robot

Las pruebas (`pruebas/`, con pytest) manejan el juego como una persona:

- el fixture `app` (en `pruebas/conftest.py`) abre el juego entero con `App(pruebas=True)`, sin red, con sonido y vídeo
  de mentira (`SDL_*DRIVER=dummy`);
- el fixture `robot` envuelve esa `App` en un `Robot`: `robot.tecla(pygame.K_RETURN)` inyecta una tecla,
  `robot.frames(n)` pasa fotogramas, `robot.nueva_partida()` entra en una partida por el menú, `robot.dicho()` devuelve lo
  último que ha dicho la voz;
- cada proceso de pruebas tiene su propia carpeta `data` (`pruebas/datos_por_proceso.py`), y cada prueba deja el proceso
  como lo encontró: el azar, `sys.path` y todos los `Ajustes` (fixture automático de `conftest.py`,
  `pruebas/ayudas/aislar.py`);
- las ayudas comunes (una partida tranquila, elegir en un menú, abrir Opciones y cambiar una opción) están en
  `pruebas/ayudas/`.

Como cada prueba abre el juego entero, la batería tarda unas dos horas en un proceso; `herramientas/probar_rapido.py` la
reparte. Las que no abren el juego llevan la marca `unit` y tardan segundos.

## Por dónde pasa una traducción

El español es el idioma de origen: lo que está en el código y en `data/datos` es la fuente. Todo lo demás se genera:

| Paso | Fuente | Sale | Herramienta |
|---|---|---|---|
| 1. Sacar los textos | `tr("...")` del código, `data/datos`, los mods de serie | `traduccion/origen.json` y los lotes en `traduccion/<código>/pendientes/` | `herramientas/i18n/extraer.py --idioma <código>` |
| 2. Traducir | los lotes pendientes | `traduccion/<código>/hechos/*.json`; lo corregido a mano, en `traduccion/<código>/correcciones.json`, que manda | a mano o con un agente (`traduccion/en/INSTRUCCIONES.md`) |
| 3. Comprobar e instalar | `hechos` y `correcciones.json` | `data/idiomas/<código>/textos.json` (lo que falla, a `revisar.json`) | `herramientas/i18n/fusionar.py --idioma <código> --instalar` |
| 4. Las guías | `data/docs/*_es.html`, partidas en trozos | `data/docs/*_<código>.html` | `traduccion/en/docs/INSTRUCCIONES_DOCS.md` y `herramientas/i18n/juntar_docs.py` |

`data/idiomas/<código>/palabras.json` (plurales, la hora, los nombres) y `mando_teclas.json` se escriben a mano. Al
jugar, `i18n.tr()` busca la frase española en el catálogo; los datos se traducen al cargarlos. Nunca se traducen las
cadenas de un protocolo ni las órdenes de un `.bat`.

## Siguientes pasos (issue 127)

Lo que queda por hacer para que un cambio en un sitio no rompa otro sin aviso. Cada paso empieza por una prueba que no
deja empeorar las cosas; las de E1, E2, E4 y E7 ya están.

- **E3. Las tablas en MAYÚSCULAS son estado global.** Lo dicho en «El ciclo de vida de los datos»: casi noventa módulos
  tienen un `configurar(d)` que vacía y rellena tablas del módulo (algunos con `global`, y `partida.py` escribe en
  `gente.EPOCA` desde fuera), y todas las partidas del proceso las comparten (las pruebas de varios jugadores abren ocho
  o diez en un proceso). El paso siguiente: el código nuevo no añade tablas así; guarda lo cargado en un objeto que
  recibe la partida (por ejemplo, el subsistema lo recibe al crearse), y las tablas viejas se pasan a ese objeto al tocar
  su módulo.
- **E5. Funciones muy largas, y reglas atadas al teclado, al sonido y al azar.** `opciones()` de
  `juego/menus_opciones.py` tiene más de 1700 líneas, `sintesis.generar` unas mil, `vida_social` y `mundo.cargar_datos`
  más de cuatrocientas. Hay mixins de reglas que leen `pygame.K_*` directamente, y unas mil llamadas usan el `random`
  global. Por eso no se puede probar una regla sin abrir el juego entero. Los pasos: partir `opciones()` por secciones;
  que los subsistemas nuevos reciban su generador de azar y su salida de voz y sonido como parámetros; y una forma de
  crear una `Partida` sin `App`.
- **E1, sigue.** Pasar unos pocos mixins a subsistemas en cada versión, empezando por los que nadie más llama.
- **E2, sigue.** Subir a la cabecera las importaciones que no cierran un ciclo, quitar los `__import__` y, después, reglas
  de capas (los datos no importan menús; los menús no importan `app`). Bajar los topes de `pruebas/test_importaciones.py`
  a la vez.
- **E4, sigue.** Pasar a `juego/formato.py` las demás copias de `euros` (`COPIAS_EUROS` en `pruebas/test_formato.py`) y,
  después, `_num`, `_lista`, `_pl` y los tres analizadores de versiones.
- **E6, sigue.** Cambiar el nombre de los archivos que dicen su historia y no su tema (`foro_183c.py`, `extras2.py`,
  `editor/esquema_foro_183.py`, `online.py` junto a `enlinea.py`) y limpiar los comentarios con versiones al tocar cada
  archivo.
- **D5b (issue 125).** Renombrar los archivos de prueba por lo que prueban (`test_172.py`, `test_171_tanda5.py`...), con
  `git mv`, ahora que las ayudas comunes están en `pruebas/ayudas/`.
