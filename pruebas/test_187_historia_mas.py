"""Issues 145, 147 y 141 (1.8.6): origen, relaciones en cinco ejes, árbol y heredero, casos e historias generadas."""
import random

from juego import config, historia_mas as HM


def test_las_opciones_y_los_origenes():
    for k in ("origen", "relaciones", "casos_investigacion", "historias_generadas"):
        assert config.POR_DEFECTO[k] is True, k
    assert len(HM.origenes()) == 5


def test_elegir_origen(robot):
    p = robot.nueva_partida()
    hm = p.sis.historia_mas
    dinero = p.j.dinero
    o = next(x for x in HM.origenes() if x["que"] == "dinero")
    hm.elegir_origen(o)
    assert p.j.dinero > dinero and "Ya elegiste" in hm.elegir_origen(o)


def test_un_caso_con_tres_versiones(robot):
    p = robot.nueva_partida()
    hm = p.sis.historia_mas
    hm.nuevo_caso(random.Random(1))
    c = p.j.historia_mas.caso
    assert sorted(x["tipo"] for x in c["testigos"]) == ["miente", "recuerda_mal", "verdad"]
    dinero = p.j.dinero
    hm.acusar(c["culpable"])
    assert p.j.dinero > dinero and p.j.historia_mas.casos == 1


def test_una_historia_en_pasos(robot):
    p = robot.nueva_partida()
    hm = p.sis.historia_mas
    hm.nueva_cadena(random.Random(2))
    c = p.j.historia_mas.cadena
    total = len(c["pasos"])
    dinero = p.j.dinero
    for k in range(total):
        p.dia += 1
        hm._al_evento("entra_lugar", {"tipo": p.j.historia_mas.cadena["pasos"][k]["tipo"]})
    assert not p.j.historia_mas.cadena and p.j.dinero > dinero


def test_relaciones_y_heredero(robot):
    p = robot.nueva_partida()
    hm = p.sis.historia_mas
    p.j.pareja = "lucia"                                           # su identificador: se dice su nombre
    assert ("Lucía Ferrer", "tu pareja") in [(n, q) for n, q, _ in hm.gente()]
    from juego import familia as F
    p.fam_nacer("Bebé", sexo="h")                                  # un bebé no puede tomar el testigo
    alba = p.fam_nacer("Alba", sexo="m", edad=p.fam_dias_para(F.ETAPAS[-1]["edad_desde"]) + 1)
    hugo = p.fam_nacer("Hugo", sexo="h", edad=p.fam_dias_para(F.ETAPAS[-1]["edad_desde"]) + 1)
    assert [c["nombre"] for c in hm.candidatos()] == ["Alba", "Hugo"]
    assert "Alba: tu hija" in hm.arbol()
    c = hm.candidatos()[0]
    p.j.dinero = 1000
    hm.pasar_testigo(c)
    assert p.j.nombre == "Alba" and p.j.genero == "m" and p.j.dinero < 1000 and p.j.historia_mas.antes
    assert alba not in p.fam_hijos() and hugo not in p.fam_hijos()  # Hugo es su hermano, no su hijo
    assert "Hugo: tu hermano" in hm.arbol()


def test_cada_paso_dice_el_lugar_con_su_nombre_y_no_su_identificador(robot):
    """Issue 205: los pasos decían el tipo interno («en un comisaria»). Ahora dicen cómo se llama, con su artículo, y el
    identificador sigue sirviendo para comprobar el paso. Una historia empezada antes (con «un {lugar}» en su texto) se lee bien."""
    p = robot.nueva_partida()
    hm = p.sis.historia_mas
    hm.nueva_cadena(random.Random(2))
    c = p.j.historia_mas.cadena
    for tipo, dicho in (("comisaria", "una comisaría"), ("bar", "un bar"), ("taberna", "una taberna")):
        c["pasos"][0]["tipo"] = tipo
        txt = hm.paso_txt()
        assert dicho in txt and "un una" not in txt and "un un " not in txt and "un comisaria" not in txt, txt
    c["pasos"][0] = {"tipo": "comisaria", "texto": "Recoge un sobre en un {lugar}."}          # una historia de la 1.8.6
    assert "Recoge un sobre en una comisaría." in hm.paso_txt()
    assert HM.nombre_lugar("garaje_raro") == "garaje raro"                                    # un tipo nuevo de un mod, sin nombre


def test_en_otro_idioma_el_paso_no_dice_nada_en_espanol():
    """El juego en inglés (en un proceso aparte, como al abrirlo así): el paso dice «a police station»."""
    import os
    import subprocess
    import sys
    codigo = ("import random; from juego import historia_mas as HM; "
              "print(HM.nombre_lugar('comisaria')); print(HM.AJ.lista('pasos_cadena')[3].replace('{lugar}', HM.nombre_lugar('hotel')))")
    env = dict(os.environ, PUERTOBRAVO_IDIOMA="en", PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True, encoding="utf-8", env=env, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    assert "a police station" in r.stdout and "Pick up an envelope at a hotel." in r.stdout and "comisar" not in r.stdout, r.stdout
