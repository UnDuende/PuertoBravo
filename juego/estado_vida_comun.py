"""Lo que guardan del protagonista la vida fuera mientras cumples condena (prision_fuera.py, en j.prision_fuera) y la vida en
casa con los tuyos (vida_en_casa.py, en j.vida_en_casa)."""
from .subsistemas import Estado


class EstadoPrisionFuera(Estado):
    CAMPOS = (("foto", "prf_foto", {}),              # cómo estaba todo al entrar: {"dia", "pareja", "afinidad", "banda": {id: nombre}, "territorios": [...], "gente": n}
              ("ayer", "prf_ayer", {}),              # lo mismo, de anoche, para suavizar lo que ha bajado hoy
              ("aguantados", "prf_aguantados", []),  # los barrios que los tuyos han aguantado sin ti
              ("dichos", "prf_dichos", []),          # lo que ya se ha dicho en esta condena, para no repetirlo
              ("gracia", "prf_gracia", -1),          # hasta este día la banda te espera aunque no tengas barrios
              ("resumen", "prf_resumen", []),        # lo que ha pasado fuera, por contar al salir
              ("avisada", "prf_avisada", ""))        # la pareja que ya te ha dicho que así no seguís


class EstadoVidaEnCasa(Estado):
    CAMPOS = (("hoy", "vca_hoy", {}),                # {"dia", "escenas": n, "cuidado": {hijo: suma}, "carino": {...}, "hechas": [ids]}
              ("diario", "vca_diario", []),          # lo último que ha pasado en casa: [[día, hora, texto]]
              ("hermanos", "vca_hermanos", {}),      # cómo se llevan: {"id|id": de 0 a 100}
              ("pelea", "vca_pelea", {}),            # la pelea sin arreglar: {"a", "b", "dia"}
              ("encargo", "vca_encargo", {}),        # a quién le pediste que cuidara: {"dia", "quien", "seguido"}
              ("antojo", "vca_antojo", {}),          # el de hoy: {"id", "dia", "comprado", "dado", "pedido"}
              ("cuidado_dia", "vca_cuidado_dia", -1),   # el día del último cuidado del embarazo
              ("invita_dia", "vca_invita_dia", -99))    # el día de la última invitación de tu pareja
