"""El cuaderno de campo: lo que tienes del campo, junto, y la trazabilidad de lo que vendes.

- No es otro almacén: cada cosa sigue donde está (el silo de la cooperativa y el almacén de la parcela, agronomia.py y
  trabajos_mundo.py; la cosecha de la granja, huerto.py; lo del ganado y lo que se aprovecha de él, ganaderia.py y
  ganado_aprovecha.py; la miel y la cera, apicultura.py; la madera y lo recogido en el monte, bosque.py y silvicultura.py; el
  marisco y la sal, litoral.py; lo elaborado, agroindustria.py). El cuaderno lo lee de cada sitio y lo dice junto, por origen, con la calidad que lleve.
- Cada venta del campo pasa por al_vender(): se apunta como un lote con su código, el día, lo vendido, lo cobrado y los
  sellos con los que salió (certificacion_campo.py, que sube el precio si los tienes). Se guardan los últimos lotes.
- Se lee en el móvil, en El campo. Llevar el cuaderno es lo que pide la cooperativa para dar los sellos.

Opción «El cuaderno de campo» (El campo, la caza y la pesca). En un servidor, en la capacidad «vida». Los números y las
frases, en trabajos_mundo.json (sección registro_productos) y en el editor. Subsistema p.sis.registro_productos; el
estado en j.registro_productos (estado_campo.py).
"""
from . import agroindustria, contenido, ganaderia, huerto
from . import trabajos_mundo as TM
from .agronomia import calidad_txt, nombre_cultivo
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("registro_productos", {"max_lotes": 30}, {
    "frases_vacio": [tr("En tu cuaderno de campo no hay nada: ni cosecha guardada, ni ganado que haya dado nada, ni madera, ni nada elaborado.")],
    "frases_sin_lotes": [tr("Todavía no has vendido nada del campo desde que llevas el cuaderno.")],
})


@registrar
class RegistroProductos(Subsistema):
    nombre = "registro_productos"

    @property
    def st(self):
        return self.j.registro_productos

    def si(self):
        return bool(self.p.cfg["registro_productos"]) and contenido.permite(self.p, "registro_productos")

    # ------------------------------------------------------------------ lo que tienes, por origen
    def existencias(self):
        """[(origen, [textos])] de lo que hay ahora, solo de los sitios que tienen algo."""
        p, sis = self.p, self.p.sis
        out = []
        if TM.activo(p):
            pa = p.parcela()
            if int(pa.get("kg", 0) or 0) > 0:
                out.append((tr("En el almacén de tu parcela"), [tr("{kg} kilos de {cultivo}").format(kg=int(pa["kg"]), cultivo=pa.get("kg_nombre", ""))]))
        if sis.agronomia.si() and sis.agronomia.lotes():
            out.append((tr("En el silo de la cooperativa"), [tr("{kg} kilos de {cultivo} {calidad}").format(kg=kg, cultivo=nombre_cultivo(i), calidad=calidad_txt(q))
                                                            for i, q, kg in sis.agronomia.lotes()]))
        if sis.huerto.si() or sis.huerto.si_frutales():
            cos = [tr("{kg} kilos de {producto}").format(kg=int(kg), producto=huerto.nombre_producto(k)) for k, kg in sorted((self.j.huerto.cosecha or {}).items()) if int(kg or 0) > 0]
            if cos:
                out.append((tr("Guardado en tu granja, del huerto y los frutales"), cos))
        if sis.ganaderia.activa():
            g = self.j.ganaderia
            gan = [ganaderia.producto_txt(sp, float(g.productos.get(sp["id"], 0) or 0)) for sp in ganaderia.ESPECIES
                   if sp.get("producto") and float((g.productos or {}).get(sp["id"], 0) or 0) > 0]
            gan += [ganaderia.kilos(float(g.carne.get(sp["id"], 0) or 0), sp.get("carne") or tr("carne")) for sp in ganaderia.ESPECIES
                    if float((g.carne or {}).get(sp["id"], 0) or 0) > 0]
            sub = sis.ganado_aprovecha.subproductos_txt()          # pieles, perniles, sebo y plumas (ganado_aprovecha.py)
            gan += [sub] if sub else []
            gan += [ganaderia.kilos(float(g.compost), tr("compost"))] if float(g.compost or 0) >= 1 else []
            if gan:
                out.append((tr("De tu ganado"), gan))
        if sis.apicultura.si():
            col = [ganaderia.kilos(sis.apicultura.existencias(k), nombre) for k, nombre in (("miel", tr("miel")), ("cera", tr("cera")))
                   if sis.apicultura.existencias(k) > 0]
            if col:
                out.append((tr("De tus colmenas"), col))
        if sis.bosque.si():
            b = self.j.bosque
            troncos, tablones = sum(float(v or 0) for v in (b.troncos or {}).values()), sum(float(v or 0) for v in (b.tablones or {}).values())
            mad = ([tr("{kg} kilos de madera en troncos").format(kg=int(round(troncos)))] if troncos >= 1 else []) + \
                  ([tr("{kg} kilos de tablones").format(kg=int(round(tablones)))] if tablones >= 1 else [])
            if mad:
                out.append((tr("De tu bosque"), mad))
        if sis.silvicultura.si():
            silv = sis.silvicultura.lista_txt()      # lo recogido en el monte y lo elaborado con ello
            if silv:
                out.append((tr("Lo recogido en tu bosque"), silv))
        if sis.litoral.si():
            lit = sis.litoral.lista_txt()           # el marisco, las algas, la sal y lo elaborado
            if lit:
                out.append((tr("Del litoral"), lit))
        if sis.agroindustria.si():
            ela = [agroindustria.unidades_txt(r, self.j.agroindustria.producto.get(r["id"], 0)) for r in agroindustria.RECETAS
                   if int((self.j.agroindustria.producto or {}).get(r["id"], 0) or 0) > 0]
            if ela:
                out.append((tr("Elaborado en tu obrador"), ela))
        return out

    def existencias_txt(self):
        ex = self.existencias()
        if not ex:
            return AJ.frase("frases_vacio")
        return " ".join(tr("{origen}: {lista}.").format(origen=o, lista=", ".join(lista)) for o, lista in ex)

    # ------------------------------------------------------------------ la trazabilidad
    def al_vender(self, origen, que, total):
        """Cada venta del campo pasa por aquí: los sellos que tengas para ese origen suben el precio, y se apunta el lote
        en el cuaderno. Devuelve lo que se cobra de verdad. `origen`: parcela, silo, pedido, huerto, obrador, ganado, colmenas, madera,
        bosque, litoral, maquinaria (el alquiler), restaurante o cata (despensa_campo.py)."""
        cert = self.p.sis.certificacion_campo
        sellos = cert.sellos(origen)
        total = int(round(max(0, int(total)) * cert.factor(sellos)))
        if self.si() and total > 0:
            st = self.st
            n = int(st.contador or 0) + 1
            st.contador = n
            lote = {"codigo": f"{int(self.p.dia):03d}-{n:04d}", "dia": int(self.p.dia), "origen": origen, "que": str(que), "euros": total, "sellos": list(sellos)}
            st.lotes = (list(st.lotes or []) + [lote])[-max(1, AJ.entero("max_lotes")):]
            stats = dict(st.stats or {})
            stats[origen] = int(stats.get(origen, 0) or 0) + total
            st.stats = stats
        return total

    def lote_txt(self, x):
        t = tr("Lote {codigo}, del día {dia}: {que}. Vendido por {euros}.").format(codigo=x.get("codigo", ""), dia=int(x.get("dia", 0)), que=x.get("que", ""), euros=euros(int(x.get("euros", 0))))
        sellos = set(x.get("sellos") or [])
        if {"eco", "origen"} <= sellos:
            t += " " + tr("Salió con el sello ecológico y el sello de origen.")
        elif "eco" in sellos:
            t += " " + tr("Salió con el sello ecológico.")
        elif "origen" in sellos:
            t += " " + tr("Salió con el sello de origen.")
        return t

    # ------------------------------------------------------------------ menús
    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: el cuaderno, que se lee en cualquier sitio."""
        if not self.si():
            return []
        return [Opcion_(tr("Tu cuaderno de campo"), self.menu,
                        ayuda=tr("Lo que tienes del campo, junto y por origen: la cosecha del silo y de la parcela, la de tu granja, lo de tu ganado, la madera y lo elaborado. "
                                 "Y los últimos lotes que has vendido, con su código, lo cobrado y sus sellos."))]

    def menu(self):
        app = self.p.app

        def lotes():
            ops_l = [Opcion(self.lote_txt(x), ayuda=tr("Un lote vendido: su código, el día, lo que era, lo que cobraste y sus sellos.")) for x in reversed(list(self.st.lotes or []))]
            if not ops_l:
                ops_l = [Opcion(AJ.frase("frases_sin_lotes"), ayuda=tr("Cada venta del campo se apunta aquí como un lote."))]
            ml = Menu(app, tr("Lo último que has vendido del campo"), ops_l + [Opcion(tr("Volver"), lambda: app.cerrar(ml))])
            app.abrir(ml)

        def ops():
            ex = self.existencias()
            lista = [Opcion(tr("{origen}: {lista}.").format(origen=o, lista=", ".join(items)), ayuda=tr("Lo que hay ahí ahora. Se vende en su sitio.")) for o, items in ex]
            if not lista:
                lista = [Opcion(AJ.frase("frases_vacio"), ayuda=tr("Aquí sale lo que tengas del campo cuando lo tengas."))]
            lista.append(Opcion(lambda: tr("Lo último que has vendido: {n} lotes").format(n=len(self.st.lotes or [])), lotes,
                                ayuda=tr("Cada venta del campo queda apuntada como un lote, con su código. Se guardan los últimos {n}.").format(n=AJ.entero("max_lotes"))))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        m = Menu(app, tr("Tu cuaderno de campo"), ops)
        app.abrir(m)
        return m


def opciones(si_no, D):
    return [si_no("registro_productos", tr("El cuaderno de campo"),
                  tr("Con sí, que es lo de serie, llevas un cuaderno de campo: en el móvil, en El campo, ves junto lo que tienes del campo, por origen y con su calidad "
                     "(el silo y la parcela, la cosecha de tu granja, tu ganado, tu bosque y tu obrador), y cada venta queda apuntada como un lote con su código, "
                     "lo cobrado y sus sellos. La cooperativa lo pide para dar los sellos ecológico y de origen. Con no, no hay cuaderno ni sellos."),
                  depende=D("trabajos_mundo"))]
