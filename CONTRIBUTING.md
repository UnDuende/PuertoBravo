# Cómo colaborar con Puerto Bravo

## Sobre las peticiones y el uso de la IA

Puerto Bravo es gratuito, de código abierto y colaborativo. Pedir y proponer está muy bien, y hasta ahora he atendido todo lo que ha llegado. Pero cada propuesta grande supone estudiar el código, programarla, probarla, traducirla a seis idiomas y documentarla, y gran parte de ese trabajo se hace con IA, que tiene un coste. Hasta ahora ese coste lo he puesto yo solo.

Últimamente llegan muchas propuestas escritas con IA a partir del código del juego, a un ritmo que no se puede seguir. Si alguien usa la IA para estudiar el código y redactar una propuesta, lo justo es que use esa misma IA para hacer el cambio y mandarlo como PR. Si no, yo tengo que poner los míos, y los necesito también para otros proyectos. Por eso, desde ahora, el tiempo y los recursos que dedico a Puerto Bravo serán menos.

Desde ahora:

- Las peticiones que se vea que están hechas con IA y no vienen con código no se atenderán.
- Las PR se revisan con gusto: cuanto más pequeñas y probadas, mejor. En `docs/` y `AGENTS.md` están las normas del código.
- Los avisos de fallos de quienes juegan, con su informe, se siguen atendiendo como siempre.
- Si no puedes aportar código, una donación al proyecto también ayuda: https://www.paypal.com/paypalme/hjbcdonaciones

Gracias por entenderlo y por jugar.

## About requests and the use of AI

Puerto Bravo is free, open-source and collaborative. Asking and proposing is great, and until now I have handled everything that has come in. But every big proposal means studying the code, programming it, testing it, translating it into six languages and documenting it, and much of that work is done with AI, which has a cost. Until now I have covered that cost alone.

Lately many proposals written with AI from the game's code have been arriving, at a pace that can't be kept up with. If someone uses AI to study the code and draft a proposal, it's only fair that they use the same AI to make the change and send it as a pull request. Otherwise I have to spend my own, and I also need them for other projects. That's why, from now on, the time and resources I put into Puerto Bravo will be smaller.

From now on:

- Requests that appear to be AI-generated and don't come with code won't be handled.
- Pull requests are gladly reviewed: the smaller and better tested, the better. The code rules are in `docs/` and `AGENTS.md`.
- Bug reports from players, with their report file, are still handled as always.
- If you can't contribute code, a donation to the project also helps: https://www.paypal.com/paypalme/hjbcdonaciones

Thank you for understanding, and for playing.

Gracias por querer ayudar. No hace falta saber programar: lo que más falta hace ahora mismo es sonido.

## Sonidos: la ayuda más valiosa

Los sonidos del juego son muy mejorables, y es lo que más se nota en un juego que solo se oye. Puedes ayudar de tres maneras:

- Un sonido suelto: sustituye el archivo en `data\sonidos\por_defecto` y cuéntanos cuál has cambiado.
- Un pack completo o parcial: una carpeta dentro de `data\sonidos` con los sonidos que quieras cambiar. Los que no pongas suenan con los de serie.
- Decirnos qué sonidos molestan, confunden o no se distinguen.

La guía `data\docs\cambiar_sonidos_es.html` (en inglés, `cambiar_sonidos_en.html`) describe los 816 sonidos uno por uno, por grupos, y explica cómo se prepara cada tipo y cómo se arma un pack con su `pack.json`. Dos cosas importantes:

- Los efectos se pasan a mono, porque es el juego quien los coloca alrededor del jugador. Los ambientes (`amb_...`) y la lluvia se quedan en estéreo.
- Solo podemos incluir sonidos que se puedan repartir libremente: grabados por ti, de dominio público o con licencia CC0. Dinos de dónde sale cada uno.

## Voces

Cualquier misión puede sonar con voces grabadas. El editor de mods escribe el guion con Control G: cada frase, quién la dice y el nombre que debe tener su archivo. Graba con tu voz o con voces sintéticas que tengas permiso para usar. No se aceptan voces clonadas de personas reales ni sacadas de otros juegos o películas.

## Mods

Con `EditorMods.exe` se crean lugares, misiones, vehículos, armas y localidades enteras sin programar. Tiene que ser contenido original: no se aceptan mods que copien mapas, personajes, nombres o misiones de otros juegos.

## Avisar de un fallo

Abre una incidencia y adjunta la carpeta de la sesión en la que falló, comprimida. Está en `data\logs`, una por sesión, y no contiene datos personales. Si notas algo raro jugando, pulsa F12 para dejar una marca en el registro.

## Código

- Python 3.15. `entorno.bat` crea el entorno con `requirements-dev.txt` y `probar.bat` (o `python herramientas/probar_rapido.py`) pasa las pruebas, que deben seguir pasando todas. Con la variable `PUERTOBRAVO_SIN_PAUSA=1`, los `.bat` no esperan una tecla al terminar.
- `AGENTS.md` resume cómo se trabaja aquí (las pruebas rápidas, lo que se genera, las normas); `docs/arquitectura.md` explica cómo está hecho el juego por dentro.
- La accesibilidad es el requisito: todo lo nuevo se dice en voz alta, tiene su sonido y funciona solo con teclado.
- Todo lo que cambie para el jugador se anota en las novedades (`data\docs\novedades_es.html` y `novedades_en.html` y `novedades_zh.html`) y en el manual, en todos sus idiomas.
- Todo texto que se dice o se ve pasa por `tr()` y se traduce a todos los idiomas del juego; el README explica cómo (`herramientas/i18n/extraer.py`, `correcciones.json` y `fusionar.py`). El contenido (números, frases, listas) va en los JSON de `data/datos`, editable con el editor de mods; las mecánicas, en el código.
- El juego tiene protagonistas hombres y mujeres: lo que añadas tiene que valer igual para los dos (textos con las marcas `[o|a]`, servicios, personajes y escenas).
- Lo que maneje datos del jugador no debe llegar al registro: usa `registro.privado()` o `registro.ocultar()`.
- Cada opción nueva va en su sección de Opciones con su ayuda F1. Si solo tiene efecto según otra opción, ponle `depende=` (por ejemplo `si_no("policia_guia", ..., depende="oficio_policia")`, o `depende=D("aguante_correr", cuando=lambda c: c["aguante_correr"] != "sin")`): no se verá mientras no sirva, y la ayuda de las dos lo dirá sola. Si cambia las reglas del juego, añádela también a `FOTO` en `juego/opciones_dep.py`. Lo explica el README, en «Opciones que dependen de otra».
- El README explica la estructura, la compilación y la publicación.

## Arquitectura: la norma desde la 1.8.5

El juego ha crecido deprisa y `Partida` hereda de 102 clases que comparten el mismo `self`. Para que cada mecánica nueva no cueste más que la anterior, desde la 1.8.5 se sigue esta norma, que comprueba `pruebas/test_arquitectura.py`:

1. **Ninguna mecánica nueva se añade como otra clase base de `Partida`.** Cada una es un subsistema: una clase con su código y unos pocos métodos públicos, que hereda de `Subsistema` y se apunta con `@registrar` (en `juego/subsistemas.py`). La partida crea uno de cada en `p.sis.<nombre>`. Para hablar con otro, se le llama por `p.sis.<nombre>`.
2. **Las mecánicas se avisan por eventos, sin llamarse directamente.** Cada partida tiene su bus en `p.eventos` (`juego/eventos.py`): `p.eventos.escuchar("dia_nuevo", funcion)` y `p.eventos.emitir("dia_nuevo", dia=...)`. Cada evento que se emita se explica en la cabecera de `eventos.py`, con lo que lleva.
3. **Lo que una mecánica guarda del jugador no se añade suelto a `Jugador`.** Va en un `Estado` (también en `subsistemas.py`), en `j.<nombre>`. El estado dice sus campos con la clave que tienen en la partida guardada, y `Jugador.a_dict()` y `de_dict()` lo guardan y lo leen solos. En el archivo van sueltas, como antes, así que las partidas y los personajes de los servidores se leen igual con cualquier versión.
4. **Ningún archivo de `juego/` ni de `servidor/` pasa de 2000 líneas**, y los que ya pasaban no crecen; tampoco las líneas pasan de la más larga que había. Para partir uno sin cambiar nada de lo que hace está `herramientas/partir_modulo.py`: mueve las funciones a módulos nuevos, el original las vuelve a importar y todo se sigue llamando como antes. Lo que se cambia desde fuera (una carpeta, una variable) tiene que vivir en un solo módulo.

Las mecánicas antiguas se pasan a este modelo cuando haya que tocarlas de todas formas. La primera fue la lotería: su subsistema está en `loteria.py` y su estado en `estado_loteria.py`. Ese es el ejemplo que se puede copiar.

## Trucos

El sistema de trucos (1.8.2) está pensado para crecer con PR pequeñas: un truco, su entrada en los datos, su enganche, su traducción y su prueba. Cómo está hecho y cómo añadir uno: `docs/trucos_para_colaboradores.md` (en inglés, `docs/trucos_for_contributors.md`).

## Qué falta

En `README.md` y en las incidencias abiertas está lo pendiente. Lo más valioso ahora: sonido, revisar y mejorar las traducciones (inglés, portugués de Brasil, ruso, vietnamita, polaco, chino simplificado y alemán) o traer un idioma nuevo, y jugar en línea sin abrir puertos.
