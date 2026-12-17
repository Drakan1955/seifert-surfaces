# Seifert Surfaces - calcolo completo della superficie a partire dai parametri del pannello.
# Solo NumPy (e mathutils per il controllo delle autointersezioni del metodo a bande):
# viene eseguito a piccoli passi (generatore): chi lo chiama lo fa avanzare a poco a poco
# (operatore modale con timer) oppure lo porta in fondo con core.esegui().

from . import core, trecce, verifica


def leggi(s):
    """Copia dei parametri del pannello (PropertyGroup) in un dizionario semplice."""
    nomi = ("famiglia", "treccia", "metodo_treccia", "ampiezza_treccia", "p", "q",
            "lem_fili", "lem_rip", "ampiezza", "fase", "risoluzione", "iterazioni", "raggio",
            "dimensione", "spessore", "bordo", "raggio_bordo", "appiattimento")
    return {n: getattr(s, n) for n in nomi}


def campo_famiglia(par):
    if par["famiglia"] == "TORO":
        return core.campo_toro(par["p"], par["q"])
    return core.campo_lemniscata(int(par["lem_fili"]), 2, par["lem_rip"],
                                 par["ampiezza"], par["ampiezza"])


def parola_equivalente(par):
    """Treccia del nodo dei preset (per il polinomio di Alexander), o None."""
    if par["famiglia"] == "TORO":
        p, q = int(par["p"]), int(par["q"])
        parola = list(range(1, p)) * q
    elif par["famiglia"] == "LEMNISCATA" and par["lem_fili"] == "3":
        parola = [1, -2] * int(par["lem_rip"])
    else:
        return None
    if len(parola) > 40:
        return None
    return parola, max(abs(g) for g in parola) + 1


def calcola(par, avanzamento=None):
    """Generatore: a ogni passo restituisce il controllo; alla fine il suo risultato e'
    (V, T, anelli, info), gia' appiattiti e scalati alla dimensione voluta."""
    def passo(x, testo=None):
        if avanzamento:
            avanzamento(x, testo)

    if par["famiglia"] == "TRECCIA":
        parola, n_fili = trecce.analizza_parola(par["treccia"])
        campo = par["metodo_treccia"] == "CAMPO"
        V, T, anelli, info = yield from trecce.superficie_treccia(
            parola, n_fili, metodo=par["metodo_treccia"],
            ampiezza=par["ampiezza_treccia"], fase=par["fase"], raggio=par["raggio"],
            risoluzione=par["risoluzione"], iterazioni=par["iterazioni"],
            iterazioni_bande=200 if campo else par["iterazioni"],
            avanzamento=core.tratto(avanzamento, 0.0, 0.95),
            margine=((par["raggio_bordo"] * 1.2 if par["bordo"] else 0.0)
                     + par["spessore"] / 2.0) / par["dimensione"])
    else:
        V, T, anelli, info = yield from core.superficie_seifert(
            campo_famiglia(par), fase=par["fase"], risoluzione=par["risoluzione"],
            raggio=par["raggio"], iterazioni=par["iterazioni"],
            avanzamento=core.tratto(avanzamento, 0.0, 0.9))
        eq = parola_equivalente(par)
        if eq:
            passo(0.9, "Invariants")
            co = trecce.alexander(*eq)
            if co:
                info["alexander"] = trecce.testo_polinomio(co)
                if info["bordi"] == 1:
                    info["determinante"] = abs(sum(c * (-1) ** k for k, c in enumerate(co)))

    passo(0.95, "Final checks")
    V = V.copy()
    V[:, 2] *= 1.0 - float(par.get("appiattimento", 0.0))
    ingombro = float((V.max(0) - V.min(0)).max())
    V *= par["dimensione"] / ingombro
    if par["bordo"] and anelli:
        r = par["raggio_bordo"]
        info["tubi_vicini"] = verifica.distanza_tra_bordi(V, anelli, 4.0 * r) < 2.0 * r
    passo(1.0, "")
    return V, T, anelli, info
