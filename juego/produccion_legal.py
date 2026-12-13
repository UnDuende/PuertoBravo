"""La producción de tus plantas: una embotelladora, una cooperativa... que fabrican cada noche género para tus tiendas.

Cada planta de los datos (almacenes.json, sección produccion_legal) dice qué sección produce, cuántas unidades por noche y
lo que cuesta la materia prima, por ciento de lo que costaría comprar ese género hecho. Si la planta es tuya, cada
medianoche produce para tus tiendas de su localidad que venden esa sección: primero a sus estantes, hasta lo que cabe, y lo
que sobra al almacén de la localidad, si lo tienes. Lo que no cabe en ningún sitio, o no se puede pagar, no se produce: no
hay un depósito aparte ni producción gratis encima de lo que la planta ya da cada día. Se paga con la caja de la planta y,
si no llega, con la caja común (gestion_locales.py).

Subsistema p.sis.produccion; el último día que produjo cada planta, en j.almacenes. Con la opción «Producción de tus
plantas» en no, o sin la gestión de stock, no producen. Solo sin conexión.
"""
from . import almacenes_locales as alm
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

PRODUCCION = {}


def configurar(datos):
    """Las plantas de los datos y los mods que están en el mundo activo."""
    lugares = {l["id"] for m in datos.get("mapas", []) for l in m.get("lugares", []) if l.get("tipo") == "negocio"}
    PRODUCCION.clear()
    for ficha in datos.get("produccion_legal", []):
        try:
            ritmo, coste = int(ficha.get("ritmo", 0)), float(ficha.get("coste_pct", 0))
        except (TypeError, ValueError):
            continue
        if ficha.get("id") in lugares and isinstance(ficha.get("seccion"), str) and ficha["seccion"] and ritmo > 0 and 0 < coste <= 100:
            PRODUCCION[ficha["id"]] = {**ficha, "ritmo": ritmo, "coste_pct": coste}


@registrar
class Produccion(Subsistema):
    nombre = "produccion"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activa(self):
        return alm.activo(self.p) and bool(alm.cfg(self.p, "produccion_legal", True))

    def planta(self, l):
        """La ficha de la planta si es tuya y produce; None si no."""
        if l is None or not self.activa() or l.id not in self.p.j.propiedades:
            return None
        return PRODUCCION.get(l.id)

    def _destinos(self, l, sid):
        """Dónde cabe lo producido: [(local, estado, unidades)] en los estantes, y lo libre del almacén."""
        p = self.p
        estantes = []
        for local, estado in alm.locales_en(p, l.mapa):
            if any(s["id"] == sid for s, _ in alm.secciones(p, local, estado)) and not alm.con_llenado(p, local, sid):
                n = alm.hueco(p, local, estado, sid)
                if n > 0:
                    estantes.append((local, estado, n))
        almacen = alm.libre(p, l.mapa) if sid in alm.catalogo(p, l.mapa) else 0
        return estantes, almacen

    def producir(self, l, ficha, dia):
        """Produce lo de esta noche en una planta. Devuelve (unidades producidas, la frase que lo dice)."""
        p = self.p
        sid = ficha["seccion"]
        gen = alm.catalogo(p, l.mapa).get(sid)
        nombre = gen[0] if gen else ficha.get("nombre") or tr("su género")
        estantes, almacen = self._destinos(l, sid)
        cabe = sum(n for _, _, n in estantes) + almacen
        if not gen or cabe <= 0:
            return 0, tr("{planta} no produce esta noche: no hay sitio para {seccion} en tus tiendas ni en el almacén de la localidad.").format(
                planta=l.nombre, seccion=nombre)
        unidad = gen[1] * ficha["coste_pct"] / 100.0
        dinero = alm.caja_local(p, l.id) + int(p.j.almacenes.caja)
        n = min(int(ficha["ritmo"]), cabe, int(dinero // unidad) if unidad > 0 else cabe)
        if n <= 0:
            return 0, tr("{planta} no produce esta noche: no hay dinero para la materia prima en su caja ni en la caja común.").format(planta=l.nombre)
        coste = int(round(n * unidad))
        alm.cobrar(p, l.id, coste, dia)
        queda, a_estantes = n, 0
        for local, estado, hueco in estantes:
            mete = min(queda, hueco)
            genero = estado.setdefault("genero", {})
            genero[sid] = int(genero.get(sid, 0)) + mete
            queda -= mete
            a_estantes += mete
        a_almacen = alm.guardar(p, l.mapa, sid, queda) if queda else 0
        return n, tr("{planta} produce {n} unidades de {seccion} por {euros} de materia prima: {estantes} a los estantes de tus tiendas y {almacen} al almacén.").format(
            planta=l.nombre, n=n, seccion=nombre, euros=euros(coste), estantes=a_estantes, almacen=a_almacen)

    def _al_dia(self, dia):
        p, st = self.p, self.j.almacenes
        if not self.activa():
            return
        frases = []
        for lid in sorted(PRODUCCION):
            l = p.lugares.get(lid)
            ficha = self.planta(l)
            antes = st.produccion.get(lid) if isinstance(st.produccion.get(lid), dict) else {}
            if ficha is None or antes.get("dia") == dia:
                continue
            n, frase = self.producir(l, ficha, dia)
            st.produccion[lid] = {"dia": dia, "ok": n > 0}
            if n > 0 or antes.get("ok", True):
                frases.append(frase)                             # que no produce se dice una vez, no cada noche
        if frases:
            p.son("suministro_entrega", cat="interfaz", vol=0.6)
            for t in frases:
                p.decir(t)

    def opciones_lugar(self, l):
        """En el menú de la planta: qué produce y cómo, para leerlo con F1."""
        ficha = self.planta(l)
        if ficha is None:
            return []
        p = self.p
        gen = alm.catalogo(p, l.mapa).get(ficha["seccion"])
        nombre = gen[0] if gen else ficha.get("nombre") or tr("su género")
        texto = tr("Tu producción: hasta {n} unidades de {seccion} cada noche").format(n=ficha["ritmo"], seccion=nombre)
        ayuda = tr("Cada medianoche la planta fabrica {seccion} para tus tiendas de {localidad}: a sus estantes, hasta lo que cabe, y lo que sobra al almacén "
                   "de la localidad. La materia prima cuesta el {pct} por ciento de comprarlo hecho y se paga con la caja de la planta y la caja común. "
                   "Lo que no cabe o no se puede pagar no se produce. Se lleva en el móvil, en Gestión de stock de tus negocios.").format(
            seccion=nombre, localidad=alm.nombre_localidad(p, l.mapa), pct=int(ficha["coste_pct"]))
        return [Opcion(texto, lambda: p.app.decir(ayuda, True), ayuda=ayuda)]
