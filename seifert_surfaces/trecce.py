# Seifert Surfaces - superfici di Seifert da una treccia chiusa
# Solo NumPy (e, se disponibile, mathutils per il controllo delle autointersezioni).
#
# Una treccia a n fili con c incroci, chiusa, e' un nodo o un link.
#
# Metodo "Campo liscio" (dalla 0.3.0, predefinito): la treccia viene disegnata come n punti
# che si muovono nel piano complesso mentre l'angolo phi fa un giro; il polinomio
#   f(u, phi) = (u - z1(phi)) ... (u - zn(phi))
# sviluppato in serie di Fourier in phi diventa un campo F(u, v) sulla sfera S3 (stessa
# costruzione di Bode-Dennis usata per i preset a lemniscata). Le superfici arg F = cost.
# sono superfici di Seifert lisce e senza autointersezioni, estratte con lo stesso
# procedimento dei preset (core.superficie_seifert).
#
# Metodo "Dischi e bande" (classico, usato anche come riserva): i cerchi di Seifert sono
# n dischi impilati; ogni incrocio e' una banda con mezza torsione tra due dischi vicini.
# In entrambi i casi:  chi = n - c ,  genere = (2 - chi - bordi) / 2

import math
import re
from fractions import Fraction

import numpy as np

from . import core, verifica

MAX_INCROCI = 60
MAX_FILI = 10


# ----------------------------------------------------------------------------
# Lettura della treccia
# ----------------------------------------------------------------------------

def analizza_parola(testo):
    """'1 -2 1 -2' -> ([1, -2, 1, -2], 3).  Il numero k e' il generatore sigma_k,
    il segno meno lo rende inverso. Restituisce (parola, numero di fili)."""
    numeri = re.findall(r"-?\s*\d+", testo or "")      # accetta anche "- 2" con lo spazio
    parola = [int(x.replace(" ", "")) for x in numeri]
    if not parola:
        raise core.Errore("Empty braid: type for example  1 1 1  (trefoil)")
    if any(g == 0 for g in parola):
        raise core.Errore("A braid cannot contain 0: the generators are 1, 2, 3...")
    if len(parola) > MAX_INCROCI:
        raise core.Errore("Too many crossings (maximum %d)", MAX_INCROCI)
    n = max(abs(g) for g in parola) + 1
    if n > MAX_FILI:
        raise core.Errore("Too many strands (maximum %d)", MAX_FILI)
    if {abs(g) for g in parola} != set(range(1, n)):
        raise core.Errore("Every generator from 1 to %d must appear at least once", n - 1)
    return parola, n


# ----------------------------------------------------------------------------
# Costruzione della superficie
# ----------------------------------------------------------------------------

def _orienta(facce):
    """Rende coerente il verso di tutte le facce (lista di tuple di indici).
    La prima faccia resta com'e'. Restituisce la lista orientata."""
    lati = {}
    for fi, f in enumerate(facce):
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            lati.setdefault((min(a, b), max(a, b)), []).append(fi)
    facce = [tuple(f) for f in facce]
    visto = [False] * len(facce)
    visto[0] = True
    pila = [0]
    while pila:
        fi = pila.pop()
        f = facce[fi]
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            for gj in lati[(min(a, b), max(a, b))]:
                if gj == fi:
                    continue
                g = facce[gj]
                stesso = False
                for h in range(len(g)):
                    if g[h] == a and g[(h + 1) % len(g)] == b:
                        stesso = True
                        break
                if not visto[gj]:
                    if stesso:
                        facce[gj] = tuple(reversed(g))
                    visto[gj] = True
                    pila.append(gj)
    return facce


def costruisci(parola, n, N=96, anelli=6, righe=16, R=1.0, dz=0.7, sporgenza=0.5,
               larghezza=0.75):
    """Mesh triangolare della superficie. Restituisce (V, T).
    larghezza = frazione dello spazio disponibile sul bordo del disco occupata da ogni banda
    (bande larghe = superficie piu' piena e morbida dopo il rilassamento)."""
    c = len(parola)
    N = max(int(N), 6 * c, 24)
    # lati del disco occupati da una banda: al massimo un quarto del bordo (con 1-2 incroci
    # bande piu' larghe, torcendosi, attraverserebbero i dischi)
    K = max(1, min(int(larghezza * (N // c)), N // c - 2, N // 4))
    P = []

    def nuovo(x, y, z):
        P.append((x, y, z))
        return len(P) - 1

    facce = []
    bordi = []                          # per ogni disco, indici dei vertici del bordo
    for k in range(n):
        z = k * dz
        centro = nuovo(0.0, 0.0, z)
        giri = []
        for j in range(1, anelli + 1):
            rad = R * j / anelli
            giri.append([nuovo(rad * math.cos(2 * math.pi * a / N),
                               rad * math.sin(2 * math.pi * a / N), z) for a in range(N)])
        for a in range(N):
            facce.append((centro, giri[0][a], giri[0][(a + 1) % N]))
        for j in range(anelli - 1):
            for a in range(N):
                facce.append((giri[j][a], giri[j][(a + 1) % N],
                              giri[j + 1][(a + 1) % N], giri[j + 1][a]))
        bordi.append(giri[-1])

    for jj, g in enumerate(parola):
        i = abs(g) - 1
        s = 1.0 if g > 0 else -1.0
        e = (jj * N) // c
        A = [bordi[i][(e + q) % N] for q in range(K + 1)]
        B = [bordi[i + 1][(e + K - q) % N] for q in range(K + 1)]   # la torsione inverte l'ordine
        PA = np.array([P[x] for x in A])
        PB = np.array([P[x] for x in B])
        p0, p1 = (PA[0] + PA[-1]) / 2, (PB[0] + PB[-1]) / 2
        phi = 2 * math.pi * (e + K / 2) / N
        radiale = np.array([math.cos(phi), math.sin(phi), 0.0])
        tang = np.array([-math.sin(phi), math.cos(phi), 0.0])
        a0 = (PA - p0) @ tang              # posizione lungo la larghezza
        b0 = (PA - p0) @ radiale           # curvatura dell'arco sul bordo del disco
        prec = A
        for m in range(1, righe + 1):
            t = m / righe
            if m == righe:
                riga = B
            else:
                ct = p0 + (p1 - p0) * t + radiale * sporgenza * math.sin(math.pi * t)
                d = (p1 - p0) + radiale * sporgenza * math.pi * math.cos(math.pi * t)
                d = d / np.linalg.norm(d)
                nv = np.cross(d, tang) * s
                w = tang * math.cos(math.pi * t) + nv * math.sin(math.pi * t)
                cs = math.cos(math.pi * t) ** 2
                riga = [nuovo(*(ct + a0[q] * w + b0[q] * radiale * cs)) for q in range(K + 1)]
            for q in range(K):
                facce.append((prec[q], prec[q + 1], riga[q + 1], riga[q]))
            prec = riga

    facce = _orienta(facce)
    tri = []
    for f in facce:
        if len(f) == 3:
            tri.append(f)
        else:
            tri.append((f[0], f[1], f[2]))
            tri.append((f[0], f[2], f[3]))
    return np.array(P, dtype=np.float64), np.array(tri, dtype=np.int64)


# ----------------------------------------------------------------------------
# Rilassamento (lisciatura; il bordo scorre solo lungo se stesso)
# ----------------------------------------------------------------------------

def _rilassa(V, T, iterazioni, forza=0.3, avanzamento=None):
    """Lisciatura a passi: il bordo scorre solo lungo se stesso e, ogni 5 passi, la forma
    viene riportata alla dimensione iniziale (altrimenti si rimpicciolirebbe)."""
    E, cont = core._lati(T)
    B = E[cont == 1]
    nv = len(V)
    bordo = np.zeros(nv, dtype=bool)
    bordo[np.unique(B)] = True
    r0 = np.sqrt(((V - V.mean(0)) ** 2).sum(1).mean())
    for it in range(iterazioni):
        if avanzamento and it % 10 == 0:
            avanzamento(it / max(iterazioni, 1))
        somma = np.zeros_like(V)
        grado = np.zeros(nv)
        np.add.at(somma, E[:, 0], V[E[:, 1]])
        np.add.at(somma, E[:, 1], V[E[:, 0]])
        np.add.at(grado, E[:, 0], 1)
        np.add.at(grado, E[:, 1], 1)
        sb = np.zeros_like(V)
        gb = np.zeros(nv)
        np.add.at(sb, B[:, 0], V[B[:, 1]])
        np.add.at(sb, B[:, 1], V[B[:, 0]])
        np.add.at(gb, B[:, 0], 1)
        np.add.at(gb, B[:, 1], 1)
        media = np.where(bordo[:, None], sb / np.maximum(gb, 1)[:, None],
                         somma / np.maximum(grado, 1)[:, None])
        V = V + forza * (media - V)
        yield                                    # punto di pausa (un passo di lisciatura)
        if it % 5 == 4:
            c = V.mean(0)
            r = np.sqrt(((V - c) ** 2).sum(1).mean())
            if r > 1e-12:
                V = c + (V - c) * (r0 / r)
    return V


def autointersezioni(V, T):
    """Numero di coppie di triangoli che si attraversano (None se non calcolabile)."""
    try:
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromPolygons([tuple(float(x) for x in v) for v in V],
                                   [tuple(int(x) for x in t) for t in T])
        cnt = 0
        for a, b in bvh.overlap(bvh):
            if a >= b:
                continue
            if set(T[a].tolist()) & set(T[b].tolist()):
                continue
            cnt += 1
        return cnt
    except Exception:
        return None


def vicinanza_bordo(V, T, anelli, distanza, anelli_esclusi=3):
    """Numero di vertici del bordo vicino (< distanza) a una parte della superficie che
    non e' la sua stessa zona (oltre 'anelli_esclusi' giri di facce). None se non calcolabile.
    Serve a evitare che il tubo del bordo attraversi la superficie."""
    try:
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromPolygons([tuple(float(x) for x in v) for v in V],
                                   [tuple(int(x) for x in t) for t in T])
        vf = {}
        vv = {}
        for k, t in enumerate(T.tolist()):
            for a in t:
                vf.setdefault(a, []).append(k)
                for b in t:
                    if b != a:
                        vv.setdefault(a, set()).add(b)
        cnt = 0
        for a in {i for r in anelli for i in r}:
            visti, fronte, escluse = {a}, [a], set()
            for _ in range(anelli_esclusi):
                nuovo = []
                for x in fronte:
                    escluse.update(vf[x])
                    for y in vv[x]:
                        if y not in visti:
                            visti.add(y)
                            nuovo.append(y)
                fronte = nuovo
            for _loc, _n, k, _d in bvh.find_nearest_range(tuple(float(x) for x in V[a]), distanza):
                if k not in escluse:
                    cnt += 1
                    break
        return cnt
    except Exception:
        return None


# ----------------------------------------------------------------------------
# Polinomio di Alexander (rappresentazione di Burau ridotta, aritmetica esatta)
# ----------------------------------------------------------------------------

def _det(M):
    n = len(M)
    M = [r[:] for r in M]
    d = Fraction(1)
    for i in range(n):
        p = next((r for r in range(i, n) if M[r][i] != 0), None)
        if p is None:
            return Fraction(0)
        if p != i:
            M[i], M[p] = M[p], M[i]
            d = -d
        d *= M[i][i]
        for r in range(i + 1, n):
            f = M[r][i] / M[i][i]
            if f:
                for c2 in range(i, n):
                    M[r][c2] -= f * M[i][c2]
    return d


def _mul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def _burau(g, t, m):
    M = [[Fraction(int(r == c)) for c in range(m)] for r in range(m)]
    r = abs(g) - 1
    if g > 0:
        M[r][r] = -t
        if r >= 1:
            M[r][r - 1] = t
        if r + 1 <= m - 1:
            M[r][r + 1] = Fraction(1)
    else:
        M[r][r] = -1 / t
        if r >= 1:
            M[r][r - 1] = Fraction(1)
        if r + 1 <= m - 1:
            M[r][r + 1] = 1 / t
    return M


def alexander(parola, n):
    """Coefficienti interi (dal grado piu' basso) del polinomio di Alexander, o None."""
    m = n - 1
    negs = sum(1 for g in parola if g < 0)
    D = m * (negs + len(parola)) + n
    ts = [Fraction(k) for k in range(2, D + 6)]

    def P(t):
        B = [[Fraction(int(r == c)) for c in range(m)] for r in range(m)]
        for g in parola:
            B = _mul(B, _burau(g, t, m))
        IB = [[(1 if r == c else 0) - B[r][c] for c in range(m)] for r in range(m)]
        return (1 - t) / (1 - t ** n) * _det(IB) * t ** (m * negs)

    vals = [P(t) for t in ts]
    A = [[ts[i] ** j for j in range(D + 1)] + [vals[i]] for i in range(D + 1)]
    for i in range(D + 1):
        p = next(r for r in range(i, D + 1) if A[r][i] != 0)
        A[i], A[p] = A[p], A[i]
        inv = 1 / A[i][i]
        A[i] = [x * inv for x in A[i]]
        for r in range(D + 1):
            if r != i and A[r][i] != 0:
                f = A[r][i]
                A[r] = [x - f * y for x, y in zip(A[r], A[i])]
    co = [A[i][D + 1] for i in range(D + 1)]
    ok = all(sum(co[j] * ts[i] ** j for j in range(D + 1)) == vals[i]
             for i in range(D + 1, len(ts)))
    if any(x.denominator != 1 for x in co) or not ok:
        return None
    co = [int(x) for x in co]
    while co and co[-1] == 0:
        co.pop()
    while co and co[0] == 0:
        co.pop(0)
    if not co:
        return None
    s = sum(co)
    if s < 0 or (s == 0 and co[-1] < 0):
        co = [-x for x in co]
    return co


def testo_polinomio(co):
    if not co:
        return "?"
    out = []
    for k in range(len(co) - 1, -1, -1):
        c = co[k]
        if c == 0:
            continue
        mon = "" if k == 0 else ("t" if k == 1 else "t^%d" % k)
        a = abs(c)
        corpo = (str(a) if (a != 1 or k == 0) else "") + mon
        out.append(("-" if c < 0 else "+") + corpo)
    s = " ".join(out)
    return s[1:] if s.startswith("+") else s


# ----------------------------------------------------------------------------
# Metodo "Campo liscio": la treccia come campo complesso sulla sfera S3
# ----------------------------------------------------------------------------

def permutazione(parola, n):
    """Numero di componenti del link (cicli della permutazione della treccia)."""
    perm = list(range(n))
    for g in parola:
        i = abs(g) - 1
        perm[i], perm[i + 1] = perm[i + 1], perm[i]
    visti, cicli = set(), 0
    for a in range(n):
        if a in visti:
            continue
        cicli += 1
        while a not in visti:
            visti.add(a)
            a = perm[a]
    return cicli


def traiettorie(parola, n, ampiezza=0.6, campioni=1024):
    """Posizioni dei fili (campioni, n) nel piano complesso per phi in [0, 2pi).
    I fili stanno in fila sull'asse reale; a ogni incrocio i due fili interessati
    girano di mezzo giro attorno al loro punto medio (antiorario = incrocio positivo)."""
    c = len(parola)
    pos0 = np.linspace(-ampiezza, ampiezza, n).astype(np.complex128)
    out = np.tile(pos0, (campioni, 1))
    x = np.arange(campioni) * c / campioni           # in unita' di incrocio
    seg = np.floor(x).astype(int)
    t = x - seg
    for jj, g in enumerate(parola):
        sel = seg == jj
        i = abs(g) - 1
        s = 1.0 if g > 0 else -1.0
        M = (pos0[i] + pos0[i + 1]) / 2
        h = (pos0[i + 1] - pos0[i]).real / 2
        rot = np.exp(1j * s * math.pi * t[sel])
        out[sel, i] = M - h * rot
        out[sel, i + 1] = M + h * rot
    return out


def campo_treccia(parola, n, ampiezza=0.6, armoniche=None, campioni=None, smorza=True):
    """Campo complesso (core.Campo) il cui insieme degli zeri su S3 e' la treccia chiusa.
    smorza=False (dalla 0.5.0, primo tentativo): polinomio vero, superficie piu' liscia;
    smorza=True: armoniche smorzate solo vicino all'asse (core.Campo.r1), il nodo resta
    esattamente dove e' disegnato ma la superficie puo' fare pieghe al centro."""
    c = len(parola)
    K = int(armoniche or max(2 * c, 6))
    campioni = int(campioni or max(512, 1 << int(math.ceil(math.log2(8 * K + 8)))))
    rad = traiettorie(parola, n, ampiezza, campioni)
    coef = np.array([np.poly(r) for r in rad])              # (campioni, n+1)
    four = np.fft.fft(coef, axis=0) / campioni
    soglia = 1e-6 * float(np.abs(four).max())
    campo = core.Campo()
    for col in range(n + 1):
        m = n - col
        for k in range(-K, K + 1):
            cc = four[k % campioni, col]
            if abs(cc) > soglia:
                campo[(m, k)] = complex(cc)
    # le armoniche restano piene dove sta il nodo (|u| <= ampiezza) e si spengono
    # dolcemente solo vicino all'asse della proiezione
    if smorza:
        amax = float(np.abs(rad).max())
        campo.r1 = math.sqrt(max(1.0 - min(amax + 0.12, 0.95) ** 2, 0.05))
    return campo


def _controlla(info, bordi_attesi, chi_atteso):
    """La superficie e' accettata se e' un pezzo solo, ha il nodo (tutto) come bordo e non
    ha piu' buchi della superficie di Seifert della treccia (chi >= n - c)."""
    return (info["componenti"] == 1 and info["bordi"] == bordi_attesi
            and info["chi"] >= chi_atteso
            and info["non_varieta"] == 0 and not info["tocca_limite"])


# ----------------------------------------------------------------------------
# Funzione principale (stesso contratto di core.superficie_seifert)
# ----------------------------------------------------------------------------

def superficie_treccia(parola, n, metodo="CAMPO", ampiezza=0.6, fase=0.0, raggio=6.0,
                       risoluzione=80, iterazioni=15, iterazioni_bande=200,
                       avanzamento=None, margine=0.0):
    """Restituisce (V, T, anelli, info).
    metodo = "CAMPO": superficie liscia come livello di un campo (come i preset). Si prova
    prima il campo polinomiale vero (piu' liscio), poi quello con le armoniche smorzate
    vicino all'asse; per ciascuno, prima la fase scelta e poi fasi vicine. Una superficie e'
    accettata se e' un pezzo solo, ha il nodo come bordo (controllato anche con il
    polinomio di Alexander della curva di bordo) e non ha maniglie in piu'. Come ultima
    risorsa: il metodo a dischi e bande.
    metodo = "BANDE": dischi impilati e bande torte, poi rilassati."""
    def passo(x, testo=None):
        if avanzamento:
            avanzamento(x, testo)

    bordi_attesi = permutazione(parola, n)
    passo(0.0, "Alexander polynomial")
    atteso = alexander(parola, n)
    info = None
    if metodo == "CAMPO":
        chi_atteso = n - len(parola)
        # alcune fasi cadono su superfici "degeneri" (con maniglie in piu'): la fase scelta
        # si prova subito; le altre vengono prima saggiate a bassa risoluzione
        prove = [0, -30, 30, -60, 60, -15, 15, -45, 45, -90, 90, -120, 120]
        limite = math.radians(175)
        ris_prova = min(45, int(risoluzione))
        tentativi = [(sm, d) for sm in (False, True) for d in prove
                     if abs(fase + math.radians(d)) <= limite]
        for kk, (smorza, d) in enumerate(tentativi):
            if d == 0:
                campo = campo_treccia(parola, n, ampiezza, smorza=smorza)
            f = fase + math.radians(d)
            # la barra avanza un po' a ogni tentativo; il tentativo completo usa il resto
            a0 = 0.05 + 0.6 * kk / len(tentativi)
            passo(a0, "Surface from the field")
            yield
            try:
                if d != 0 and ris_prova < risoluzione:
                    _, _, _, pr = yield from core.superficie_seifert(
                        campo, fase=f, risoluzione=ris_prova, raggio=raggio, iterazioni=0)
                    if not _controlla(pr, bordi_attesi, chi_atteso):
                        continue
                V, T, anelli, info = yield from core.superficie_seifert(
                    campo, fase=f, risoluzione=risoluzione, raggio=raggio,
                    iterazioni=iterazioni, avanzamento=core.tratto(avanzamento, a0, 0.85))
            except ValueError:
                info = None
                continue
            # con la fase scelta dall'utente si accetta anche una superficie tagliata dal
            # raggio limite (fasi vicine a +-180 gradi): l'avviso lo segnala
            tagliata_ok = (d == 0 and info["tocca_limite"] and info["componenti"] == 1
                           and info["non_varieta"] == 0)
            if tagliata_ok or _controlla(info, bordi_attesi, chi_atteso):
                passo(0.86, "Checking the knot")
                if verifica.nodo_del_bordo_giusto(V, T, anelli, atteso) is not False:
                    info["metodo"] = "CAMPO"
                    info["fase_usata"] = f
                    info["smorzato"] = smorza
                    break
            info = None
    if info is None:
        V, T, anelli, info = yield from superficie_bande(parola, n, risoluzione, iterazioni_bande,
                                              core.tratto(avanzamento, 0.65, 0.95), margine)
        info["metodo"] = "BANDE"
        info["riserva"] = metodo == "CAMPO"
    passo(0.95, "Invariants")
    if atteso:
        info["alexander"] = testo_polinomio(atteso)
        if info["bordi"] == 1:
            info["determinante"] = abs(sum(c * (-1) ** k for k, c in enumerate(atteso)))
    return V, T, anelli, info


def superficie_bande(parola, n, risoluzione=80, iterazioni=200, avanzamento=None, margine=0.0):
    """Metodo classico a dischi e bande. Se la superficie, dopo il rilassamento, si
    attraversa o passa troppo vicina al bordo (margine = spazio da lasciare attorno al
    bordo, in frazione della dimensione), il rilassamento viene ridotto."""
    def passo(x, testo):
        if avanzamento:
            avanzamento(x, testo)

    passo(0.0, "Building the surface")
    V0, T = costruisci(parola, n, N=risoluzione)
    yield
    passo(0.1, "Relaxing")
    usate = int(iterazioni)
    while True:
        if usate > 0:
            V = yield from _rilassa(V0, T, usate,
                                    avanzamento=core.tratto(avanzamento, 0.1, 0.5))
        else:
            V = V0
        yield
        si = autointersezioni(V, T)
        vic = 0
        if margine > 0 and not si:
            ingombro = float((V.max(0) - V.min(0)).max())
            vic = vicinanza_bordo(V, T, core.anelli_di_bordo(T), margine * ingombro)
        if not (si or vic) or usate <= 0:
            break
        usate //= 2
        passo(0.5, "Reduced relaxation")
    anelli = core.anelli_di_bordo(T)
    info = core.topologia(V, T)
    info["tocca_limite"] = False
    info["vertici"] = len(V)
    info["facce"] = len(T)
    info["autointersezioni"] = si
    info["iterazioni_usate"] = usate
    return V, T, anelli, info
