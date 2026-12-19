# Puerto Bravo cheats: a guide for contributors

*Versión en español: [trucos_para_colaboradores.md](trucos_para_colaboradores.md).*

Since version 1.8.2 the game has its own cheat system, built into the game. It grew out of two community proposals: one with dozens of cheats and systems inside the game, and another with a separate program that changed values over a local connection. The system brings together what both offered, under a few rules that keep it maintainable, translatable and safe to distribute. This guide explains how it is built and how to add a cheat with a small pull request.

## The rules

1. **Everything inside the game.** No separate programs, executables, network connections, open ports or downloaded code. The game updates itself with signed packages; a cheat that opened another door cannot be accepted.
2. **Content in JSON, mechanics in code.** A cheat's name, help text, category, amount and availability live in `data/datos/trucos.json`. The code only does what the cheat does.
3. **Every text goes through `tr()`.** No duplicated Spanish/English strings in the code: write the text in Spanish with `tr("...")`; it is translated into every language from the catalogues.
4. **Accessible.** What a cheat does is spoken and has a sound; every option has its F1 help; Escape always leaves; avoid new keys, and if one is unavoidable it must not clash with existing ones (`juego/teclado.py`, `data/docs/teclas_es.html`).
5. **No third-party rights.** Sounds are synthesised in `juego/sintesis.py` or carry a free licence (CC0). Recordings from other games are not accepted.
6. **Optional and marked.** Every cheat is off by default, only exists with "Allow cheats" on, and a game that uses one is marked and no longer earns achievements.
7. **Online play stays fair.** On a server only cheats that give no advantage and create no money are allowed, and only if the server owner permits them.

## How it is built

| File | What it does |
|---|---|
| `data/datos/trucos.json` | Sections `ajustes_trucos` (numbers and phrases), `categorias_trucos`, `trucos` and `armas_trucos` (the mine, the flamethrower and the extinguisher). |
| `juego/trucos.py` | The `TIPOS` table (which cheats exist in code, their kind and how far they may reach), data loading (`configurar`), the game's `Trucos` mixin with the state, the mark, the permissions (`trucos_motivo`), the hooks (`truco_*`) and the instant actions (`ACCIONES`). |
| `juego/trucos_mundo.py` | What runs on its own: pick-up, enemies on contact, ramming vehicles, flying, GPS autopilots, mines, flamethrower, extinguisher, spreading fire, helicopters, persistent wars, news, the used-vehicle market, hire purchase and your acquaintances' lives. `paso(p, dt)` every frame, `dia(p)` every midnight. |
| `juego/menus_trucos.py` | The Options section, the phone section, the categories and the small menus (`SUBMENUS`). |
| `editor/esquema_trucos.py` | How the cheat data is edited in the mod editor. |
| `pruebas/test_182_trucos.py` | At least one test per cheat. |

The state lives on the player, in `Jugador.trucos` (a dict): `activos` (the toggles that are on), `marcada`, `avisado`, `usos` and whatever each cheat needs (`espiritu`, `bajas`, `minas`, `noticias`, `mercado`...). Always use `setdefault` or `get`, so old saved games still load.

### The three kinds of cheat

- **Toggle** (`"interruptor"`): stays on in the game. The game asks `self.truco("id")`, which is only true if it is on **and** allowed right now (option on, server, friends).
- **Action** (`"accion"`): happens at once. It is a function `_a_id(p, t)` in `juego/trucos.py`, registered in `ACCIONES`, returning the sentence to speak. If it cannot be done now it raises `_NoSePuede(tr("reason"))`: the reason is spoken and the game is not marked.
- **Menu** (`"menu"`): opens a small menu to choose from. It is a function `_id(p, t)` in `juego/menus_trucos.py`, registered in `SUBMENUS`. When it does something it calls `p.truco_hecho(text)`, which marks the game, plays a sound and speaks.

### Where each cheat works

Each cheat has `"donde"`: `"solo"` (offline only), `"amigos"` (also with friends, if the host allows it) or `"servidor"` (also on a server that allows it). `TIPOS` holds each cheat's maximum; the data, and therefore mods, may lower it but never raise it. A cheat that creates money or gives an advantage over other players never goes beyond `"amigos"`.

## How to add a cheat

Example: "Always rain", a toggle.

1. **The code knows it.** In `juego/trucos.py`, add it to `TIPOS`: `"lluvia_siempre": (I, "solo"),` (it changes everyone's world: offline only).
2. **The data.** In `data/datos/trucos.json`, under `trucos`, an entry:
   ```json
   {"id": "lluvia_siempre", "categoria": "mundo", "tipo": "interruptor", "donde": "solo",
    "nombre": "Que llueva siempre", "ayuda": "Mientras esté puesto, llueve en toda la comarca."}
   ```
   If it needs a number (how much it gives, how often...), it goes in the entry (`"cantidad"`) or in `ajustes_trucos`, with its default in `AJ` in `trucos.py` and in `_NUMEROS` in `editor/esquema_trucos.py`.
3. **The hook.** At the exact place in the game where it acts, one line with a comment saying what it is: for example, in `trucos_mundo.paso`, `if p.truco("lluvia_siempre"): p.lluvia = True`. Do not rewrite combat or driving: find the precise spot (see how `truco_municion` works in `combate.py` or `truco_sin_gasto` in `combustible.py`).
4. **If something must happen when it is turned on or off**, it goes in `_truco_al_poner` or `_truco_al_quitar`.
5. **Sound.** If it has its own sound, synthesise it in `juego/sintesis.py` with its own seed, register it in `juego/catalogo_sonidos.py` (group `trucos`), raise `VERSION_CACHE` and generate it in every pack (`herramientas/crear_packs.py anadir name`) and in the Genny and Physical modelling packs.
6. **Translation.** `herramientas/i18n/extraer.py --idioma en` (and pt, ru, vi, pl, zh) lists the new texts; translate them in `traduccion/<language>/correcciones.json` and install them with `herramientas/i18n/fusionar.py --idioma <language> --instalar`. When finished, nothing may be left untranslated.
7. **The test.** In `pruebas/test_182_trucos.py`: turn it on with `_poner(p, "lluvia_siempre")`, let a few frames pass with `robot.frames(...)` and check the effect. Also check that nothing happens without the cheat. The test `test_los_datos_tienen_cada_truco_con_su_codigo_y_su_categoria` fails if a cheat is in the code and not in the data, or the other way round.
8. **The manual.** One line in the Cheats section of `data/docs/manual_*.html`, in every language of the game (Spanish, English, Vietnamese, Portuguese, Russian, Polish, Chinese and German).

An action works the same way, but in step 3 you write `_a_lluvia(p, t)` and add it to `ACCIONES`; a menu is `_lluvia(p, t)` in `menus_trucos.py`, added to `SUBMENUS`.

## What was left out of the proposals, and why

- **Downloading code from inside the game** (updating the code from a collaborative repository): it opens a channel to distribute code outside the signed updater.
- **The separate program with its local port**: what it did is now inside the game, on the phone.
- **Editing any field by hand** (a raw value inspector) and changing any configuration option: the first can break a saved game and the second is already in Options. Instead there are focused menus (your stats, your vehicle, the people around you) with their limits.
- **Deleting saved games** from a cheats menu: it is not a cheat and it deletes the player's data.
- **The extinguisher recording from another game**: the extinguisher sound is synthesised.
- **Setting the day number**: many systems count days; you can make hours pass instead.
- **New keys that clashed with existing ones** (Space at the wheel is the handbrake, Shift Q locks onto anyone): turning your vehicle into money is a phone action, and the Q and E categories are chosen on the phone.
- **Robbing the officer who arrests you** and **ambulance work with a helicopter**: they change arrests and the ambulance job deeply; they remain ideas for a small pull request.

If you want to propose a new cheat, open an issue or a small pull request with one cheat and its test. Thank you for helping.
