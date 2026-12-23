"""La comunidad de un servidor, en el juego (1.8.6, issue 145; la arbitra servidor/comunidad.py).

En En línea, La calle, «Comunidad del servidor»: las normas que ha escrito quien lo lleva; las alianzas (fundar una con un
nombre de la lista, unirte o salir); la prensa de los jugadores (titulares de plantilla con tu nombre, que oyen todos); el
fondo mutuo (aportas, y quien cae recibe una ayuda); padrinos (ofrecerte o pedir uno: al emparejaros, los dos cobráis una
ayuda); contratos con depósito con otro jugador (desde la 1.8.9, los encargos de encargos_red.py); y subastas de artículos de la lonja, puja a puja. Todo lo arbitra el
servidor: aquí solo se pide y se enseña.
"""
from . import encargos_red
from .i18n import tr, tr_servidor
from .menus import Menu, Opcion


def _info(p):
    return p.so().get("cm") or {}


def menu(p):
    app = p.app
    p.so_enviar("cm")

    def pedir(que, **mas):
        return lambda: p.so_enviar(que, **mas)

    def lista(titulo, opciones):
        def f():
            sm = Menu(app, titulo, opciones() + [Opcion(tr("Volver"), lambda: app.cerrar(sm))])
            app.abrir(sm)
        return f

    def ops():
        e = _info(p)
        if not e:
            return [Opcion(tr("Esperando al servidor..."), ayuda=tr("Si no llega nada, este servidor no tiene comunidad de jugadores.")),
                    Opcion(tr("Volver"), lambda: app.cerrar(m))]
        if not e.get("si"):
            return [Opcion(tr("Este servidor no tiene comunidad de jugadores"), ayuda=tr("Lo ha quitado quien lo lleva.")), Opcion(tr("Volver"), lambda: app.cerrar(m))]
        out = [Opcion(tr("Normas del servidor: ") + (tr_servidor(e.get("normas") or "") or tr("no hay")), ayuda=tr("Las ha escrito quien lleva el servidor."))]
        out.append(Opcion(tr("Alianzas: {n}").format(n=len(e.get("alianzas") or [])), lista(tr("Alianzas"), lambda: [
            Opcion(tr("{a}: {m}").format(a=a["nombre"], m=", ".join(a.get("miembros") or [])), pedir("cm_alianza", accion="unirse", id=a["id"]),
                   ayuda=tr("Intro te une a esta alianza (y te saca de la tuya).")) for a in e.get("alianzas") or []] + [
            Opcion(tr("Fundar «{n}»").format(n=n), pedir("cm_alianza", accion="fundar", nombre=n), ayuda=tr("Un nombre libre de la lista del servidor."))
            for n in e.get("nombres") or [] if not any(a["nombre"] == n for a in e.get("alianzas") or [])] + [
            Opcion(tr("Salir de tu alianza"), pedir("cm_alianza", accion="salir"), ayuda=tr("Te quedas sin alianza."))]),
                          ayuda=tr("Grupos de jugadores con nombre.")))
        out.append(Opcion(tr("Prensa de los jugadores"), lista(tr("Prensa de los jugadores"), lambda: [
            Opcion(tr_servidor(t), ayuda=tr("Una noticia publicada.")) for t in reversed(e.get("prensa") or [])] + [
            Opcion(tr("Publicar: {t}").format(t=tr_servidor(t).replace("%s", p.j.nombre)), pedir("cm_prensa", i=i), ayuda=tr("La oyen todos los jugadores. Una cada diez minutos."))
            for i, t in enumerate(e.get("titulares") or [])]), ayuda=tr("Los titulares de los jugadores, y publicar el tuyo.")))
        out.append(Opcion(tr("Fondo mutuo: {n} euros").format(n=e.get("fondo", 0)), lista(tr("Aportar al fondo mutuo"), lambda: [
            Opcion(tr("Aportar {n} euros").format(n=n), pedir("cm_fondo", n=n), ayuda=tr("Quien cae recibe una ayuda del fondo.")) for n in (100, 500, 1000)]),
                          ayuda=tr("Un fondo común: quien cae recibe una ayuda.")))
        out.append(Opcion(tr("Padrinos"), lista(tr("Padrinos"), lambda: [
            Opcion(tr("Ofrecerte de padrino"), pedir("cm_padrino", accion="ofrecer"), ayuda=tr("Cuando alguien nuevo pida padrino, os emparejan y los dos cobráis una ayuda.")),
            Opcion(tr("Pedir un padrino"), pedir("cm_padrino", accion="pedir"), ayuda=tr("Para jugadores nuevos. Una vez."))]), ayuda=tr("Veteranos que ayudan a los nuevos.")))
        contratos = e.get("contratos") or []
        if p.sis.encargos_red.activo():                          # desde la 1.8.9, los contratos son encargos entre jugadores
            out.append(encargos_red.opcion(p))
        else:
            out.append(Opcion(tr("Contratos: {n}").format(n=len(contratos)), lista(tr("Tus contratos"), lambda: [
                Opcion(tr("{de} a {para}: {q}, {n} euros, {e}").format(de=c["de_n"], para=c["para_n"], q=tr_servidor(c["que"]), n=c["n"], e=c["estado"]),
                       pedir("cm_contrato", accion=("hecho" if c["estado"] == "aceptado" else "aceptar" if c.get("para_n") == p.j.nombre else "anular"), id=c["id"]),
                       ayuda=tr("Intro: si te lo ofrecen, lo aceptas; si es tuyo y está aceptado, lo das por hecho y se paga; si nadie lo ha aceptado, lo anulas.")) for c in contratos] + [
                Opcion(tr("Ofrecer un contrato a {n}").format(n=r), lista(tr("¿Qué encargo?"), lambda r=r: [
                    Opcion(tr("{q}, por {n} euros").format(q=tr_servidor(q), n=n), pedir("cm_contrato", accion="ofrecer", para=r, i=i, n=n), ayuda=tr("El dinero queda en depósito."))
                    for i, q in enumerate(e.get("encargos") or []) for n in (500, 2000)]), ayuda=tr("A un jugador que está dentro."))
                for r in sorted({getattr(x, "nombre", "") for x in getattr(p, "remotos", {}).values() if getattr(x, "nombre", "")})]),
                              ayuda=tr("Encargos pagados con depósito entre jugadores.")))
        subastas = e.get("subastas") or []
        out.append(Opcion(tr("Subastas: {n}").format(n=len(subastas)), lista(tr("Subastas"), lambda: [
            Opcion(tr("{a}, de {de}: puja {n} euros{q}").format(a=tr_servidor(s["art_nombre"]), de=s["nombre"], n=s["puja"], q=(tr(", de {q}").format(q=s["quien_n"]) if s.get("quien_n") else "")),
                   pedir("cm_subasta", accion="pujar", id=s["id"], n=int(s["puja"] * 1.1) + 10), ayuda=tr("Intro puja un diez por ciento más. Si te superan, te devuelven lo tuyo."))
            for s in subastas] + [
            Opcion(tr("Subastar {a}").format(a=tr_servidor(a.get("nombre", ""))), (lambda a=a: subastar(p, a)), ayuda=tr("Lo quitas de lo tuyo y sale a subasta unas horas."))
            for a in (p.so_info("articulos") or []) if p.so_tengo(a.get("clase"), a.get("objeto"))]), ayuda=tr("Pujar por lo que subastan otros, o subastar lo tuyo.")))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return out
    m = Menu(app, tr("Comunidad del servidor"), ops, intro=tr("F1 explica cada opción"))
    m.es_comunidad = True
    app.abrir(m)


def subastar(p, a):
    if p.so_tengo(a.get("clase"), a.get("objeto")) and p.so_sumar(a.get("clase"), a.get("objeto"), -1):
        p.so_enviar("cm_subasta", accion="abrir", art=a.get("id"))
        p.decir(tr("Sale a subasta: {a}.").format(a=tr_servidor(a.get("nombre", ""))), True)
