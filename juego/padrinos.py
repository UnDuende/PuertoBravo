"""Los padrinos y madrinas de tus ceremonias (propuesta en el foro).

Para tu boda, para el bautizo o la fiesta de bienvenida de cada hijo y para renovar los votos cuando lleváis años casados,
eliges a tus padrinos y madrinas entre la gente que más te quiere: tus conocidos con bastante amistad y las personas de
tu vida social con bastante confianza (nunca tu pareja ni tu ex). Hasta dos por ceremonia.

Que se lo pidas les honra: la amistad o la confianza sube al momento. Y el día de la ceremonia están a vuestro lado, y
os une más todavía. Las ceremonias de tus hijos y la renovación de los votos se viven por partes, con su sonido, y cuestan
lo que digan los datos; la boda es la de siempre (sencilla o por la iglesia), con tus padrinos.

Dónde: en la ficha de tu pareja (Vida social), los padrinos de la boda cuando estáis prometidos, y la renovación de los
votos cuando estáis casados; en la ficha de cada hijo, sus padrinos y su ceremonia.

Las ceremonias y los números, en data/datos/relaciones.json (ceremonias y ajuste_padrinos), editables en el editor de
mods. Opción «Padrinos y madrinas de tus ceremonias». Subsistema p.sis.padrinos; lo suyo, en j.padrinos. Solo sin conexión
y con la vida sentimental.
"""
from . import relaciones_comun as RC
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_padrinos", {
    "amistad_minima": 30, "afinidad_minima": 35, "maximo": 2, "elegido_amistad": 10, "elegido_afinidad": 6, "elegido_animo": 2,
    "boda_amistad": 8, "boda_afinidad": 5, "boda_animo": 5,
}, {
    "frases_elegido": [tr("Se lo dices a {n}. Se queda sin palabras un segundo y luego te abraza: «Será un honor.»")],
    "frases_quitado": [tr("Le dices a {n} que al final no será {papel}. Lo entiende, pero se le nota la desilusión.")],
    "frases_boda": [tr("En la boda, a vuestro lado todo el día: {padrinos}. Los anillos, las fotos y un discurso que hace llorar a medio salón.")],
}, cero=("amistad_minima", "afinidad_minima", "elegido_amistad", "elegido_afinidad", "elegido_animo", "boda_amistad", "boda_afinidad", "boda_animo"))


def activo(p):
    return bool(p.cfg["padrinos"]) and not getattr(p, "en_servidor", False) and p.vida_sentimental()


def _n(v, defecto=0):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return defecto


def papel(c):
    return tr("su madrina") if c.get("genero") == "m" else tr("su padrino")


def _clave_conocido(k):
    return f"{k.get('nombre', '')}|{k.get('oficio', '')}"


def candidatos(p, fuera=()):
    """Quien puede ser padrino o madrina: tus conocidos con bastante amistad y la gente de tu vida social con bastante
    confianza, sin tu pareja ni tus ex (ni quien diga `fuera`)."""
    j = p.j
    out = []
    for k in j.conocidos:
        if isinstance(k, dict) and k.get("nombre") and _n(k.get("amistad")) >= AJ("amistad_minima"):
            out.append({"tipo": "c", "ref": _clave_conocido(k), "nombre": k["nombre"], "genero": k.get("genero", "h")})
    for pid, r in j.relaciones.items():
        if pid == j.pareja or pid in fuera or not isinstance(r, dict) or r.get("estado") == "ex" or r.get("afinidad", 0) < AJ("afinidad_minima"):
            continue
        pers = p.persona_social(pid)
        if pers is not None:
            out.append({"tipo": "s", "ref": pid, "nombre": pers["nombre"], "genero": pers.get("genero", "h")})
    return out


def nombres(lista):
    return tr(" y ").join(c["nombre"] for c in lista) if lista else tr("la familia")


@registrar
class Padrinos(Subsistema):
    nombre = "padrinos"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        self._t = 0.0

    @property
    def st(self):
        return self.j.padrinos

    def de(self, clave):
        lista = self.st.elegidos.get(clave)
        return [c for c in lista if isinstance(c, dict)] if isinstance(lista, list) else []

    def premiar(self, c, amistad, afinidad):
        p = self.p
        if c.get("tipo") == "c":
            k = next((x for x in p.j.conocidos if isinstance(x, dict) and _clave_conocido(x) == c.get("ref")), None)
            if k is not None:
                k["amistad"] = max(0, min(100, _n(k.get("amistad")) + int(amistad)))
        elif c.get("ref") in p.j.relaciones:
            p.sumar_afinidad(c["ref"], int(afinidad))

    def elegir(self, clave, c):
        lista = self.de(clave)
        if any(x["ref"] == c["ref"] for x in lista):
            lista = [x for x in lista if x["ref"] != c["ref"]]
            self.st.elegidos[clave] = lista
            self.premiar(c, -AJ("elegido_amistad"), -AJ("elegido_afinidad"))
            return RC.frase(AJ.lista("frases_quitado"), c, papel=papel(c))
        if len(lista) >= AJ.entero("maximo"):
            return tr("Ya tienes {n} padrinos para esta ceremonia. Quita antes a alguien.").format(n=AJ.entero("maximo"))
        lista.append(dict(c))
        self.st.elegidos[clave] = lista
        self.premiar(c, AJ("elegido_amistad"), AJ("elegido_afinidad"))
        self.p.cambiar_animo(AJ("elegido_animo"))
        self.p.son("afinidad_sube", cat="interfaz")
        return RC.frase(AJ.lista("frases_elegido"), c)

    # ------------------------------------------------------------------ la boda: tus padrinos, el día de la boda
    def _al_tiempo(self, minutos=0, dt=0.0):
        self._t -= dt or 0.0
        if self._t > 0:
            return
        self._t = 2.0
        p, j = self.p, self.j
        if not j.pareja or not activo(p):
            return
        clave = "boda:" + j.pareja
        r = j.relaciones.get(j.pareja)
        if clave in self.st.celebradas or not self.de(clave) or not isinstance(r, dict) or r.get("compromiso") != "casados":
            return
        if p.app.pila and p.app.pila[-1] is not p:
            return                                               # la ceremonia de la boda aún está en marcha
        self.st.celebradas.append(clave)
        lista = self.de(clave)
        for c in lista:
            self.premiar(c, AJ("boda_amistad"), AJ("boda_afinidad"))
        p.cambiar_animo(AJ("boda_animo"))
        p.son("aplausos", cat="interfaz", vol=0.6)
        p.decir(RC.frase(AJ.lista("frases_boda"), None, padrinos=nombres(lista)))

    # ------------------------------------------------------------------ las ceremonias
    def celebrar(self, clave, cer, sujeto, pid_pareja=None, al_acabar=None):
        """La ceremonia `cer` (de los datos), para un hijo o para tu pareja (`sujeto`, con {n}). Se paga al empezar."""
        from .menus_iglesia import Ceremonia
        p = self.p
        hecha = f"{clave}:{cer['id']}"
        if hecha in self.st.celebradas:
            return False
        precio = _n(cer.get("precio"))
        if precio and not p.pagar_sin_fiar(precio):
            return False
        lista = self.de(clave)
        e = Ceremonia(p, RC.frase([tr("{ceremonia} de {n}")], sujeto, ceremonia=cer.get("nombre", "")) if cer.get("para") == "hijo"
                      else str(cer.get("nombre", "")), al_acabar=al_acabar)
        sonidos = ("campanas_misa", "organo", "boda_arroz") if cer.get("religiosa") else ("puerta_entrar", "aplausos", "risas_publico")
        for k, linea in enumerate(cer.get("frases") or []):
            e.paso(0.5 if k == 0 else 1.0, cer.get("nombre", ""),
                   lambda linea=linea, k=k: (e.son(sonidos[k % len(sonidos)], vol=0.6), e.decir(RC.frase([linea], sujeto, padrinos=nombres(lista)))))

        def fin():
            self.st.celebradas.append(hecha)
            for c in lista:
                self.premiar(c, _n(cer.get("amistad"), 8), _n(cer.get("amistad"), 8) // 2)
            if pid_pareja and pid_pareja in p.j.relaciones:
                p.sumar_afinidad(pid_pareja, _n(cer.get("afinidad"), 5))
            p.cambiar_animo(_n(cer.get("animo"), 5))
            p.j.stats["ceremonias"] = p.j.stats.get("ceremonias", 0) + 1
            if _n(cer.get("horas")):
                p.pasar_horas(_n(cer.get("horas")))
        e.paso(1.0, tr("el final"), fin)
        p.app.abrir(e)
        return True

    def _menu_elegir(self, clave, titulo, fuera, refrescar):
        p = self.p
        app = p.app

        def ops():
            lista = self.de(clave)
            elegidos = {c["ref"] for c in lista}
            out = []
            for c in candidatos(p, fuera):
                ya = c["ref"] in elegidos
                out.append(Opcion((tr("{n}: lo es. Intro para quitarle") if ya else tr("{n}: elegirle")).format(n=c["nombre"]),
                                  (lambda c=c: (app.decir(self.elegir(clave, c), True), m.refrescar(False), refrescar())),
                                  ayuda=tr("Que se lo pidas le honra y os une. Hasta {n} por ceremonia.").format(n=AJ.entero("maximo"))))
            for c in lista:
                if c["ref"] not in {x["ref"] for x in candidatos(p, fuera)}:
                    out.append(Opcion(tr("{n}: lo es. Intro para quitarle").format(n=c["nombre"]),
                                      (lambda c=c: (app.decir(self.elegir(clave, c), True), m.refrescar(False), refrescar())),
                                      ayuda=tr("Ya no hay tanta confianza, pero sigue siéndolo hasta que le quites.")))
            if not out:
                out.append(Opcion(tr("Aún no tienes a nadie tan cercano. Cuida a tus conocidos y a la gente de tu vida social"),
                                  ayuda=tr("Hace falta un conocido con bastante amistad o alguien de tu vida social con bastante confianza.")))
            return out + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        m = Menu(app, titulo, ops)
        app.abrir(m)

    def _opcion_elegir(self, clave, titulo, fuera, refrescar):
        return Opcion(lambda: tr("{titulo}: {quien}").format(titulo=titulo, quien=nombres(self.de(clave)) if self.de(clave) else tr("sin elegir")),
                      lambda: self._menu_elegir(clave, titulo, fuera, refrescar),
                      ayuda=tr("Eliges a tus padrinos y madrinas entre tus conocidos con más amistad y la gente de tu vida social con más confianza, hasta {n}. "
                               "Pedírselo les honra, y el día de la ceremonia os une más.").format(n=AJ.entero("maximo")))

    def opciones_pareja(self, pid, pers, refrescar):
        """En la ficha de tu pareja: los padrinos de la boda (prometidos) o la renovación de los votos (casados)."""
        p = self.p
        if not activo(p) or p.j.pareja != pid:
            return []
        comp = p.relacion(pid).get("compromiso", "")
        if comp == "prometidos":
            return [self._opcion_elegir("boda:" + pid, tr("Padrinos de la boda"), (pid,), refrescar)]
        if comp != "casados":
            return []
        ops = []
        clave = "votos:" + pid
        for cer in RC.datos(p, "ceremonias"):
            if cer.get("para") != "casados" or f"{clave}:{cer['id']}" in self.st.celebradas:
                continue
            if not ops:
                ops.append(self._opcion_elegir(clave, tr("Padrinos de la renovación de los votos"), (pid,), refrescar))
            ops.append(Opcion(tr("{ceremonia}: {precio}").format(ceremonia=cer.get("nombre", ""), precio=euros(_n(cer.get("precio")))),
                              (lambda cer=cer: self.celebrar(clave, cer, pers, pid_pareja=pid, al_acabar=refrescar)),
                              ayuda=tr("Una ceremonia por partes con tus padrinos. Os une mucho, te sube el ánimo y pasan unas horas. Una vez.")))
        return ops

    def opciones_hijo(self, h, refrescar):
        """En la ficha de un hijo: sus padrinos y su ceremonia, una de las dos y una vez."""
        p = self.p
        if not activo(p) or p.fam_es_adulto(h) or not h.get("id"):
            return []
        clave = f"hijo:{h['id']}"
        cers = [c for c in RC.datos(p, "ceremonias") if c.get("para") == "hijo"]
        if not cers:
            return []
        hecha = next((c for c in cers if f"{clave}:{c['id']}" in self.st.celebradas), None)
        if hecha is not None:
            return [Opcion(RC.frase([tr("{ceremonia} de {n} ya se celebró, con {padrinos}")], h, ceremonia=hecha.get("nombre", ""), padrinos=nombres(self.de(clave))),
                           ayuda=tr("Sus padrinos y madrinas siguen siéndolo toda la vida."))]
        ops = [self._opcion_elegir(clave, RC.frase([tr("Padrinos de {n}")], h), (), refrescar)]
        for cer in cers:
            ops.append(Opcion(RC.frase([tr("Celebrar {ceremonia}: {precio}")], h, ceremonia=str(cer.get("nombre", "")).lower(), precio=euros(_n(cer.get("precio")))),
                              (lambda cer=cer: self.celebrar(clave, cer, h, pid_pareja=p.j.pareja or None, al_acabar=refrescar)),
                              ayuda=tr("Una ceremonia por partes para darle la bienvenida, con sus padrinos y vuestra gente. Os une, te sube el ánimo y pasan unas horas. "
                                       "Se celebra una, una vez.")))
        return ops


def opciones(si_no, depende):
    """La opción, en Vida, reputación y consecuencias (menus_opciones.py)."""
    return [si_no("padrinos", tr("Padrinos y madrinas de tus ceremonias"),
                  tr("Con sí, que es lo de serie, para tu boda, para el bautizo o la fiesta de bienvenida de cada hijo y para renovar los votos cuando estáis "
                     "casados, eliges hasta dos padrinos o madrinas entre tus conocidos con más amistad y la gente de tu vida social con más confianza. "
                     "Pedírselo les honra y, el día de la ceremonia, os une más. Se eligen en la ficha de tu pareja y en la de cada hijo. Con no, nada de esto."),
                  depende=depende)]
