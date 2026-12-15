# Seifert Surfaces - Catalogo dei nodi: nodi e link con la loro parola di treccia.
#
# Ogni voce: chiave -> (gruppo, etichetta, parola di treccia, impostazioni).
# Le trecce sono state verificate con il polinomio di Alexander, il determinante e il
# numero di componenti (formule note per le teste di turco e i nodi torici; Knot Atlas
# e MathWorld per 6_1 e il link di Whitehead).
#
# Dalla 0.5.0 le voci che sono nodi torici o a lemniscata usano i campi esatti dei preset
# (forme piu' belle e simmetriche); le altre usano la treccia con ampiezza, fase e
# appiattimento scelti voce per voce dopo il collaudo. Le etichette sono in inglese e
# vengono tradotte da seifert_i18n.

import math
import re

GRUPPI = ("Prime knots", "Torus knots", "Turk's heads", "Links and composites")


def _toro(p, q):
    return {"famiglia": "TORO", "p": p, "q": q}


def _lem(rip):
    return {"famiglia": "LEMNISCATA", "lem_fili": "3", "lem_rip": rip}


def _trec(ampiezza=0.75, fase=0.0, appiattimento=0.4):
    """fase in gradi"""
    return {"famiglia": "TRECCIA", "ampiezza_treccia": ampiezza, "fase": math.radians(fase),
            "appiattimento": appiattimento}


CATALOGO = {
    # --- nodi primi
    "K3_1": ("Prime knots", "3_1  Trefoil", "1 1 1", _toro(2, 3)),
    "K4_1": ("Prime knots", "4_1  Figure-eight", "1 -2 1 -2", _lem(2)),
    "K5_1": ("Prime knots", "5_1  Cinquefoil", "1 1 1 1 1", _toro(2, 5)),
    "K5_2": ("Prime knots", "5_2  Three-twist", "1 1 1 2 -1 2", _trec()),
    "K6_1": ("Prime knots", "6_1  Stevedore", "1 1 2 -1 -3 2 -3", _trec(fase=-30)),
    "K6_2": ("Prime knots", "6_2", "-1 -1 -1 2 -1 2", _trec()),
    "K6_3": ("Prime knots", "6_3", "-1 -1 2 -1 2 2", _trec()),
    "K7_1": ("Prime knots", "7_1  Septafoil", "1 1 1 1 1 1 1", _toro(2, 7)),
    # --- nodi torici
    "T34": ("Torus knots", "8_19  T(3,4)", "1 2 1 2 1 2 1 2", _toro(3, 4)),
    "T35": ("Torus knots", "10_124  T(3,5)", "1 2 " * 5, _toro(3, 5)),
    "T37": ("Torus knots", "T(3,7)", "1 2 " * 7, _toro(3, 7)),
    "T38": ("Torus knots", "T(3,8)", "1 2 " * 8, _toro(3, 8)),
    "T45": ("Torus knots", "T(4,5)", "1 2 3 " * 5, _toro(4, 5)),
    # --- teste di turco: la treccia 1 -2 ripetuta k volte
    "TT4": ("Turk's heads", "8_18  (k = 4)", "1 -2 " * 4, _lem(4)),
    "TT5": ("Turk's heads", "10_123  (k = 5)", "1 -2 " * 5, _lem(5)),
    "TT6": ("Turk's heads", "k = 6  (3 rings)", "1 -2 " * 6, _lem(6)),
    # --- link e composti
    "HOPF": ("Links and composites", "Hopf link", "1 1", _toro(2, 2)),
    "SALOMONE": ("Links and composites", "Solomon's knot", "1 1 1 1", _toro(2, 4)),
    "WHITEHEAD": ("Links and composites", "Whitehead link", "1 -2 1 -2 -2", _trec()),
    "BORROMEI": ("Links and composites", "Borromean rings", "1 -2 1 -2 1 -2", _lem(3)),
    "T33": ("Links and composites", "T(3,3) link", "1 2 1 2 1 2", _toro(3, 3)),
    "CATENA3": ("Links and composites", "Chain of 3 rings", "1 1 2 2", _trec()),
    "CATENA4": ("Links and composites", "Chain of 4 rings", "1 1 2 2 3 3", _trec(fase=-30)),
    "QUADRO": ("Links and composites", "Square knot", "1 1 1 -2 -2 -2", _trec()),
    "NONNA": ("Links and composites", "Granny knot", "1 1 1 2 2 2", _trec()),
}

CATALOGO = {k: (g, e, w.strip(), imp) for k, (g, e, w, imp) in CATALOGO.items()}


def _numeri(parola):
    return tuple(int(x.replace(" ", "")) for x in re.findall(r"-?\s*\d+", parola))


def nome_voce(s):
    """Etichetta (in inglese) della voce del catalogo che corrisponde ai parametri del
    pannello, oppure None."""
    for _g, etichetta, w, imp in CATALOGO.values():
        fam = imp["famiglia"]
        if fam != s.famiglia:
            continue
        if fam == "TORO" and (s.p, s.q) == (imp["p"], imp["q"]):
            return etichetta
        if (fam == "LEMNISCATA" and s.lem_fili == imp["lem_fili"]
                and s.lem_rip == imp["lem_rip"]):
            return etichetta
    if s.famiglia == "TRECCIA":
        p = _numeri(s.treccia)
        for _g, etichetta, w, _imp in CATALOGO.values():
            if _numeri(w) == p:
                return etichetta
    return None
