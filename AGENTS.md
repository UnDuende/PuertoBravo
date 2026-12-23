# Cómo se trabaja en Puerto Bravo

Guía para quien programa aquí, persona o agente. Lo que hay en el juego y cómo se juega está en `README.md`; cómo está
hecho por dentro, en `docs/arquitectura.md`; cómo colaborar, en `CONTRIBUTING.md`. Esto es lo que hace falta saber antes de
cambiar nada.

Puerto Bravo es un audiojuego para personas ciegas: todo se oye, se maneja con teclado o mando y funciona con lector de
pantalla. Lo nuevo se dice en voz alta, tiene su sonido, su ayuda con F1 y funciona solo con teclado, para protagonistas
de los dos sexos. El idioma del proyecto (código, comentarios, documentos, commits) es el español.

## Entorno

- Python 3.15, en Windows. `entorno.bat` crea `.venv` con `requirements-dev.txt` (las versiones van fijadas; lo que
  necesita el juego para funcionar está aparte, en `requirements.txt`).
- Jugar desde el código: `jugar.bat`, o `.venv\Scripts\python.exe main.py`. El editor de mods: `editor.bat`.
- Compilar: `compilar.bat` (comprueba antes Python y numpy con `herramientas/comprobar_entorno.py`).
- Los `.bat` esperan una tecla al terminar. Con la variable de entorno `PUERTOBRAVO_SIN_PAUSA=1` no la esperan: úsala
  siempre desde un agente o en integración continua (`set PUERTOBRAVO_SIN_PAUSA=1` en cmd, `$env:PUERTOBRAVO_SIN_PAUSA='1'`
  en PowerShell).
- `PUERTOBRAVO_IDIOMA=es` tiene que estar puesta **antes de importar `juego`** en cualquier programa o prueba que lea
  textos o datos: el idioma se decide al importar, y sin ella sale el de Windows. `pruebas/conftest.py` y las herramientas ya
  la ponen.

## Pruebas

La batería entera tarda unas dos horas. No la pases entera para un cambio pequeño: pasa lo que tocas.

```bat
.venv\Scripts\python.exe herramientas\probar_rapido.py pruebas\test_x.py pruebas\test_y.py   :: lo que tocas, en paralelo
.venv\Scripts\python.exe herramientas\probar_rapido.py -k taller                         :: por nombre
.venv\Scripts\python.exe -m pytest -m unit                                               :: las que no abren el juego
```

- Lo primero, siempre: `pruebas/test_arquitectura.py`, `test_orden_de_partida.py`, `test_importaciones.py`,
  `test_formato.py` y `test_versiones_en_un_sitio.py` (segundos). Son las que pasa GitHub Actions en cada PR, con las
  marcadas `unit` que no son `red` ni `slow` (`.github/workflows/pruebas.yml`).
- `herramientas/probar_rapido.py` es la orden de referencia: reparte entre procesos, da a cada uno su propia carpeta `data`
  (las pruebas nunca escriben en la de verdad), sale con 1 si algo falla (también si un proceso se cae al cerrar) y
  nombra las pruebas que se saltan. `probar.bat` la llama.
- Marcas (las pone `pruebas/conftest.py`): `unit` (no abre el juego), `red` (servidor o jugar con amigos), `slow`
  (más de medio minuto, `pruebas/lentas.txt`).
- Las pruebas manejan el juego como una persona: el fixture `robot` pulsa teclas y pasa fotogramas. Las ayudas comunes
  están en `pruebas/ayudas/` (`partida`, `elegir`, `al_juego`, `datos_de_serie`, y en `ayudas/menus.py` abrir Opciones y
  cambiar una opción). Úsalas en vez de copiarlas.
- Una prueba tiene que poder fallar. Nada de `assert ... or True`, guardias `if hasattr(...)` que se saltan la comprobación
  o mirar el texto del código fuente en lugar de lo que hace (`pruebas/test_pruebas_sin_trampas.py` vigila lo primero).
  Al reparar o escribir una prueba, rompe una vez a propósito lo que prueba y comprueba que falla.
- Si una prueba destapa un fallo de verdad, no se desactiva: se arregla, o se marca con
  `pytest.mark.xfail(strict=True, reason="...")` y se avisa.
- Las cifras que comparten varias pruebas (cuántos sonidos hay...) están en `pruebas/cuentas.py`.

## Normas del código

- **El contenido en los JSON, la lógica en el código.** Números, frases y listas van en `data/datos/*.json`, con su sección
  en `juego/mundo.py` (`SECCIONES_*`) y su formulario en `editor/esquema*.py`; `pruebas/test_esquemas_de_datos.py` pasa el
  comprobador del editor por todos los datos y los mods de serie.
- **Cada mecánica, personalizable**: su opción en Opciones, en su sección, con su ayuda F1 (`juego/menus_opciones.py`).
- **Partida no gana clases base.** Lo nuevo es un subsistema (`juego/subsistemas.py`, en `p.sis.<nombre>`), avisado por
  eventos (`juego/eventos.py`); lo que guarda va en un `Estado` (`j.<nombre>`), no suelto en `Jugador`.
- **El orden de las clases base de `Partida` es comportamiento.** Cuando dos definen el mismo método, gana la primera de la
  lista, y la de detrás solo se ejecuta si aquella llama a `super()`. No cambies el orden ni definas en un mixin un método
  que ya tiene otro sin saber cuál gana: `pruebas/test_orden_de_partida.py` fija el orden y los nombres que se pisan a
  propósito, y explica cómo cambiarlos si hace falta.
- **Tamaños.** Ningún archivo de `juego/` ni de `servidor/` pasa de 2000 líneas; los que ya pasaban (`GRANDES` en
  `pruebas/test_arquitectura.py`) no crecen, y ninguna línea es más larga que la más larga de su carpeta al poner la
  norma. No se suben los topes: para arreglar algo en un archivo grande, saca antes algo a otro módulo
  (`herramientas/partir_modulo.py` lo hace sin cambiar nada de lo que hace el código).
- **Importaciones en la cabecera.** Los módulos hoja (`menus`, `i18n`, `registro`, `rutas`) se importan arriba, nunca
  dentro de una función; nada de `__import__("juego.x")`. Solo se importa dentro de una función lo que de verdad cerraría
  un ciclo. `pruebas/test_importaciones.py` no deja que crezcan.
- **Ayudantes comunes, no copias.** Cómo se dicen los euros: `juego/formato.py` (`euros(n)` dice «1 euro» y «N euros»).
  No escribas otra `euros()` en tu módulo (`pruebas/test_formato.py`).
- **Excepciones.** La regla de cuándo se captura una excepción y qué se hace con ella está en `docs/reglas_de_codigo.md`.
- **Textos y traducción.** Todo lo que oye o ve el jugador va en `tr("...")`, en español, con huecos con nombre. Nunca se
  envuelven en `tr()` las cadenas de un protocolo (los mensajes entre juego y servidor, claves de JSON, identificadores) ni
  las órdenes de Windows (las líneas de un `.bat`): en la 1.7.3 eso dejó sin actualizar a quien jugaba en ruso.
- **Comentarios y nombres que dicen qué y por qué**, no la historia. Nada de «antes hacía...», «ya no...» ni la versión
  en que llegó algo: eso está en git y en las novedades. Al tocar un archivo, limpia los comentarios así que encuentres.
  Un archivo nuevo se llama por lo que hace, no por la versión o la tanda (`foro_183c.py`, `extras2.py` son lo que no hay
  que repetir).
- **Un mundo propio.** Leyes, policía, penas y costumbres son del juego; nada de un país real ni de marcas reales.
- **Datos del jugador fuera del registro**: `registro.privado()` y `registro.ocultar()`.
- **Nombres de personas**: ni en el código, ni en los comentarios, ni en los documentos, ni en los commits se nombra a
  usuarios de GitHub o del foro (los agradecimientos van solo en la sección de colaboradores del README).

## Lo que va igual en dos sitios

- `juego/ed25519.py` y `servidor/firma.py` son el mismo archivo, byte a byte (el servidor se instala solo con su copia).
  Un cambio en uno se copia al otro (`pruebas/test_servidor.py`).
- `juego/cotizacion.py` y `servidor/cotizacion.py`: las cuentas del mercado de casas, negocios, armas y vehículos, iguales
  sin conexión y en el servidor. También byte a byte (`pruebas/test_215_issue171_mercado.py`).
- `VERSION_RED` y `PROTOCOLO_MIN` de `juego/enlinea.py` y de `servidor/nucleo.py`: el protocolo del servidor dedicado
  (`pruebas/test_versiones_en_un_sitio.py`). La `VERSION_RED` de `juego/red.py` es otra cosa: la de jugar con amigos.
- La versión del juego está solo en `juego/__init__.py` (`VERSION`); `herramientas/poner_version.py` la copia a
  `LEEME.txt` y los `README_*.txt` al compilar.

## Lo que se genera (no se edita a mano)

| Archivo | Lo genera |
|---|---|
| `data/sonidos/por_defecto/*.flac` | `juego/sintesis.py` (al arrancar, o `herramientas/generar_datos.py`); se sube `VERSION_CACHE` al cambiarlos |
| cada sonido nuevo, en los packs que no vienen con el juego | **Siempre en los tres**: Genny (`herramientas/pack_genny.py` + genny), Modelado físico (`adjuntos/pack_sintetico_realista/generador/generar.py --faltan`) y Alquimia (`adjuntos/pack_generador_extendido/generar.py <nombres>` con el Python del Generador de Sonidos Extendidos, y luego `comprobar.py` y `ficha_pack.py`). Los cuatro de `data/sonidos`, con `herramientas/crear_packs.py anadir` |
| `data/docs/cambiar_sonidos_*.html`, `teclas_*.html`, las cifras y teclas de `manual_*.html` | `herramientas/generar_datos.py docs` |
| `data/idiomas/<código>/textos.json` | `herramientas/i18n/fusionar.py --idioma <código> --instalar`, desde `traduccion/<código>/` |
| `traduccion/origen.json`, `traduccion/<código>/pendientes/` | `herramientas/i18n/extraer.py` (no lo ejecutes si no te lo piden: reescribe los lotes) |
| los mods de ejemplo de `data/mods` | `herramientas/crear_mods_ejemplo.py` |
| el mundo y la guía del servidor | `herramientas/exportar_mundo_servidor.py`, `herramientas/preparar_carpeta_servidor.py --guia` |
| la versión de `LEEME.txt` y `README_*.txt` | `herramientas/poner_version.py` |
| `pruebas/duraciones.json` (no va en git) | `herramientas/probar_rapido.py`, tras cada pasada |
| `dist/PuertoBravo` | `compilar.bat` |

## Traducir

El flujo está en el README («Traducir el juego»). Las instrucciones para quien traduce, también para un agente:

- textos del juego al inglés: `traduccion/en/INSTRUCCIONES.md`;
- las guías HTML al inglés: `traduccion/en/docs/INSTRUCCIONES_DOCS.md`;
- la ayuda de F1 de cada opción de menú: `traduccion/INSTRUCCIONES_AYUDA_F1.md`;
- la revisión del chino simplificado: `docs/traduccion_zh.md`.

## Al terminar un cambio

- Lo que note el jugador va en las novedades (`data/docs/novedades_es.html`, `_en`, `_zh` y `_vi`) y en el manual, en todos sus
  idiomas; una opción nueva, también en la guía del editor si tiene datos.
- Pasa las pruebas de lo que has tocado y `pruebas/test_arquitectura.py`.
- Nada de publicar, subir ni hacer push sin que lo pidan.
