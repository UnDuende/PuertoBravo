"""Persecuciones más listas (1.8.0, issue 56): controles de carretera, bandas de pinchos, perros policía, unidades
especiales con el nivel de búsqueda más alto y la radio de la policía.

- Controles: con mucha búsqueda y en un vehículo, la policía se adelanta mirando hacia dónde vas y corta la calle por
  delante, a unos doscientos metros, con patrullas cruzadas. El juego lo dice con los metros y el nombre de la calle,
  y el control suena desde donde está. Te puedes desviar en el cruce de antes o romperlo a toda velocidad, con daño y
  más búsqueda; despacio, te estrellas contra él, te quedas parado y salen los agentes.
- Pinchos: una patrulla tira una banda en tu carril, por delante. Si la pisas revienta una rueda, el mismo pinchazo de
  las averías aunque estén quitadas: el coche frena peor, no pasa de media velocidad y, en conducción libre, tira hacia
  un lado. Los neumáticos reforzados del taller aguantan mejor (sistemas.factor_pinchazo).
- Perros: a pie, la policía suelta un perro que te persigue. Se le oye ladrar y acercarse; si te alcanza te muerde y te
  frena, o te tira al suelo un momento. Se le despista subiendo a un vehículo, entrando en un edificio, en el agua o
  corriendo hasta que se cansa, y a veces con una ración de pienso.
- Unidades especiales, con el nivel más alto: furgones blindados con agentes muy armados, controles en todas las salidas
  de la localidad y, si huyes por mar, lanchas de la policía.
- La radio: con un escáner de frecuencias o en una patrulla robada, cuando te buscan se oye lo que dicen de ti: tu
  vehículo y su color, o tu ropa, hacia dónde vas y por qué calle, los controles, los pinchos, los refuerzos y cuando te
  pierden. Suena la emisora y el lector dice el texto.
- La policía de cada localidad (policia_mapa.py): sale, y la radio cuenta una persecución, solo donde puede actuar
  (_pol_ciudad y pol_actua, un mismo predicado). Donde no hay policía, la radio dice una vez que no hay unidades. Al
  cambiar de localidad buscado, el perfil dice si la búsqueda sigue, te espera un control o los pierdes en la frontera
  (pol_al_salir y pol_al_llegar).

Los números y las frases están en los datos (vida.json, sección policia_persecucion), que un mod puede cambiar. Cada
parte se quita en Opciones, La calle. En un servidor con policía común la policía la lleva el servidor: aquí no se pone
nada de esto, y el juego lo dice una vez; la radio sí suena, con lo que sabe tu juego.
"""
from .i18n import tr
import math
import random

from . import gente as G
from . import mundo as M
from . import policia_mapa as PM
from . import vestuario
from .ajustes import Ajustes
from .entidades import Persona, Vehiculo

AJ = Ajustes("policia_persecucion", {
    # controles de carretera
    "control_nivel": 3, "control_cada_min": 35, "control_cada_max": 70, "control_distancia_min": 140, "control_distancia_max": 260,
    "control_aviso_1": 100, "control_aviso_2": 50, "control_radio": 6.5, "control_romper_vel": 14, "control_dano": 45, "control_frena": 60,
    "control_busqueda": 3, "control_despliegue": 35, "control_agentes": 2, "control_vida": 90, "control_lejos": 450,
    # bandas de pinchos
    "pinchos_nivel": 3, "pinchos_cada_min": 30, "pinchos_cada_max": 65, "pinchos_distancia_min": 60, "pinchos_distancia_max": 110,
    "pinchos_prob": 100, "pinchos_velocidad": 45, "pinchos_frenos": 70, "pinchos_tiron": 6, "pinchos_vida": 40,
    # perros policía
    "perro_nivel": 3, "perro_llega_min": 10, "perro_llega_max": 25, "perro_distancia": 55, "perro_vel": 7.4, "perro_vel_cansado": 4.6,
    "perro_aguante": 30, "perro_pierde": 60, "perro_dano": 6, "perro_frena": 45, "perro_frena_seg": 3, "perro_derriba": 30, "perro_derribo_seg": 2,
    "perro_muerde_cada": 2.5, "perro_salud": 45, "perro_busqueda": 2, "perro_pienso": 70, "perro_come": 12, "perro_vuelve": 60,
    # unidades especiales del nivel más alto
    "especial_nivel": 5, "especial_primero": 15, "especial_cada": 45, "especial_max": 1, "especial_blindaje": 200,
    "salidas_nivel": 5,
    "lancha_nivel": 5, "lancha_primero": 8, "lancha_cada": 30, "lancha_max": 2, "lancha_distancia": 260, "lancha_vel": 24, "lancha_salud": 160,
    "lancha_alcance": 40, "lancha_disparo_cada": 2.2, "lancha_dano": 10, "lancha_punteria": 35, "lancha_contacto": 120,
    # la radio
    "radio_cada_min": 18, "radio_cada_max": 32, "radio_hueco": 6,
    # la policía de cada localidad (policia_mapa.py, jurisdiccion.py)
    "jurisdiccion_seg": 10,
}, {
    "colores": [tr("gris"), tr("azul"), tr("verde"), tr("granate"), tr("beige"), tr("naranja"), tr("marrón"), tr("burdeos"), tr("turquesa"), tr("gris plata")],
    "radio_vehiculos": ["patrulla", "furgon_asalto"],
    "nombres_perro": [tr("Rayo"), tr("Tizón"), tr("Brisa"), tr("Sultán"), tr("Lúa"), tr("Trueno"), tr("Kira"), tr("Bruno"), tr("Niebla"), tr("Coco")],
    "tipos_especial": ["especial"],
    "nombres_especial": [tr("Furgón blindado de la Unidad Especial")],
    "lancha_modelos": ["lancha_rapida", "lancha"],
    "nombres_lancha": [tr("Lancha de la policía"), tr("Patrullera de la policía")],
    # lo que dice el juego
    "frases_control": [tr("¡Control de la policía a {metros}, en {calle}, {tramo}! Patrullas cruzadas cortan la calle. Desvíate antes de llegar o intenta romperlo a toda velocidad."),
                       tr("¡Atención: la policía ha cortado {calle}, {tramo}, a {metros}! Gira en el próximo cruce o pasa a toda velocidad, si te atreves.")],
    "frases_control_cerca": [tr("Control a {metros}, en {calle}."), tr("El control, a {metros}.")],
    "frases_control_roto": [tr("¡Rompes el control a toda velocidad! Los coches patrulla salen despedidos y tu vehículo se lleva un buen golpe. La búsqueda sube."),
                            tr("¡Atraviesas el control entre chispas y cristales! Has pasado, pero el golpe ha sido fuerte y ahora te buscan más.")],
    "frases_control_choque": [tr("Te estrellas contra el control y te quedas clavado. ¡Los agentes salen a por ti! Da marcha atrás y busca otra calle, o coge carrerilla."),
                              tr("Demasiado despacio: el control te para en seco. ¡Salen los agentes!")],
    "frases_salidas": [tr("La policía ha cortado las salidas de {localidad}: hay un control en cada carretera. Para salir tendrás que romperlo o despistarlos antes.")],
    "frases_salida_cerca": [tr("Control de la policía en la salida hacia {destino}, a {metros}."), tr("A {metros}, la carretera hacia {destino} está cortada por un control.")],
    "frases_salida_cortada": [tr("{salida}: un control de la policía corta la carretera. Rómpelo a toda velocidad o despístalos primero."),
                              tr("{salida}: hay patrullas cruzadas en la carretera. Así no sales: rompe el control o despista a la policía.")],
    "frases_pinchos": [tr("¡Una patrulla tira una banda de pinchos en tu carril, a {metros}! Cámbiate de carril manteniendo la A, o gira."),
                       tr("¡Pinchos en tu carril, a {metros}! Pásate al otro carril o gira antes de llegar.")],
    "frases_pinchos_revienta": [tr("¡Pisas los pinchos y revienta una rueda! El coche tira hacia un lado, frena peor y no pasa de media velocidad. Cámbiala o llévalo a un taller."),
                                tr("¡Los pinchos te revientan una rueda! Vas cojeando: frenas peor y no pasas de media velocidad hasta que la cambies.")],
    "frases_pinchos_aguanta": [tr("Pasas por encima de los pinchos, pero tus neumáticos reforzados aguantan."), tr("Los pinchos rascan las ruedas, pero los neumáticos reforzados no revientan.")],
    "frases_perro": [tr("¡Ladridos! La policía suelta a {perro}, un perro policía, que viene a por ti: {situar}. Corre, sube a un vehículo o métete en un edificio para despistarlo."),
                     tr("¡Un perro policía! {perro} sigue tu rastro: {situar}. Si te alcanza, te frena.")],
    "frases_perro_muerde": [tr("¡{perro} te alcanza y te muerde la pierna! Vas más despacio un momento."), tr("¡{perro} te hinca los dientes! Cojeas un poco.")],
    "frases_perro_derriba": [tr("¡{perro} se te echa encima y te tira al suelo!"), tr("¡{perro} salta sobre ti y caes de espaldas!")],
    "frases_perro_cansado": [tr("{perro} jadea: se está cansando y ya no corre tanto."), tr("Los ladridos de {perro} suenan cansados: afloja el paso.")],
    "frases_perro_pienso": [tr("Le tiras una ración de pienso a {perro}, que se para a comérsela. ¡Aprovecha para alejarte!"),
                            tr("{perro} huele el pienso que le tiras y se olvida de ti un momento. ¡Corre!")],
    "frases_perro_pierde": [tr("{perro} ha perdido tu rastro. Ya no le oyes."), tr("Los ladridos de {perro} se alejan: te ha perdido.")],
    "frases_perro_puerta": [tr("{perro} se queda ladrando en la puerta: te ha perdido."), tr("Al entrar, dejas a {perro} fuera. Ha perdido tu rastro.")],
    "frases_perro_abatido": [tr("Has abatido a {perro}, el perro policía. Eso no te lo van a perdonar."), tr("{perro}, el perro policía, cae. La policía te busca con más ganas.")],
    "frases_especial": [tr("Llega {nombre}: agentes con casco y fusil, en un vehículo que aguanta mucho. {situar}."),
                        tr("¡Refuerzos pesados! {nombre} viene a por ti: {situar}.")],
    "frases_lancha": [tr("¡Una lancha de la policía te persigue por el mar! {situar}. Aléjate a toda máquina."),
                      tr("Sirenas en el agua: {nombre} viene a por ti, {situar}.")],
    "frases_mar": [tr("La policía no se olvida de ti en el mar: salen lanchas a buscarte. Aléjate de ellas hasta que te pierdan."),
                   tr("Te siguen buscando también en el agua: la guardia costera ya sabe que huyes por mar.")],
    "frases_servidor": [tr("En este servidor la policía la lleva el servidor: aquí no hay controles de carretera, pinchos, perros policía ni unidades especiales. La radio de la policía sí funciona.")],
    # la radio de la policía. Huecos: {unidad}, {unidad2}, y los que diga cada una
    "radio_vehiculo": [tr("Central a todas las unidades: vehículo sospechoso, {vehiculo} de color {color}, circula hacia el {dir} por {calle}."),
                       tr("Unidad {unidad} a central: tenemos al sospechoso en {calle}, dirección {dir}. Va en {vehiculo}, color {color}."),
                       tr("Atención, unidades: {vehiculo}, {color}, hacia el {dir} por {calle}. Precaución, puede ir armado.")],
    "radio_pie": [tr("Central: sospechoso a pie, con {ropa}, se mueve hacia el {dir} por {calle}."),
                  tr("Unidad {unidad}: el sospechoso va a pie, hacia el {dir} por {calle}. Lleva {ropa}.")],
    "radio_quieto": [tr("Unidad {unidad}: el sospechoso está parado en {calle}. Nos acercamos con precaución."),
                     tr("Central: último avistamiento en {calle}, sin moverse. Rodeen la zona.")],
    "radio_mar": [tr("Central a guardacostas: el sospechoso huye por mar en {vehiculo}, {donde}."), tr("Patrullera {unidad}: lo tenemos, {donde}. Va en {vehiculo}.")],
    "radio_sin_contacto": [tr("Unidad {unidad}: hemos perdido el contacto visual. Último avistamiento en {calle}."),
                           tr("Central: nadie le ve. Que las unidades peinen {calle} y alrededores.")],
    "radio_perdido": [tr("Central a todas las unidades: se suspende la búsqueda. El sospechoso se nos ha escapado."),
                      tr("Central: le hemos perdido. Vuelvan a sus rondas.")],
    "radio_control": [tr("Central: unidades {unidad} y {unidad2}, monten un control en {calle}, {tramo}. Crucen los coches."),
                      tr("Unidad {unidad}: control montado en {calle}, {tramo}. Que venga hacia aquí.")],
    "radio_control_roto": [tr("¡Unidad {unidad}: ha roto el control de {calle}! ¡Sigue huyendo!"), tr("¡Central, se ha llevado por delante el control de {calle}!")],
    "radio_control_choque": [tr("Unidad {unidad}: se ha estrellado contra el control de {calle}. Salimos a por él."), tr("¡Lo tenemos en el control de {calle}! ¡Todos fuera!")],
    "radio_control_levanta": [tr("Central: levanten el control de {calle}. No ha pasado por ahí."), tr("Unidad {unidad}: aquí no viene. Recogemos el control de {calle}.")],
    "radio_salidas": [tr("Central a todas las unidades: cerradas las salidas de {localidad}. Que nadie salga sin pasar el control.")],
    "radio_pinchos": [tr("Unidad {unidad}: tiro la banda de pinchos en {calle}."), tr("Central: pinchos tendidos en {calle}. Que vaya hacia allí.")],
    "radio_pinchos_ok": [tr("¡Unidad {unidad}: le hemos reventado una rueda! No llegará lejos."), tr("¡Ha pisado los pinchos! Va cojeando por {calle}.")],
    "radio_refuerzos": [tr("Central: mandamos refuerzos hacia {calle}."), tr("Unidad {unidad} en camino, hacia {calle}.")],
    "radio_perro": [tr("Unidad canina en camino: {perro} va tras el sospechoso por {calle}."), tr("Central: soltamos a {perro}. Sigue el rastro por {calle}.")],
    "radio_perro_pierde": [tr("Unidad canina: el perro ha perdido el rastro."), tr("Guía canino a central: no lo encuentra. Lo recojo.")],
    "radio_especial": [tr("Central: sale la Unidad Especial en el furgón blindado, hacia {calle}."), tr("Atención: la Unidad Especial toma el mando. Furgón blindado hacia {calle}.")],
    "radio_lancha": [tr("Central a guardacostas: lancha patrullera tras el sospechoso, {donde}."), tr("Patrullera {unidad} saliendo. Rumbo al sospechoso, {donde}.")],
    "radio_helicoptero": [tr("Central: el helicóptero despega. Rumbo a {calle}."), tr("Helicóptero en el aire. Busca al sospechoso por {calle}.")],
    # la policía de cada localidad. Huecos: {jurisdiccion}, {localidad}, {origen}, {destino}, {calle}, {nivel}
    "frases_jurisdiccion": [tr("Aquí no hay policía que pueda seguirte: te has ido de su jurisdicción. Ya no te buscan."),
                            tr("En {localidad} no hay nadie que te persiga: estás fuera de su jurisdicción. La búsqueda se acaba.")],
    "frases_frontera": [tr("Cruzas a {destino} y la policía de {origen} se queda en la frontera: los has perdido. Ya no te buscan."),
                        tr("Al pasar a {destino}, {origen} se queda atrás: los has perdido en la frontera.")],
    "frases_relevo": [tr("Llegas a {destino} con la policía detrás: {jurisdiccion} toma el relevo. Nivel de búsqueda {nivel} de 5."),
                      tr("En {destino} te siguen buscando: {jurisdiccion} ya sabe que vienes. Nivel de búsqueda {nivel} de 5.")],
    "frases_control_frontera": [tr("¡Control de {jurisdiccion} en la entrada de {destino}! Te estaban esperando. Nivel de búsqueda {nivel} de 5."),
                                tr("En la entrada de {destino} te espera {jurisdiccion}, con las patrullas cruzadas. Nivel de búsqueda {nivel} de 5.")],
    "radio_sin_unidades": [tr("Central: no hay unidades en esta jurisdicción. El sospechoso queda fuera de nuestro alcance."),
                           tr("Central a todas las unidades: el sospechoso está en {localidad}, donde no tenemos unidades. Nadie puede seguirle.")],
    "radio_relevo": [tr("Central: el sospechoso ha cruzado desde {origen}. Último avistamiento allí, en {calle}. Las unidades de {jurisdiccion} toman el relevo."),
                     tr("Aviso de {origen}: el sospechoso ha pasado a esta localidad. Lo vieron por última vez allí, en {calle}. Unidades de {jurisdiccion}, atentas.")],
}, cero=("control_busqueda", "control_agentes", "control_dano", "perro_derriba", "perro_pienso", "perro_busqueda", "perro_dano", "pinchos_tiron",
         "especial_max", "lancha_max", "lancha_dano", "lancha_punteria", "especial_primero", "lancha_primero"))


def pinchado_por_pinchos(v):
    return v is not None and bool(getattr(v, "pinchada", False)) and bool(getattr(v, "pinchos", False))


def factor_pinchos_velocidad(v):
    """Lo que corre un vehículo con una rueda reventada por los pinchos: con las averías quitadas, también."""
    return max(0.1, min(1.0, AJ("pinchos_velocidad") / 100.0)) if pinchado_por_pinchos(v) else 1.0


def factor_pinchos_frenos(v):
    return max(0.1, min(1.0, AJ("pinchos_frenos") / 100.0)) if pinchado_por_pinchos(v) else 1.0


def quitar_pinchos(v):
    """Rueda cambiada o vehículo arreglado: ya no queda nada de los pinchos."""
    if v is not None:
        v.pinchos = False


def vehiculos_con_radio():
    """Los modelos en los que se oye la radio de la policía sin escáner: los de la lista de la radio y los vehículos de las
    patrullas y las unidades especiales de la tabla de la policía de los datos (un mod que trae su coche patrulla, también)."""
    ids = set(AJ.lista("radio_vehiculos"))
    tipos = [t for n in G.POLICIA.values() for t in (n.get("tipos") or [])] + list(AJ.lista("tipos_especial"))
    for t in tipos:
        v = (G.TIPOS.get(t) or {}).get("vehiculo")
        if v:
            ids.add(str(v))
    return ids


class Persecucion:
    """Mixin de Partida."""

    def pol_iniciar(self):
        self.pol_control = None          # el control de carretera de delante: uno cada vez
        self.pol_salidas = {}            # los controles en las salidas de la localidad: {id de la salida: control}
        self.pol_pinchos = None          # la banda de pinchos tendida por delante
        self.pol_perro = None            # el perro policía que te persigue
        self.pol_lanchas = []
        self.pol_t = {}                  # cuándo toca lo siguiente de cada cosa: {"control", "pinchos", "perro", "especial", "lancha", "radio"}
        self.pol_t_frenado = -99.0       # el perro te ha mordido: vas más despacio hasta entonces
        self.pol_t_derribado = -99.0     # y en el suelo, sin moverte, hasta entonces
        self.pol_t_radio = -99.0
        self.pol_ultimo = None           # dónde te vio la radio la última vez: para saber hacia dónde vas a pie
        self.pol_aviso_sv = False
        self.pol_aviso_mar = False
        self.pol_contacto_dicho = False
        self.pol_sin_unidades = None     # el mapa donde la radio ya ha dicho que no hay unidades

    # ------------------------------------------------------------------ cuándo vale cada cosa
    def pol_local(self):
        """La policía la lleva tu juego: ni en un servidor con policía común, ni sin policía."""
        return not self.cfg["sin_policia"] and not self.sv_policia_comun() and not self.transicion

    def _pol_ciudad(self, medio=None):
        """La policía de este mapa puede salir aquí (y, con medio, tiene controles, perros...): policia_mapa.actua_en."""
        return PM.actua_en(self.mundo, medio)

    def pol_actua(self):
        """El mismo predicado, para la radio: en tierra, el de las patrullas; en el mar, las lanchas de una huida por mar."""
        if self.mundo.tipo == "mar":
            return bool(self.cfg["unidades_especiales"]) and self.j.estrellas >= AJ("lancha_nivel")
        return self._pol_ciudad()

    def _pol_coche(self):
        """Vas al volante de algo que rueda por la calle: ni barco, ni lo que vuela."""
        v = self.j.veh
        return v is not None and not v.modelo.get("barco") and not v.modelo.get("vuela") and not getattr(v, "volando", False)

    def _pol_toca(self, cual, minimo, maximo=None):
        """¿Ha llegado el momento de lo siguiente de esa cosa? La primera vez solo pone en hora la espera."""
        t = self.pol_t.get(cual)
        if t is None:
            self.pol_t[cual] = self.t + (AJ(minimo) if maximo is None else AJ.entre(minimo, maximo))
            return False
        return self.t >= t

    def _pol_espera(self, cual, minimo, maximo=None):
        self.pol_t[cual] = self.t + (AJ(minimo) if maximo is None else AJ.entre(minimo, maximo))

    # ------------------------------------------------------------------ el paso de cada fotograma
    def actualizar_persecucion(self, dt):
        j = self.j
        self.sis.jurisdiccion.paso(dt)                           # buscado donde no hay policía: se pierde (jurisdiccion.py)
        if j.estrellas <= 0:
            if self.pol_control or self.pol_salidas or self.pol_pinchos or self.pol_perro or self.pol_lanchas:
                self.pol_limpiar()
            self.pol_t = {}
            self.pol_ultimo = None
            return
        if self.sv_policia_comun():                              # en un servidor con policía común: solo la radio
            if not self.pol_aviso_sv and any(self.cfg[k] for k in ("controles_pinchos", "perros_policia", "unidades_especiales")):
                self.pol_aviso_sv = True
                self.decir(AJ.frase("frases_servidor"), prioridad="secundario")
            self._pol_radio(dt)
            return
        if not self.pol_local():
            return
        if self.pol_aviso_mar:
            self.pol_aviso_mar = False
            self.decir(AJ.frase("frases_mar"))
        self._pol_controles(dt)
        self._pol_salidas(dt)
        self._pol_pinchos(dt)
        self._pol_perro(dt)
        self._pol_especiales()
        self._pol_lanchas(dt)
        self._pol_radio(dt)

    def pol_contacto(self, x, y):
        """¿Te tiene a la vista algo de lo de aquí? Mientras sea así, no hay manera de despistar a la policía."""
        d = self.pol_perro
        if d is not None and not d.muerto and d.dist(x, y) < 30 and not getattr(d, "t_come", 0) > 0:
            return True
        return any(not v.muerto and v.dist(x, y) < AJ("lancha_contacto") for v in self.pol_lanchas)

    def pol_limpiar(self):
        """La búsqueda se acaba, o cambias de localidad: fuera controles, pinchos, el perro y las lanchas."""
        for c in ([self.pol_control] if self.pol_control else []) + list(self.pol_salidas.values()):
            self._pol_callar(c)
        self.pol_control = None
        self.pol_salidas = {}
        self.pol_pinchos = None
        if self.pol_perro is not None and self.pol_perro in self.personas:
            self.personas.remove(self.pol_perro)
        self.pol_perro = None
        for v in self.pol_lanchas:
            if not v.muerto:
                self.quitar_vehiculo(v)
        self.pol_lanchas = []
        self.pol_t_frenado = self.pol_t_derribado = -99.0
        self.pol_sin_unidades = None

    def pol_bajo_techo(self):
        """Entras en un edificio: el perro se queda en la puerta."""
        if self.pol_perro is not None and not self.pol_perro.muerto:
            self._pol_perder_perro(AJ.frase("frases_perro_puerta", perro=self.pol_perro.perro_nombre))

    def pol_al_salir(self, mapa_id):
        """Cambias de localidad con la policía detrás. Devuelve lo que hay que hacer al llegar (pol_al_llegar), o None si
        la búsqueda se acaba como siempre, sin decir nada.

        - Huyendo por mar con el nivel de las lanchas, la búsqueda sigue en el agua (si esta policía tiene lanchas).
        - Si no, manda el perfil de la policía de la localidad a la que llegas, o el de la que dejas (policia_mapa.py):
          «sigue» y «control» siguen con el mismo nivel, «frontera» los pierde y lo dice. Adonde no hay policía, siempre
          se pierden en la frontera."""
        j = self.j
        destino = self.mapas.get(mapa_id)
        if destino is None or j.estrellas <= 0 or not self.pol_local():
            return None
        if destino.tipo == "mar" and self.mundo.tipo != "mar":
            if not (self.cfg["unidades_especiales"] and j.estrellas >= AJ("lancha_nivel") and PM.de(self.mundo)["lanchas"]):
                return None
            modo = "mar"
        else:
            modo = PM.de(destino)["persecucion"] or PM.de(self.mundo)["persecucion"]
            if not modo:
                return None
            if modo != "frontera" and not PM.actua_en(destino):
                modo = "frontera"
        return {"modo": modo, "puntos": float(j.puntos_busqueda), "estrellas": int(j.estrellas), "origen": self.mundo, "calle": self._pol_calle_de(*self.pos())}

    def pol_al_llegar(self, guardado):
        """Ya en la otra localidad: la búsqueda sigue con su policía, te espera un control, o los has perdido en la frontera."""
        j = self.j
        modo = guardado["modo"]
        if modo == "mar":
            j.puntos_busqueda, j.estrellas = guardado["puntos"], guardado["estrellas"]
            self.t_evasion = 0.0
            self.patrulla_enviada = True
            self.pol_aviso_mar = True
            return
        origen = guardado["origen"]
        if modo == "frontera":
            self.son("policia_perdida", cat="interfaz")
            self.decir(AJ.frase("frases_frontera", origen=PM.jurisdiccion(origen), destino=self.mundo.nombre))
            return
        from .combate import UMBRAL
        n = max(1, min(int(guardado["estrellas"]), PM.tope_nivel(self.mundo)))
        j.puntos_busqueda, j.estrellas = min(guardado["puntos"], float(UMBRAL[n - 1])), n
        self.t_evasion = 0.0
        self.patrulla_enviada = False
        self.t_policia = (3.0 if j.veh else 5.0) + PM.de(self.mundo)["retraso"]
        self.pol_ultimo = None
        self.pol_t = {}
        huecos = {"destino": self.mundo.nombre, "jurisdiccion": PM.jurisdiccion(self.mundo), "nivel": n}
        self.son("estrella_sube", cat="interfaz")
        control = modo == "control" and self.cfg["controles_pinchos"] and self._pol_ciudad("controles") and self._pol_coche()
        self.decir(AJ.frase("frases_control_frontera" if control else "frases_relevo", **huecos))
        self.pol_radio("radio_relevo", prioridad=True, origen=origen.nombre, calle=guardado["calle"], jurisdiccion=huecos["jurisdiccion"])
        if modo == "control":
            self.t_policia = min(self.t_policia, 0.5)            # te estaban esperando: la primera patrulla sale ya
            if control:
                self.pol_poner_control()

    def pol_factor_pie(self):
        """Lo que te frena el perro policía a pie: en el suelo no te mueves, y mordido vas más despacio."""
        if self.t < self.pol_t_derribado:
            return 0.0
        if self.t < self.pol_t_frenado:
            return max(0.05, min(1.0, AJ("perro_frena") / 100.0))
        return 1.0

    # ------------------------------------------------------------------ hacia dónde vas
    def _pol_ruta(self, v):
        """La calle por la que vas y hacia dónde: {"tipo", "idx", "s", "along", "lat", "d"}, o None si no vas por una calle."""
        m = self.mundo
        d = v.dir if self.modo_asistido() else M.dir_de_rumbo(v.rumbo)
        dx, dy = M.DIRS[d]
        if dx == 0:
            idx = m._idx(v.x, m.NX)
            r = {"tipo": "V", "idx": idx, "s": dy, "along": v.y, "lat": v.x - idx * M.B, "n": m.NY, "largo": m.alto, "cruces": m.calles, "calle": m.avenidas[idx]}
        else:
            idx = m._idx(v.y, m.NY)
            r = {"tipo": "H", "idx": idx, "s": dx, "along": v.x, "lat": v.y - idx * M.B, "n": m.NX, "largo": m.ancho, "cruces": m.avenidas, "calle": m.calles[idx]}
        if abs(r["lat"]) > M.ACERA + 2:
            return None
        r["d"] = d
        return r

    def _pol_xy(self, r, pos, lat=0.0):
        eje = r["idx"] * M.B + lat
        return (eje, pos) if r["tipo"] == "V" else (pos, eje)

    def _pol_calle_de(self, x, y):
        m = self.mundo
        if m.tipo == "mar":
            return m.describir(x, y)
        t, idx, _ = m.via_cercana(x, y)
        return m.nombre_via(t, idx)

    # ------------------------------------------------------------------ 1. controles de carretera
    def _pol_callar(self, c):
        if c and c.get("canal") is not None:
            c["canal"].parar()
            c["canal"] = None

    def _pol_controles(self, dt):
        j = self.j
        c = self.pol_control
        if c is not None:
            x, y = self.pos()
            lejos = math.hypot(c["x"] - x, c["y"] - y)
            if j.estrellas < AJ("control_nivel") or not self.cfg["controles_pinchos"] or lejos > AJ("control_lejos") or \
               (c["roto"] and self.t > c["t_fin"]) or (not c["roto"] and self.t > c["t_fin"] and lejos > 60):
                if not c["roto"] and not c["agentes"] and j.estrellas:
                    self.pol_radio("radio_control_levanta", calle=c["calle"])
                self._pol_callar(c)
                self.pol_control = None
                self._pol_espera("control", "control_cada_min", "control_cada_max")
                return
            self._pol_control_paso(c)
            return
        if not self.cfg["controles_pinchos"] or j.estrellas < AJ("control_nivel") or not self._pol_ciudad("controles") or not self._pol_coche() or abs(j.veh.vel) < 3:
            return
        if not self._pol_toca("control", "control_cada_min", "control_cada_max"):
            return
        self._pol_espera("control", "control_cada_min", "control_cada_max")
        self.pol_poner_control()

    def pol_poner_control(self):
        """La policía mira hacia dónde vas y corta la calle por delante, entre dos cruces, para que puedas desviarte en el de antes."""
        v = self.j.veh
        r = self._pol_ruta(v) if v is not None else None
        if r is None:
            return None
        a = r["along"] / M.B
        s = r["s"]
        k = math.floor(a) + 1 if s > 0 else math.ceil(a) - 1
        for q in range(8):
            k1 = k + s * q
            k2 = k1 + s
            if not (0 <= k1 < r["n"] and 0 <= k2 < r["n"]):
                return None
            pos = (k1 + k2) / 2.0 * M.B
            dist = (pos - r["along"]) * s
            if dist < AJ("control_distancia_min"):
                continue
            if dist > AJ("control_distancia_max"):
                return None
            x, y = self._pol_xy(r, pos)
            tramo = tr('entre {a} y {b}').format(a=r["cruces"][min(k1, k2)], b=r["cruces"][max(k1, k2)])
            c = {"x": x, "y": y, "tipo": r["tipo"], "idx": r["idx"], "pos": pos, "calle": r["calle"], "tramo": tramo, "roto": False, "agentes": False,
                 "t_fin": self.t + AJ("control_vida"), "avisos": sorted({AJ("control_aviso_1"), AJ("control_aviso_2")}, reverse=True), "t_choque": -99.0, "salida": None}
            c["avisos"] = [u for u in c["avisos"] if u < dist - 10]
            c["canal"] = self.son("control_policia", bucle=True, xy=(x, y), ref=12, maxd=340, vol=0.85)
            self.pol_control = c
            self.j.stats["controles"] = self.j.stats.get("controles", 0) + 1
            self.app.vibrar(0.4, 0.4, 200)
            self.decir(AJ.frase("frases_control", metros=M.metros(dist), calle=r["calle"], tramo=tramo), prioridad="urgente")
            self.pol_radio("radio_control", prioridad=True, calle=r["calle"], tramo=tramo)
            return c
        return None

    def _pol_control_paso(self, c):
        """Lo que pasa con un control mientras está montado: los avisos al acercarte, romperlo, estrellarte o que salgan los agentes."""
        j = self.j
        v = j.veh
        x, y = self.pos()
        d = math.hypot(c["x"] - x, c["y"] - y)
        if c["roto"]:
            return
        if v is None or not self._pol_coche():
            if d < AJ("control_despliegue"):
                self._pol_control_agentes(c)
            return
        if d < AJ("control_radio"):
            if abs(v.vel) >= AJ("control_romper_vel"):
                self._pol_romper(c, v)
            else:
                self._pol_choque(c, v, d)
            return
        if d < AJ("control_despliegue") and abs(v.vel) < 3:
            self._pol_control_agentes(c)
        if c["salida"] is not None:
            if not c.get("avisado") and d < 150:
                c["avisado"] = True
                self.decir(AJ.frase("frases_salida_cerca", destino=c["destino"], metros=M.metros(d)), prioridad="urgente")
            return
        r = self._pol_ruta(v)
        if r is None or r["tipo"] != c["tipo"] or r["idx"] != c["idx"]:
            return
        falta = (c["pos"] - r["along"]) * r["s"]
        if falta <= 0:
            return
        while c["avisos"] and falta <= c["avisos"][0]:
            c["avisos"].pop(0)
            self.decir(AJ.frase("frases_control_cerca", metros=M.metros(falta), calle=c["calle"]), prioridad="urgente")

    def _pol_romper(self, c, v):
        from . import sistemas
        c["roto"] = True
        c["t_fin"] = self.t + 8.0
        self._pol_callar(c)
        self.son("choque", xy=(c["x"], c["y"]), ref=10, maxd=160)
        self.son("cristal", xy=(c["x"], c["y"]), ref=8, maxd=120)
        self.app.vibrar(1.0, 1.0, 450)
        self.danar_vehiculo(v, AJ("control_dano") * sistemas.factor_golpes(v))
        v.vel *= max(0.1, min(1.0, AJ("control_frena") / 100.0))
        self.j.stats["controles_rotos"] = self.j.stats.get("controles_rotos", 0) + 1
        self.decir(AJ.frase("frases_control_roto"))
        if AJ("control_busqueda") > 0:
            self.delito(AJ("control_busqueda"), tr("romper un control de la policía"), siempre=True)
        self.t_evasion = 0.0
        self.pol_radio("radio_control_roto", prioridad=True, calle=c["calle"])

    def _pol_choque(self, c, v, d):
        from . import sistemas
        atras = AJ("control_radio") + 1.5                         # te deja delante del control, en tu carril: a lo largo de la calle
        if c.get("tipo") == "V":
            v.y = c["y"] + (atras if v.y >= c["y"] else -atras)
        elif c.get("tipo") == "H":
            v.x = c["x"] + (atras if v.x >= c["x"] else -atras)
        elif d > 0.3:
            v.x, v.y = c["x"] + (v.x - c["x"]) * atras / d, c["y"] + (v.y - c["y"]) * atras / d
        else:
            rad = math.radians(v.rumbo)
            v.x, v.y = c["x"] - math.sin(rad) * atras, c["y"] - math.cos(rad) * atras
        golpe = abs(v.vel)
        v.vel = 0.0
        if self.t - c["t_choque"] < 3.0:
            return
        c["t_choque"] = self.t
        self.son("choque_leve" if golpe < 6 else "choque", xy=(c["x"], c["y"]), ref=8, maxd=120)
        self.app.vibrar(0.7, 0.7, 250)
        if golpe > 2:
            self.danar_vehiculo(v, AJ("control_dano") * 0.35 * sistemas.factor_golpes(v))
        self.decir(AJ.frase("frases_control_choque"))
        self.pol_radio("radio_control_choque", prioridad=True, calle=c["calle"])
        self._pol_control_agentes(c)

    def _pol_control_agentes(self, c):
        """Los agentes del control se bajan y van a por ti."""
        if c["agentes"]:
            return
        c["agentes"] = True
        n = AJ.entero("control_agentes")
        if n <= 0:
            return
        e = G.agentes_nivel(self.j.estrellas)
        for k in range(n):
            x, y = self.mundo.punto_libre(c["x"] + random.uniform(-4, 4), c["y"] + random.uniform(-4, 4))
            f = G.enemigo({"clase": e["clase"]}) if k and e["clase"] else e
            p = G.vestir(Persona("policia", x, y, f["nombre"]), f)
            p.hostil = True
            p.estado = "ataca"
            self.personas.append(p)
        self.son("puerta_coche", xy=(c["x"], c["y"]))

    # ------------------------------------------------------------------ 4b. controles en las salidas de la localidad
    def _pol_salidas(self, dt):
        j = self.j
        vale = self.cfg["unidades_especiales"] and j.estrellas >= AJ("salidas_nivel") and self._pol_ciudad("controles")
        if not vale:
            if self.pol_salidas:
                for c in self.pol_salidas.values():
                    self._pol_callar(c)
                self.pol_salidas = {}
            return
        if not self.pol_salidas:
            nombres = []
            for l in self.mundo.lugares.values():
                if l.tipo != "salida":
                    continue
                (x, y), _ = self.mundo.ancla(l.x, l.y)
                dest = self.lug(l.get("a_lugar"))
                destino = self.mapas[dest.mapa].nombre if dest is not None and dest.mapa in self.mapas else l.nombre
                tipo, idx, _ = self.mundo.via_cercana(x, y)
                c = {"x": x, "y": y, "tipo": tipo, "idx": idx, "calle": self._pol_calle_de(x, y), "tramo": "", "roto": False, "agentes": False, "t_fin": 1e18, "avisos": [],
                     "t_choque": -99.0, "salida": l.id, "destino": destino, "avisado": False}
                c["canal"] = self.son("control_policia", bucle=True, xy=(x, y), ref=12, maxd=340, vol=0.85)
                self.pol_salidas[l.id] = c
                nombres.append(destino)
            if not self.pol_salidas:
                self.pol_salidas = {"_ninguna": {"x": -1e9, "y": -1e9, "roto": True, "canal": None, "salida": "_ninguna"}}
                return
            self.decir(AJ.frase("frases_salidas", localidad=self.mundo.nombre))
            self.pol_radio("radio_salidas", prioridad=True, localidad=self.mundo.nombre)
            return
        x, y = self.pos()
        for c in self.pol_salidas.values():
            if not c["roto"] and math.hypot(c["x"] - x, c["y"] - y) < 160:
                self._pol_control_paso(c)

    def salida_cortada(self, l):
        """Si la salida de la localidad está cortada por un control sin romper, lo que se dice; si no, una cadena vacía."""
        c = self.pol_salidas.get(l.id) if self.pol_salidas else None
        if c is None or c["roto"] or self.j.estrellas < AJ("salidas_nivel"):
            return ""
        return AJ.frase("frases_salida_cortada", salida=l.nombre)

    # ------------------------------------------------------------------ 2. bandas de pinchos
    def _pol_pinchos(self, dt):
        j = self.j
        b = self.pol_pinchos
        v = j.veh
        if b is not None:
            if v is None or not self._pol_coche() or self.t > b["t_fin"]:
                self.pol_pinchos = None
                return
            self._pol_pinchos_paso(b, v, dt)
            return
        if v is not None and pinchado_por_pinchos(v) and not self.modo_asistido() and abs(v.vel) > 5:
            v.rumbo = (v.rumbo + math.sin(self.t * 1.7) * AJ("pinchos_tiron") * dt) % 360      # en conducción libre, la rueda reventada tira
        if not self.cfg["controles_pinchos"] or j.estrellas < AJ("pinchos_nivel") or not self._pol_ciudad("controles") or not self._pol_coche() or abs(v.vel) < 5:
            return
        if not self._pol_toca("pinchos", "pinchos_cada_min", "pinchos_cada_max"):
            return
        self._pol_espera("pinchos", "pinchos_cada_min", "pinchos_cada_max")
        self.pol_tirar_pinchos()

    def pol_tirar_pinchos(self):
        """Una patrulla tira una banda de pinchos en tu carril, por delante."""
        v = self.j.veh
        r = self._pol_ruta(v) if v is not None else None
        if r is None:
            return None
        dist = AJ.entre("pinchos_distancia_min", "pinchos_distancia_max")
        pos = r["along"] + r["s"] * dist
        if not (5 < pos < r["largo"] - 5):
            return None
        lado = 1 if self.mundo.carril(r["tipo"], r["idx"], r["d"]) - r["idx"] * M.B > 0 else -1
        x, y = self._pol_xy(r, pos, lado * M.CARRIL)
        b = {"x": x, "y": y, "tipo": r["tipo"], "idx": r["idx"], "pos": pos, "s": r["s"], "lado": lado, "calle": r["calle"],
             "t_fin": self.t + AJ("pinchos_vida"), "antes": r["along"], "t_son": self.t + 2.0}
        self.pol_pinchos = b
        self.son("pinchos", xy=(x, y), ref=8, maxd=220)
        self.decir(AJ.frase("frases_pinchos", metros=M.metros(dist), calle=r["calle"]), prioridad="urgente")
        self.pol_radio("radio_pinchos", calle=r["calle"])
        return b

    def _pol_pinchos_paso(self, b, v, dt):
        if b["tipo"] == "V":
            along, lat = v.y, v.x - b["idx"] * M.B
        else:
            along, lat = v.x, v.y - b["idx"] * M.B
        antes, b["antes"] = b["antes"], along
        en_la_calle = abs(lat) <= M.ACERA + 1
        if en_la_calle and (antes - b["pos"]) * (along - b["pos"]) <= 0 and antes != along:
            if lat * b["lado"] > -1.0:                           # por su carril: los pisa
                self.pol_pinchos = None
                self._pol_pisar(v, b)
                return
        if not en_la_calle or (along - b["pos"]) * b["s"] > 20:   # ya los has dejado atrás, o te has ido por otra calle
            self.pol_pinchos = None
            return
        if self.t >= b["t_son"] and math.hypot(b["x"] - v.x, b["y"] - v.y) < 160:
            b["t_son"] = self.t + 2.0
            self.son("pinchos", xy=(b["x"], b["y"]), ref=6, maxd=180, vol=0.55)

    def _pol_pisar(self, v, b):
        from . import sistemas
        prob = max(0.0, AJ("pinchos_prob") / 100.0) * sistemas.factor_pinchazo(v)
        if random.random() < prob:
            v.pinchada = True
            v.pinchos = True
            self.son("pinchazo", xy=(v.x, v.y))
            self.app.vibrar(1.0, 0.6, 400)
            self.j.stats["pinchazos_policia"] = self.j.stats.get("pinchazos_policia", 0) + 1
            self.decir(AJ.frase("frases_pinchos_revienta"), prioridad="urgente")
            self.pol_radio("radio_pinchos_ok", prioridad=True, calle=b["calle"])
        else:
            self.son("pinchos", xy=(v.x, v.y), vol=0.6)
            self.decir(AJ.frase("frases_pinchos_aguanta"))

    # ------------------------------------------------------------------ 3. el perro policía
    def _pol_perro(self, dt):
        j = self.j
        d = self.pol_perro
        if d is not None:
            if d.muerto or d not in self.personas:
                self.pol_perro = None
                return
            self._pol_perro_paso(d, dt)
            return
        if not self.cfg["perros_policia"] or j.estrellas < AJ("perro_nivel") or j.veh or not self._pol_ciudad("perros") or self.nadando or self.rendido:
            return
        if not self._pol_toca("perro", "perro_llega_min", "perro_llega_max"):
            return
        self._pol_espera("perro", "perro_vuelve")
        self.pol_soltar_perro()

    def pol_soltar_perro(self):
        """La policía suelta un perro: sale de donde estén sus agentes, o a unos cincuenta metros."""
        x, y = self.pos()
        tope = max(5.0, min(AJ("perro_distancia") * 1.5, AJ("perro_pierde") - 5))      # que no salga ya tan lejos que te haya perdido
        agentes = [p for p in self.personas if p.tipo == "policia" and not p.muerto and 15 < p.dist(x, y) < tope]
        ox = oy = None
        if agentes:
            a = min(agentes, key=lambda p: p.dist(x, y))
            ox, oy = a.x, a.y
        else:
            dist = min(AJ("perro_distancia"), tope)
            for _ in range(16):
                ang = random.uniform(0, 2 * math.pi)
                px, py = x + math.sin(ang) * dist, y + math.cos(ang) * dist
                if self.mundo.transitable(px, py):
                    ox, oy = px, py
                    break
            if ox is None:
                ox, oy = self.mundo.punto_libre(x + dist, y)
                if math.hypot(ox - x, oy - y) > tope:
                    ox, oy = self.mundo.punto_libre(x, y)
        nombre = random.choice(AJ.lista("nombres_perro"))
        d = Persona("perro_policia", ox, oy, tr('{nombre}, perro policía').format(nombre=nombre))
        d.perro_nombre = nombre
        d.salud = float(AJ("perro_salud"))
        d.hostil = d.activo = True
        d.estado = "ataca"
        d.arma = None
        d.t_voz = 0.0
        d.t_caza = 0.0
        d.t_muerde = 0.0
        d.t_come = 0.0
        d.cansado = False
        d.probo_pienso = False
        d.herido = False
        self.personas.append(d)
        self.pol_perro = d
        self.son("ladrido", xy=(ox, oy), ref=6, maxd=160, tono=0.72)
        self.app.vibrar(0.4, 0.4, 200)
        self.decir(AJ.frase("frases_perro", perro=nombre, situar=self.situar(ox, oy, tr("Viene"))), prioridad="urgente")
        self.pol_radio("radio_perro", prioridad=True, perro=nombre, calle=self._pol_calle_de(x, y))
        return d

    def _pol_perder_perro(self, texto):
        d = self.pol_perro
        self.pol_perro = None
        if d is not None and d in self.personas:
            self.personas.remove(d)
        if self.objetivo is d:
            self.objetivo = None
        self._pol_espera("perro", "perro_vuelve")
        if texto:
            self.decir(texto)
        self.pol_radio("radio_perro_pierde")

    def _pol_perro_paso(self, d, dt):
        j = self.j
        px, py = self.pos()
        dist = d.dist(px, py)
        nombre = d.perro_nombre
        if self.nadando:
            self._pol_perder_perro(AJ.frase("frases_perro_pierde", perro=nombre))
            return
        if dist > AJ("perro_pierde"):
            self._pol_perder_perro(AJ.frase("frases_perro_pierde", perro=nombre))
            return
        if d.t_come > 0:                                         # entretenido con el pienso
            d.t_come -= dt
            if d.t_come <= 0:
                self._pol_perder_perro(AJ.frase("frases_perro_pierde", perro=nombre))
            return
        if getattr(d, "t_gas", 0) > 0:                          # con la aturdidora o el espray, se queda quieto (combate_mas.py)
            return
        d.t_caza += dt
        if not d.cansado and d.t_caza >= AJ("perro_aguante"):
            d.cansado = True
            self.decir(AJ.frase("frases_perro_cansado", perro=nombre), prioridad="secundario")
        vel = AJ("perro_vel_cansado") if d.cansado else AJ("perro_vel")
        if self.rendido:                                         # con las manos arriba, se sienta y espera a los agentes
            vel = 0.0
        if dist > 1.2 and vel > 0:
            self._andar_hacia(d, px, py, vel, dt)
            d.t_paso -= dt
            if d.t_paso <= 0 and dist < 35:
                d.t_paso = 0.2
                self.son("paso_hierba0", xy=(d.x, d.y), ref=2, maxd=30, vol=0.6, tono=1.25)
        d.t_voz -= dt
        if d.t_voz <= 0:
            d.t_voz = random.uniform(0.7, 1.5) if dist < 25 else random.uniform(1.2, 2.3)
            self.son("ladrido", xy=(d.x, d.y), ref=6, maxd=160, vol=1.0, tono=random.uniform(0.68, 0.78) * (0.92 if d.cansado else 1.0))
        if dist >= 1.6 or j.veh or self.rendido or self.t < d.t_muerde:
            return
        if j.objetos.get("pienso") and not d.probo_pienso:      # lleva pienso: a lo mejor se para a comérselo
            d.probo_pienso = True
            if random.random() * 100 < AJ("perro_pienso"):
                j.objetos["pienso"] -= 1
                d.t_come = float(AJ("perro_come"))
                self.decir(AJ.frase("frases_perro_pienso", perro=nombre))
                return
        d.t_muerde = self.t + AJ("perro_muerde_cada")
        self.son("mordisco", xy=(d.x, d.y), ref=3, maxd=40)
        self.app.vibrar(0.9, 0.9, 300)
        self.t_evasion = 0.0
        self.pol_t_frenado = self.t + AJ("perro_frena_seg")
        if random.random() * 100 < AJ("perro_derriba"):
            self.pol_t_derribado = self.t + AJ("perro_derribo_seg")
            self.decir(AJ.frase("frases_perro_derriba", perro=nombre), prioridad="urgente")
        else:
            self.decir(AJ.frase("frases_perro_muerde", perro=nombre))
        if AJ("perro_dano") > 0:
            self.danar_jugador(AJ("perro_dano"), (d.x, d.y))

    def danar_perro_policia(self, d, dano):
        """Le das al perro policía: es delito, y se queja con un gañido."""
        if d.muerto:
            return
        d.salud -= dano
        self.son("ladrido", xy=(d.x, d.y), ref=5, maxd=60, vol=0.9, tono=1.8)
        if not d.herido and AJ("perro_busqueda") > 0:
            d.herido = True
            self.delito(AJ("perro_busqueda"), tr("herir a un perro policía"), siempre=True)
        if d.salud > 0:
            return
        d.muerto = True
        d.t_estado = self.t
        self.pol_perro = None
        self._pol_espera("perro", "perro_vuelve")
        if self.objetivo is d:
            self.objetivo = None
        self.decir(AJ.frase("frases_perro_abatido", perro=d.perro_nombre))

    # ------------------------------------------------------------------ 4. unidades especiales
    def _pol_especiales(self):
        j = self.j
        if not self.cfg["unidades_especiales"] or j.estrellas < AJ("especial_nivel") or not self._pol_ciudad("especiales"):
            self.pol_t.pop("especial", None)
            return
        if not self._pol_toca("especial", "especial_primero"):
            return
        self._pol_espera("especial", "especial_cada")
        vivos = sum(1 for v in self.vehiculos if getattr(v, "especial", False) and not v.muerto)
        if vivos >= AJ.entero("especial_max"):
            return
        from .combate import PATRULLAS
        if sum(1 for v in self.vehiculos if v.ia == "policia" and not v.muerto) >= PATRULLAS.get(j.estrellas, 4):
            self.pol_t["especial"] = self.t + 3.0                # no llegan en tropel: en cuanto quede un hueco entre las patrullas
            return
        self.pol_unidad_especial()

    def pol_unidad_especial(self):
        """Llega un furgón blindado con agentes muy armados: sale de un tipo de enemigo de los datos y aguanta mucho más."""
        x, y = self.pos()
        pos = self._punto_llegada(x, y)
        if pos is None:
            return None
        tipos = [t for t in AJ.lista("tipos_especial") if G.tipo_enemigo(t)]
        e = G.enemigo({"clase": random.choice(tipos)}) if tipos else G.agentes_nivel(5)
        modelo = self.modelos.get(e["vehiculo"]) or self.modelos.get("furgon_asalto") or self.modelos["patrulla"]
        v = Vehiculo(modelo, pos[0], pos[1], pos[2], "policia")
        v.agentes = e
        v.ocupado = v.hostil = True
        v.especial = True
        v.vel = 12.0
        v.nombre = random.choice(AJ.lista("nombres_especial"))
        v.salud = v.salud_max = float(modelo["salud"]) * max(0.1, AJ("especial_blindaje") / 100.0)
        self.vehiculos.append(v)
        self.son("notificacion", cat="interfaz")
        self.decir(AJ.frase("frases_especial", nombre=v.nombre, situar=self.situar(v.x, v.y, tr("Viene"))))
        self.pol_radio("radio_especial", prioridad=True, calle=self._pol_calle_de(x, y))
        return v

    def _pol_lanchas(self, dt):
        j = self.j
        self.pol_lanchas = [v for v in self.pol_lanchas if not v.muerto and v in self.vehiculos]
        en_mar = self.mundo.tipo == "mar"
        vale = self.cfg["unidades_especiales"] and en_mar and j.estrellas >= AJ("lancha_nivel")
        for v in list(self.pol_lanchas):
            if not vale or v.dist(*self.pos()) > 800:
                self.quitar_vehiculo(v)
                self.pol_lanchas.remove(v)
                continue
            self._pol_lancha_paso(v, dt)
        if not vale or not j.veh:
            if not vale:
                self.pol_t.pop("lancha", None)
            return
        if not self._pol_toca("lancha", "lancha_primero"):
            return
        self._pol_espera("lancha", "lancha_cada")
        if len(self.pol_lanchas) < AJ.entero("lancha_max"):
            self.pol_lancha()

    def pol_lancha(self):
        """Sale una lancha de la policía a por ti, por el mar."""
        x, y = self.pos()
        modelo = next((self.modelos[m] for m in AJ.lista("lancha_modelos") if m in self.modelos), None)
        if modelo is None:
            return None
        ang = random.uniform(0, 2 * math.pi)
        lx, ly = self.mundo.punto_libre(x + math.sin(ang) * AJ("lancha_distancia"), y + math.cos(ang) * AJ("lancha_distancia"))
        v = Vehiculo(modelo, lx, ly, 0, "lancha_policia")
        v.nombre = random.choice(AJ.lista("nombres_lancha"))
        v.hostil = v.ocupado = True
        v.salud = v.salud_max = float(AJ("lancha_salud"))
        v.rumbo = M.rumbo_a(x - lx, y - ly)
        v.vel = 10.0
        v.t_disparo = 2.0
        v.canal = self.son(modelo.get("motor", "motor_lancha"), bucle=True, xy=(lx, ly), ref=10, maxd=320, vol=0.8)
        v.sirena = self.son("sirena", bucle=True, xy=(lx, ly), ref=14, maxd=320, vol=0.7)
        self.vehiculos.append(v)
        self.pol_lanchas.append(v)
        self.son("notificacion", cat="interfaz")
        self.decir(AJ.frase("frases_lancha", nombre=v.nombre, situar=self.situar(lx, ly, tr("Viene"))), prioridad="urgente")
        self.pol_radio("radio_lancha", prioridad=True, donde=self.mundo.describir(x, y))
        return v

    def _pol_lancha_paso(self, v, dt):
        j = self.j
        px, py = self.pos()
        d = v.dist(px, py)
        desv = M.norm180(M.rumbo_a(px - v.x, py - v.y) - v.rumbo)
        v.rumbo = (v.rumbo + max(-70 * dt, min(70 * dt, desv))) % 360
        meta = AJ("lancha_vel") if d > 15 else max(4.0, abs(j.veh.vel) if j.veh else 4.0)
        v.vel += max(-6 * dt, min(6 * dt, meta - v.vel))
        rad = math.radians(v.rumbo)
        nx, ny = v.x + math.sin(rad) * v.vel * dt, v.y + math.cos(rad) * v.vel * dt
        if self.mundo.transitable(nx, ny):
            v.x, v.y = nx, ny
        else:
            v.rumbo = (v.rumbo + 90) % 360
        for c in (v.canal, v.sirena):
            if c is not None:
                c.mover(v.x, v.y)
        if v.canal is not None:
            v.canal.tono(v.modelo["tono"] * (0.7 + v.vel / 20.0))
        if j.veh and d < 5 and self.t > v.t_choque:              # te embiste
            v.t_choque = self.t + 2.5
            self.son("choque_leve", xy=(v.x, v.y))
            self.danar_vehiculo(j.veh, 6)
            v.vel *= 0.5
        if d > AJ("lancha_alcance") or self.rendido:            # con las manos arriba, no disparan
            return
        v.t_disparo -= dt
        if v.t_disparo > 0:
            return
        v.t_disparo = AJ("lancha_disparo_cada") + random.uniform(0, 0.8)
        arma = self.armas_d.get("subfusil") or self.armas_d.get("pistola") or {}
        self.son(arma.get("sonido", "disparo_subfusil"), xy=(v.x, v.y), ref=14, maxd=220, vol=0.9)
        if random.random() < max(0.0, AJ("lancha_punteria") / 100.0) * (1.0 - 0.6 * d / max(1.0, AJ("lancha_alcance"))):
            if j.veh:
                self.son("bala_impacto", vol=0.6)
                self.danar_vehiculo(j.veh, AJ("lancha_dano"))
            else:
                self.danar_jugador(AJ("lancha_dano") * 0.6, (v.x, v.y))
        else:
            self.son("bala_silbido", pan=random.uniform(-0.9, 0.9), vol=0.5)

    # ------------------------------------------------------------------ 5. la radio de la policía
    def pol_radio_oye(self):
        """¿Oyes la radio de la policía? Con un escáner encima, o en un vehículo de la policía robado (sin escáner): los de
        la lista de la radio y los que lleva la policía de los datos en sus patrullas. En el de tu turno de agente, no."""
        if not self.cfg["radio_policia"] or self.de_servicio():
            return False
        j = self.j
        if j.objetos.get("escaner"):
            return True
        return bool(j.veh and j.veh.modelo.get("id") in vehiculos_con_radio())

    def _pol_radio_sin_unidades(self):
        """Donde la policía no puede salir, la radio no cuenta una persecución: dice una vez que no hay unidades, y calla."""
        if self.pol_sin_unidades == self.mundo.id:
            return False
        self.pol_sin_unidades = self.mundo.id
        texto = AJ.frase("radio_sin_unidades", jurisdiccion=PM.jurisdiccion(self.mundo), localidad=self.mundo.nombre)
        if not texto:
            return False
        self.pol_t_radio = self.t
        self.son("emisora", cat="interfaz", vol=0.75)
        self.decir(tr("Radio: ") + texto, canal="policia")
        return True

    def pol_radio(self, clave, prioridad=False, **huecos):
        """Lo que se oye por la radio de la policía, si la oyes: el chasquido de la emisora y la frase, que dice el lector.
        Sin prioridad, no pisa a lo último que se dijo por ella. Devuelve si se ha dicho."""
        if not self.j.estrellas or not self.pol_radio_oye():
            return False
        if not self.pol_actua():                                # aquí no hay policía que pueda perseguirte
            return self._pol_radio_sin_unidades()
        if not prioridad and self.t - self.pol_t_radio < AJ("radio_hueco"):
            return False
        u = random.randint(10, 99)
        texto = AJ.frase(clave, unidad=u, unidad2=u + random.randint(1, 9), **huecos)
        if not texto:
            return False
        self.pol_t_radio = self.t
        self.son("emisora", cat="interfaz", vol=0.75)
        self.decir(tr("Radio: ") + texto, canal="policia")
        return True

    def color_vehiculo(self, v):
        """El color de un vehículo, para la radio: se elige una vez y no cambia hasta que lo pintas."""
        if not getattr(v, "color", None):
            v.color = random.choice(AJ.lista("colores"))
        return v.color

    def pol_hay_contacto(self):
        x, y = self.pos()
        return any(p.tipo == "policia" and not p.muerto and p.dist(x, y) < 70 for p in self.personas) or \
            any(self.es_patrulla(v) and not v.muerto and v.dist(x, y) < 90 for v in self.vehiculos) or \
            self.heli_te_tiene() or self.pol_contacto(x, y)

    def pol_radio_describir(self, prioridad=False):
        """La radio cuenta dónde te ven: tu vehículo y su color o tu ropa, hacia dónde vas y por qué calle."""
        j = self.j
        x, y = self.pos()
        m = self.mundo
        calle = self._pol_calle_de(x, y)
        antes, self.pol_ultimo = self.pol_ultimo, (x, y)
        if not self.pol_hay_contacto() and not prioridad:
            if self.pol_contacto_dicho:
                return False
            self.pol_contacto_dicho = True
            return self.pol_radio("radio_sin_contacto", calle=calle)
        self.pol_contacto_dicho = False
        v = j.veh
        if m.tipo == "mar":
            return self.pol_radio("radio_mar", prioridad, vehiculo=(v.modelo["nombre"] if v else tr("nadando")), donde=m.describir(x, y))
        if v is not None and abs(v.vel) > 1.5:
            rumbo = M.NOMBRE_DIR[v.dir] if self.modo_asistido() else M.cardinal(v.rumbo)
            return self.pol_radio("radio_vehiculo", prioridad, vehiculo=v.modelo["nombre"], color=self.color_vehiculo(v), dir=rumbo, calle=calle)
        if v is None and antes is not None and math.hypot(x - antes[0], y - antes[1]) > 4:
            return self.pol_radio("radio_pie", prioridad, ropa=vestuario.ropa_txt(self), dir=M.cardinal(M.rumbo_a(x - antes[0], y - antes[1])), calle=calle)
        return self.pol_radio("radio_quieto", prioridad, calle=calle)

    def pol_nivel_sube(self, n):
        """Sube el nivel de búsqueda: la radio da tu descripción en el acto."""
        self.pol_contacto_dicho = False
        self.pol_t["radio"] = self.t + AJ.entre("radio_cada_min", "radio_cada_max")
        self.pol_radio_describir(prioridad=True)

    def pol_perdido(self):
        """Te han perdido: la radio lo dice (antes de que el nivel se ponga a cero)."""
        self.pol_radio("radio_perdido", prioridad=True)

    def _pol_radio(self, dt):
        if not self.pol_radio_oye():
            return
        if not self._pol_toca("radio", "radio_cada_min", "radio_cada_max"):
            return
        self._pol_espera("radio", "radio_cada_min", "radio_cada_max")
        self.pol_radio_describir()
