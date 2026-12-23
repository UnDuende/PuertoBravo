"""Descargar los materiales en tu obra con la X, desde la cabina (1.8.9, foro): sin entrar en el menú de la parcela.

- Hace falta ir al volante de un vehículo de carga (constructor.vehiculo_carga), parado y cerca de tu obra.
- Con obreros en la obra y de día, descargan ellos y no te bajas. Sin ellos, o de noche, te bajas, descargas y vuelves a
  subir, que lleva más. Los minutos dependen de cuánto llevas y de cuántos sois.
- Desde el menú de la parcela se descarga como siempre.

Opción «Descargar en la obra con la X»: normal (la de serie), momento (sin que pase el tiempo) o no (solo desde el menú).
Los números y las frases, en data/datos/constructor.json (sección constructor). En un servidor no hay modo constructor.
"""
import math

from . import constructor as C
from .i18n import tr
from .mundo import metros
from .subsistemas import Subsistema, registrar

GRADOS = ("normal", "momento", "no")
PARADO = 1.0                      # metros por segundo: por debajo, el vehículo cuenta como parado


def opciones(lista_p, D):
    return [lista_p("constructor_descarga", tr("Descargar en la obra con la X"),
                    {"normal": tr("normal"), "momento": tr("al momento"), "no": tr("no, solo desde el menú de la parcela")},
                    tr("Al volante de tu vehículo de carga, parado junto a tu obra, la X descarga los materiales sin entrar en el menú de la parcela. "
                       "Con normal, que es lo de serie, si hay obreros y es de día descargan ellos y no te bajas; si no, te bajas, descargas y vuelves a subir, y pasan unos minutos. "
                       "Con al momento, se descarga igual, pero sin que pase el tiempo. Con no, se descarga desde el menú de la parcela."),
                    depende=D("constructor", cuando=lambda c: c["constructor"] != "no"))]


@registrar
class DescargaObra(Subsistema):
    nombre = "descarga_obra"

    def obras(self, v):
        """Tus obras de esta localidad, de la más cercana a la más lejana: [(metros, parcela, proyecto)]."""
        p, out = self.p, []
        for pid, pr in C.proyectos(p).items():
            l = p.lugares.get(C.lid_de(pid))
            if pr.get("obra") and C.es_propia(pr) and l is not None and l.mapa == p.mundo.id:
                out.append((v.dist(l.x, l.y), pid, pr))
        return sorted(out, key=lambda x: x[0])

    def minutos(self, unidades, obreros):
        """Lo que se tarda: por cada diez unidades, entre los que descargan."""
        return max(1, int(math.ceil(unidades / 10.0 * C.AJ("descarga_minutos") / max(1, obreros))))

    def con_la_x(self, v):
        """La X al volante. True si tenía que ver con la descarga, y ya está dicho; False si no."""
        p = self.p
        if v is None or not C.activo(p) or p.cfg["constructor_descarga"] == "no":
            return False
        unidades = C.carga_total(p)
        if unidades <= 0 or C.vehiculo_carga(p)[1] <= 0:
            return False
        obras = self.obras(v)
        if not obras or obras[0][0] > C.AJ("descarga_metros"):
            p.app.son("error")
            texto = tr("Llevas {m}. Para descargar con la X, para junto a tu obra.").format(m=C.carga_txt(p))
            if obras:
                texto += " " + tr("La más cercana, {n}, está a {d}.").format(n=C.nombre_obra(obras[0][2]), d=metros(obras[0][0]))
            p.decir(texto, True)
            return True
        if abs(v.vel) > PARADO:
            p.app.son("error")
            p.decir(tr("Para el vehículo para descargar."), True)
            return True
        _, pid, pr = obras[0]
        obreros = 0 if C.es_de_noche(p) else int(pr["obra"].get("obreros", 0) or 0)
        minutos = 0 if p.cfg["constructor_descarga"] == "momento" else self.minutos(unidades, obreros)
        frase = C.AJ.frase("frases_descarga_obreros" if obreros else "frases_descarga_tu", material=C.carga_txt(p))
        if minutos:
            frase += " " + (tr("Ha pasado un minuto.") if minutos == 1 else tr("Han pasado {n} minutos.").format(n=minutos))
        if C.descargar(p, pid, frase) and minutos:
            p.pasar_horas(minutos / 60.0)
        return True
