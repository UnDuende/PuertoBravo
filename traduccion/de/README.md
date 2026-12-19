# Deutsch (de-DE)

Traducción no oficial al alemán, hecha con inteligencia artificial a partir de la versión inglesa (para el contexto, el español) y comprobada solo en parte. Hecha sobre la 1.8.9: catálogo completo (72.945 textos del catálogo inglés; el archivo trae unas 95 claves más que el original ya no usa).

- `de.json`: catálogo de trabajo completo, con las claves españolas intactas.
- `correcciones.json`: correcciones manuales (vacío por ahora).
- `mods/marisma_negra.json`: traducción del componente opcional.
- `AUTHOR_NOTES_es.md` y `AUTHOR_NOTES_en.md`: cosas del original que afectan a la traducción (un texto español con dos sentidos, límites de gramática, erratas de la versión inglesa).
- `../../data/idiomas/de/`: lo que carga el juego (`textos.json`, `palabras.json`, `idioma.json`, `mando_teclas.json`, `mods/`).
- `../../data/docs/*_de.html`: las cinco guías (manual, teclas, cambiar sonidos, servidor, editor de mods). Las novedades siguen sin traducir. Las grabaciones de voz se hicieron con los textos de la 1.8.6 y no se han regenerado.

Criterios: alemán natural con «du» para el jugador; lo que queda sin traducir sale en inglés, nunca en español. Los valores que el jugador escribe (opciones, órdenes, valores de mods) siguen en español. Para frases sobre terceras personas se evita el pronombre, porque el español no marca su género.

## Voces

`../../data/voces/<historia>_de/` (15 carpetas, 2.767 archivos, unos 120 MB) trae las escenas habladas en alemán, con los mismos nombres de archivo que las españolas (`a01_1_1.ogg`, `a01_1_1@alex.ogg`…). Se hicieron con el modelo de voz del propio juego (`data/phonon`, motor `ptts`) y las 13 voces alemanas de `gradium/phonon-voices` (Apache 2.0); el modelo es CC BY-NC 4.0, como el juego. No son voces clonadas de personas reales. Las frases con huecos (`{nombre}`…) siguen con el lector de pantalla. Faltan las del mod Marisma Negra (`marisma_negra_de`, 132 archivos), que van con su componente y no están en este repositorio.
