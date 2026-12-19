"""Los servicios rurales y el voluntariado del pueblo: clínica, veterinario, comedor escolar, banco de alimentos,
bomberos voluntarios, patrulla forestal, limpieza de ríos y costas, replantación, invasoras, fauna, escuela agraria,
asamblea de la cooperativa, fiesta de la cosecha y biblioteca móvil.

- En la cooperativa del campo aparece «Servicios y voluntariado del pueblo». Cada servicio cuesta unas horas (y a veces
  dinero en material o donación), tiene su espera entre veces y se paga con prestigio entre los vecinos
  (p.cambiar_ciudadania) y prestigio en la cooperativa (campo_vida.prestigio, que mejora el precio de lo que vendes).
- Los servicios están en los datos (evolucion.json: servicios_rurales), con su formulario en el editor. El ingreso no
  existe: no se cobra por ayudar, así que no hay nada que auditar en línea; va con la capacidad «vida».
- Se puede apagar en Opciones, El campo, la caza y la pesca («Servicios rurales y voluntariado»).
Subsistema p.sis.servicios_rurales; estado en j.servicios_rurales (estado_servicios_rurales.py).
"""
from . import contenido, campo_vida
from . import trabajos_mundo as TM
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar


def servicios_de(datos):
    return [dict(x) for x in (datos.get("servicios_rurales") or [])
            if isinstance(x, dict) and x.get("id") and x.get("nombre") and x.get("hecho")]


@registrar
class ServiciosRurales(Subsistema):
    nombre = "servicios_rurales"

    def si(self):
        return bool(self.p.cfg["servicios_rurales"]) and contenido.permite(self.p, "servicios_rurales")

    def st(self):
        return self.p.j.servicios_rurales

    def servicios(self):
        return servicios_de(self.p.datos)

    def servicio(self, ident):
        return next((x for x in self.servicios() if x.get("id") == ident), None)

    def _stat(self, que, n=1):
        st = self.st()
        if not isinstance(st.stats, dict):
            st.stats = {}
        st.stats[que] = int(st.stats.get(que, 0) or 0) + int(n)

    def puedo(self, ident):
        """Días que faltan para poder repetir el servicio; 0 si ya se puede."""
        x = self.servicio(ident)
        if not x or not self.si():
            return 0
        cada = max(1, int(x.get("cada", 1) or 1))
        ultimo = int((self.st().ultimos or {}).get(ident, -9999) or -9999)
        return max(0, cada - (int(self.p.dia) - ultimo))

    def prestar(self, ident):
        p, x = self.p, self.servicio(ident)
        if not self.si() or not x:
            return False
        falta = self.puedo(ident)
        if falta > 0:
            p.decir(tr("Vuelve dentro de {dias} días para repetir esta labor.").format(dias=falta), True)
            return False
        coste = int(x.get("coste", 0) or 0)
        if coste > 0 and not p.pagar(coste):
            return False
        p.pasar_horas(float(x.get("horas", 0) or 0))
        st = self.st()
        if not isinstance(st.ultimos, dict):
            st.ultimos = {}
        st.ultimos[ident] = int(p.dia)
        ciud = float(x.get("ciudadania", 0) or 0)
        if ciud:
            p.cambiar_ciudadania(ciud)
        prest = int(x.get("prestigio", 0) or 0)
        if prest and p.sis.campo_vida.si():
            p.sis.campo_vida.prestigio(prest)
        p.cambiar_animo(2)
        self._stat("labores")
        self._stat(ident)
        p.decir(str(x["hecho"]), True)
        return True

    def opciones_lugar(self, l):
        """El acceso desde la cooperativa del campo."""
        if not self.si() or l is None or TM.campo_de(l) is None or not self.servicios():
            return []
        return [Opcion(tr("Servicios y voluntariado del pueblo"), lambda: self._menu(), callado=True,
                        ayuda=tr("Ayuda en la clínica rural, el comedor escolar, los bomberos voluntarios, la limpieza del río, la replantación y más. Sube tu prestigio entre los vecinos y en la cooperativa."))]

    def _menu(self):
        p, app = self.p, self.p.app
        m = None

        def hacer(ident):
            res = self.prestar(ident)
            if m is not None:
                m.refrescar(False)
            return res

        def ops():
            res = []
            for x in self.servicios():
                coste = int(x.get("coste", 0) or 0)
                etiqueta = str(x["nombre"])
                if coste > 0:
                    etiqueta += tr(" · {euros} de material").format(euros=coste)
                falta = self.puedo(x["id"])
                if falta > 0:
                    etiqueta += tr(" · vuelve en {dias} días").format(dias=falta)
                    res.append(Opcion(etiqueta, lambda: None, ayuda=str(x.get("ayuda", ""))))
                else:
                    res.append(Opcion(etiqueta, lambda ident=x["id"]: hacer(ident), callado=True,
                                      ayuda=str(x.get("ayuda", ""))))
            res.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve al menú de la cooperativa.")))
            return res

        m = Menu(app, tr("Servicios y voluntariado del pueblo"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [si_no("servicios_rurales", tr("Servicios rurales y voluntariado"),
                  tr("Con sí, que es lo de serie, en la cooperativa del campo tienes «Servicios y voluntariado del pueblo»: clínica rural, campaña de vacunación, comedor escolar, banco de alimentos, bomberos voluntarios, patrulla forestal, limpieza de ríos y costas, replantación, invasoras, fauna, escuela agraria, asamblea de la cooperativa, fiesta de la cosecha y biblioteca móvil. Cuestan horas y a veces material; suben tu prestigio entre los vecinos y en la cooperativa. Con no, no aparecen. En un servidor, con la vida diaria encendida."),
                  depende=D("campo_vida"))]