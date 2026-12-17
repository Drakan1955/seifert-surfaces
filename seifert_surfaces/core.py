# Seifert Surfaces - nucleo matematico (solo NumPy, nessuna dipendenza da Blender)
#
# Idea: un nodo o link K viene descritto come insieme degli zeri, sulla sfera S3,
# di una funzione complessa F(u, v). Le superfici di livello  arg F = costante
# sono superfici orientabili che hanno K come bordo: superfici di Seifert.
#  - nodi/link torici T(p,q):  F = u^p - v^q   (fibra di Milnor)
#  - nodi "a lemniscata" (nodo a otto, anelli borromei, ...): costruzione di
#    Bode-Dennis, coefficienti ottenuti con una trasformata di Fourier.
# La superficie viene portata in R3 con la proiezione stereografica, estratta
# con i tetraedri marcianti, ritagliata lungo il nodo e rilassata.

import math
import numpy as np

DUE_PI = 2.0 * math.pi


class Annullato(Exception):
    """Sollevata dalla funzione di avanzamento quando l'utente annulla il calcolo."""


class Errore(ValueError):
    """Errore da mostrare all'utente: testo in inglese (tradotto dall'interfaccia) e
    argomenti da inserire dopo la traduzione."""

    def __init__(self, testo, *valori):
        super().__init__(testo % valori if valori else testo)
        self.testo = testo
        self.valori = valori


def esegui(generatore):
    """Porta a termine un calcolo a passi (generatore) e ne restituisce il risultato."""
    try:
        while True:
            next(generatore)
    except StopIteration as fine:
        return fine.value


def tratto(avanzamento, a, b):
    """Funzione di avanzamento che porta [0, 1] nell'intervallo [a, b] di quella data."""
    if avanzamento is None:
        return None

    def f(x, testo=None):
        avanzamento(a + (b - a) * min(max(x, 0.0), 1.0), testo)
    return f


# ----------------------------------------------------------------------------
# Campi F(u, v):  dizionario {(m, k): c}  ->  c * u^m * (v^k  oppure  conj(v)^-k)
# ----------------------------------------------------------------------------

def campo_toro(p, q):
    """Nodo/link torico T(p,q): p fili, simmetria di ordine q attorno all'asse Z."""
    return {(int(p), 0): 1.0 + 0j, (0, int(q)): -1.0 + 0j}


def campo_lemniscata(s, l, r, a=1.0, b=1.0, campioni=512):
    """Treccia a lemniscata (Bode-Dennis): s fili, l lobi, r ripetizioni.
    (3,2,2) nodo a otto - (3,2,3) anelli borromei - (3,2,4) testa di turco 8_18."""
    h = np.arange(campioni) * DUE_PI / campioni
    j = np.arange(s)
    ang = (r * h[:, None] + DUE_PI * j[None, :]) / s
    radici = a * np.cos(ang) + 1j * b * np.sin(l * ang)
    coef = np.array([np.poly(radici[i]) for i in range(campioni)])
    four = np.fft.fft(coef, axis=0) / campioni
    campo = {}
    for col in range(s + 1):
        m = s - col
        for kk in range(campioni):
            c = four[kk, col]
            if abs(c) > 1e-9:
                k = kk if kk <= campioni // 2 else kk - campioni
                campo[(m, k)] = complex(c)
    return campo


class Campo(dict):
    """Campo {(m, k): c} con un'opzione in piu': se r1 e' impostato, il termine in
    e^(ik phi) non viene smorzato come |v|^|k| (polinomio vero) ma solo vicino all'asse,
    dove |v| < r1. Cosi' il nodo resta esattamente dove e' stato disegnato anche quando
    servono molte armoniche (trecce con tanti incroci)."""
    r1 = None


def _v_efficace(campo, v):
    r1 = getattr(campo, "r1", None)
    if not r1:
        return v
    r = np.abs(v)
    x = np.clip(r / r1, 0.0, 1.0)
    rho = 1.0 - (1.0 - x) ** 3                 # 0 sull'asse, 1 (piatta) da r1 in poi
    fattore = np.where(r > 1e-12, rho / np.maximum(r, 1e-300), 3.0 / r1)
    return v * fattore


def valuta(campo, u, v):
    """Somma dei termini c * u^m * (v^k oppure conj(v)^-k), con le potenze calcolate
    una volta sola (molto piu' veloce quando i termini sono centinaia)."""
    v = _v_efficace(campo, v)
    vb = np.conj(v)
    per_k = {}
    for (m, k), c in campo.items():
        per_k.setdefault(k, []).append((m, c))
    mmax = max(m for (m, k) in campo)
    U = [np.ones(np.shape(u), dtype=np.complex128)]
    for _ in range(mmax):
        U.append(U[-1] * u)
    out = np.zeros(np.shape(u), dtype=np.complex128)
    for segno, base in ((1, v), (-1, vb)):
        ks = sorted(abs(k) for k in per_k if (k > 0 if segno > 0 else k < 0))
        if segno > 0 and 0 in per_k:
            ks = [0] + ks
        pot = np.ones(np.shape(u), dtype=np.complex128)
        attuale = 0
        for ka in ks:
            while attuale < ka:
                pot = pot * base
                attuale += 1
            pol = np.zeros(np.shape(u), dtype=np.complex128)
            for m, c in per_k[segno * ka]:
                pol = pol + c * U[m]
            out = out + pol * pot
    return out


def fase_polo(campo):
    """Fase della fibra che passa per il polo della proiezione (va all'infinito)."""
    val = sum(c * (1j ** m) for (m, k), c in campo.items() if k == 0)
    return math.atan2(val.imag, val.real) if abs(val) > 1e-12 else 0.0


def g_r3(campo, theta, P):
    """F ruotata di -theta, valutata nei punti P (n,3) di R3 via stereografica."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r2 = x * x + y * y + z * z
    d = 1.0 + r2
    v = (2.0 * x + 2.0j * y) / d
    u = (2.0 * z + 1j * (r2 - 1.0)) / d
    return valuta(campo, u, v) * np.exp(-1j * theta)


# ----------------------------------------------------------------------------
# Tetraedri marcianti
# ----------------------------------------------------------------------------

# i 6 tetraedri di Kuhn del cubo (vertici del cubo numerati con bit x=1, y=2, z=4)
_TET = np.array([[0, 1, 3, 7], [0, 1, 5, 7], [0, 2, 3, 7],
                 [0, 2, 6, 7], [0, 4, 5, 7], [0, 4, 6, 7]], dtype=np.int64)


def _tetraedri_marcianti(val, n, origine, passo):
    """val: valori scalari su griglia (n0,n1,n2). Restituisce vertici e triangoli
    dell'isosuperficie val = 0 (vertici saldati)."""
    n0, n1, n2 = n
    V3 = val.reshape(n0, n1, n2)
    s = V3 > 0
    c = s[:-1, :-1, :-1]
    tutti = c.copy()
    nessuno = ~c
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                blocco = s[dx:n0 - 1 + dx, dy:n1 - 1 + dy, dz:n2 - 1 + dz]
                tutti &= blocco
                nessuno &= ~blocco
    attivi = np.argwhere(~(tutti | nessuno))
    if len(attivi) == 0:
        return np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    base = (attivi[:, 0] * n1 + attivi[:, 1]) * n2 + attivi[:, 2]
    spost = np.array([(dx * n1 + dy) * n2 + dz
                      for dz in (0, 1) for dy in (0, 1) for dx in (0, 1)],
                     dtype=np.int64)          # indice = dx + 2dy + 4dz
    cubi = base[:, None] + spost[None, :]
    tet = cubi[:, _TET].reshape(-1, 4)
    vf = val.ravel()
    st = vf[tet] > 0
    cnt = st.sum(1)
    tet = tet[(cnt > 0) & (cnt < 4)]
    st = vf[tet] > 0
    codice = st[:, 0] * 1 + st[:, 1] * 2 + st[:, 2] * 4 + st[:, 3] * 8

    ea, eb = [], []          # estremi dei lati, a terne (un triangolo = 3 lati)

    def tri(T, l0, l1, l2):
        for (i, j) in (l0, l1, l2):
            ea.append(T[:, i])
            eb.append(T[:, j])

    for cod in range(1, 15):
        T = tet[codice == cod]
        if len(T) == 0:
            continue
        dentro = [i for i in range(4) if cod >> i & 1]
        fuori = [i for i in range(4) if not cod >> i & 1]
        if len(dentro) == 1 or len(fuori) == 1:
            solo = dentro[0] if len(dentro) == 1 else fuori[0]
            altri = [i for i in range(4) if i != solo]
            tri(T, (solo, altri[0]), (solo, altri[1]), (solo, altri[2]))
        else:
            i, j = dentro
            k, l = fuori
            tri(T, (i, k), (i, l), (j, l))
            tri(T, (i, k), (j, l), (j, k))
    A = np.concatenate(ea)
    B = np.concatenate(eb)
    ntri = len(A) // 3
    # ogni blocco di 3 liste consecutive forma i triangoli: ricostruzione ordinata
    lo = np.minimum(A, B)
    hi = np.maximum(A, B)
    chiave = lo * np.int64(vf.size) + hi
    uniche, inv = np.unique(chiave, return_inverse=True)
    lo_u = uniche // vf.size
    hi_u = uniche % vf.size
    va, vb = vf[lo_u], vf[hi_u]
    t = va / (va - vb)

    def pos(idx):
        i = idx // (n1 * n2)
        j = (idx // n2) % n1
        k = idx % n2
        return origine[None, :] + passo * np.stack([i, j, k], 1).astype(np.float64)

    Pa, Pb = pos(lo_u), pos(hi_u)
    vert = Pa + (Pb - Pa) * t[:, None]
    # ricompone i triangoli: le liste sono state accodate a gruppi di 3
    tris = []
    off = 0
    lunghezze = [len(x) for x in ea]
    for g in range(0, len(lunghezze), 3):
        L = lunghezze[g]
        tris.append(np.stack([inv[off:off + L], inv[off + L:off + 2 * L],
                              inv[off + 2 * L:off + 3 * L]], 1))
        off += 3 * L
    tris = np.concatenate(tris)
    assert len(tris) == ntri
    return vert, tris


# ----------------------------------------------------------------------------
# Ritaglio di una mesh triangolare con un campo scalare sui vertici (tiene c > 0)
# ----------------------------------------------------------------------------

def _ritaglia(V, T, c):
    pos = c > 0
    tp = pos[T]
    n = tp.sum(1)
    parti = [T[n == 3]]
    nuovi_lo, nuovi_hi, attese = [], [], []
    for caso in (1, 2):
        Tm = T[n == caso]
        if len(Tm) == 0:
            continue
        tpm = tp[n == caso]
        solo = np.argmax(tpm if caso == 1 else ~tpm, axis=1)
        r = np.arange(len(Tm))
        a = Tm[r, solo]
        b = Tm[r, (solo + 1) % 3]
        d = Tm[r, (solo + 2) % 3]
        attese.append((caso, a, b, d, len(nuovi_lo)))
        nuovi_lo += [np.minimum(a, b), np.minimum(a, d)]
        nuovi_hi += [np.maximum(a, b), np.maximum(a, d)]
    if nuovi_lo:
        LO = np.concatenate(nuovi_lo)
        HI = np.concatenate(nuovi_hi)
        chiave = LO * np.int64(len(V)) + HI
        uniche, inv = np.unique(chiave, return_inverse=True)
        lo_u = uniche // len(V)
        hi_u = uniche % len(V)
        t = c[lo_u] / (c[lo_u] - c[hi_u])
        Vn = V[lo_u] + (V[hi_u] - V[lo_u]) * t[:, None]
        base = len(V)
        V = np.concatenate([V, Vn])
        lung = [len(x) for x in nuovi_lo]
        inizio = np.concatenate([[0], np.cumsum(lung)])
        for caso, a, b, d, g in attese:
            ab = base + inv[inizio[g]:inizio[g + 1]]
            ad = base + inv[inizio[g + 1]:inizio[g + 2]]
            if caso == 1:
                parti.append(np.stack([a, ab, ad], 1))
            else:
                parti.append(np.stack([ab, b, d], 1))
                parti.append(np.stack([ab, d, ad], 1))
    T = np.concatenate(parti)
    return _compatta(V, T)


def _compatta(V, T):
    usati = np.unique(T)
    mappa = np.full(len(V), -1, dtype=np.int64)
    mappa[usati] = np.arange(len(usati))
    return V[usati], mappa[T]


def _salda(V, T, eps):
    """Salda i vertici piu' vicini di eps ed elimina i triangoli degeneri."""
    q = np.round(V / eps).astype(np.int64)
    _, primo, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    V = V[primo]
    T = inv[T]
    ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    T = T[ok]
    Ts = np.sort(T, 1)
    _, primo = np.unique(Ts, axis=0, return_index=True)
    return _compatta(V, T[np.sort(primo)])


# ----------------------------------------------------------------------------
# Topologia
# ----------------------------------------------------------------------------

def _lati(T):
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    E = np.sort(E, 1)
    uniche, cont = np.unique(E, axis=0, return_counts=True)
    return uniche, cont


def anelli_di_bordo(T):
    """Lista di anelli chiusi (indici di vertice ordinati) lungo il bordo."""
    E, cont = _lati(T)
    B = E[cont == 1]
    vicini = {}
    for a, b in B.tolist():
        vicini.setdefault(a, []).append(b)
        vicini.setdefault(b, []).append(a)
    visti = set()
    anelli = []
    for inizio in vicini:
        if inizio in visti:
            continue
        anello = [inizio]
        visti.add(inizio)
        prec, cur = None, inizio
        while True:
            succ = [w for w in vicini[cur] if w != prec and w not in visti]
            if not succ:
                break
            prec, cur = cur, succ[0]
            visti.add(cur)
            anello.append(cur)
        anelli.append(anello)
    return anelli


def topologia(V, T):
    E, cont = _lati(T)
    chi = len(V) - len(E) + len(T)
    bordi = len(anelli_di_bordo(T))
    # componenti connesse
    padre = np.arange(len(V))

    def trova(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i
    for a, b in E.tolist():
        ra, rb = trova(a), trova(b)
        if ra != rb:
            padre[ra] = rb
    comp = len({trova(i) for i in range(len(V))})
    genere = (2 * comp - chi - bordi) / 2.0
    return {"chi": int(chi), "bordi": bordi, "componenti": comp,
            "genere": genere, "non_varieta": int((cont > 2).sum())}


# ----------------------------------------------------------------------------
# Rilassamento: lisciatura + riproiezione esatta sulla superficie e sul nodo
# ----------------------------------------------------------------------------

def _gradiente(f, P, eps=1e-4):
    G = []
    for ax in range(3):
        d = np.zeros(3)
        d[ax] = eps
        G.append((f(P + d) - f(P - d)) / (2 * eps))
    return np.stack(G, 1)


def _proietta(campo, theta, V, tipo, raggio, passo_max, giri=2):
    for _ in range(giri):
        f = lambda P: g_r3(campo, theta, P)
        g = f(V)
        J = _gradiente(f, V)                       # (n,3) complesso
        Ji, Jr = J.imag, J.real
        dx = np.zeros_like(V)
        # interni: una sola condizione, Im g = 0
        m = tipo == 0
        den = (Ji[m] ** 2).sum(1) + 1e-30
        dx[m] = -(g.imag[m] / den)[:, None] * Ji[m]
        # bordo sul nodo: Re g = Im g = 0 (minima norma)
        m = tipo == 1
        if m.any():
            a, b = Jr[m], Ji[m]
            aa, bb, ab = (a * a).sum(1), (b * b).sum(1), (a * b).sum(1)
            det = aa * bb - ab * ab
            det = np.where(np.abs(det) < 1e-30, 1e-30, det)
            l1 = (bb * g.real[m] - ab * g.imag[m]) / det
            l2 = (aa * g.imag[m] - ab * g.real[m]) / det
            dx[m] = -(l1[:, None] * a + l2[:, None] * b)
        # bordo sulla sfera limite: Im g = 0 e |x| = raggio
        m = tipo == 2
        if m.any():
            a = V[m] / np.linalg.norm(V[m], axis=1)[:, None]
            b = Ji[m]
            r1 = np.linalg.norm(V[m], axis=1) - raggio
            aa, bb, ab = np.ones(len(r1)), (b * b).sum(1), (a * b).sum(1)
            det = aa * bb - ab * ab
            det = np.where(np.abs(det) < 1e-30, 1e-30, det)
            l1 = (bb * r1 - ab * g.imag[m]) / det
            l2 = (aa * g.imag[m] - ab * r1) / det
            dx[m] = -(l1[:, None] * a + l2[:, None] * b)
        lung = np.linalg.norm(dx, axis=1)
        scala = np.minimum(1.0, passo_max / (lung + 1e-30))
        V = V + dx * scala[:, None]
    return V


def _rilassa(campo, theta, V, T, raggio, passo, iterazioni, forza=0.5, avanzamento=None):
    E, cont = _lati(T)
    nv = len(V)
    tipo = np.zeros(nv, dtype=np.int8)
    B = E[cont == 1]
    vb = np.unique(B)
    rb = np.linalg.norm(V[vb], axis=1)
    tipo[vb] = np.where(rb > raggio - 1.5 * passo, 2, 1)
    V = _proietta(campo, theta, V, tipo, raggio, passo)
    interno = tipo == 0
    for it in range(iterazioni):
        if avanzamento:
            avanzamento(it / max(iterazioni, 1))
        # media dei vicini (interni: tutti i lati; bordo: solo i lati di bordo)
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
        media = np.where(interno[:, None], somma / np.maximum(grado, 1)[:, None],
                         sb / np.maximum(gb, 1)[:, None])
        V = V + forza * (media - V)
        V = _proietta(campo, theta, V, tipo, raggio, passo)
        yield                                    # punto di pausa (un passo di lisciatura)
    return V


# ----------------------------------------------------------------------------
# Funzione principale
# ----------------------------------------------------------------------------

def _estrai(campo, theta, lo, hi, ris, raggio, avanzamento=None):
    lato = float(np.max(hi - lo))
    passo = lato / ris
    n = np.maximum(np.ceil((hi - lo) / passo).astype(int) + 1, 2)
    assi = [lo[a] + passo * np.arange(n[a]) for a in range(3)]
    X, Y, Z = np.meshgrid(*assi, indexing="ij")
    P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    val = np.empty(len(P))
    blocco = 100000
    for i in range(0, len(P), blocco):
        if avanzamento:
            avanzamento(0.8 * i / len(P))
        val[i:i + blocco] = g_r3(campo, theta, P[i:i + blocco]).imag
        yield                                    # punto di pausa (un blocco di punti)
    val[val == 0.0] = 1e-12
    if avanzamento:
        avanzamento(0.8)
    yield
    V, T = _tetraedri_marcianti(val, tuple(n), np.asarray(lo, float), passo)
    yield
    if len(T) == 0:
        return V, T, passo
    # tiene la sola fibra Re g > 0: il taglio cade esattamente sul nodo
    V, T = _ritaglia(V, T, g_r3(campo, theta, V).real)
    if len(T):
        V, T = _ritaglia(V, T, raggio * raggio - (V * V).sum(1))
    return V, T, passo


def superficie_seifert(campo, fase=0.0, risoluzione=80, raggio=6.0,
                       iterazioni=15, avanzamento=None):
    """Restituisce (V, T, anelli, info).
    fase = 0: la fibra opposta a quella che passa per l'infinito (la piu' compatta)."""
    theta = fase_polo(campo) + math.pi + fase

    def passo_av(x, testo):
        if avanzamento:
            avanzamento(x, testo)

    passo_av(0.0, "Searching the extent")
    R = float(raggio)
    V, T, _ = yield from _estrai(campo, theta, np.full(3, -R), np.full(3, R), 56, R,
                      tratto(avanzamento, 0.0, 0.15))
    if len(T) == 0:
        raise Errore("No surface found with these settings")
    passo_av(0.15, "Extracting the surface")
    margine = 2.0 * (2 * R / 56)
    lo = np.maximum(V.min(0) - margine, -R)
    hi = np.minimum(V.max(0) + margine, R)
    V, T, passo = yield from _estrai(campo, theta, lo, hi, int(risoluzione), R,
                          tratto(avanzamento, 0.15, 0.55))
    # (nessuna saldatura: creerebbe lati non-varieta)
    passo_av(0.55, "Relaxing")
    if iterazioni > 0:
        V = yield from _rilassa(campo, theta, V, T, R, passo, int(iterazioni),
                     avanzamento=tratto(avanzamento, 0.55, 0.9))
    # orientamento coerente: normale concorde con il gradiente di Im g
    C = V[T].mean(1)
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    G = _gradiente(lambda P: g_r3(campo, theta, P).imag, C)
    gira = (N * G).sum(1) < 0
    T[gira] = T[gira][:, ::-1]
    passo_av(0.9, "Border")
    yield
    anelli = anelli_di_bordo(T)
    info = topologia(V, T)
    info["tocca_limite"] = bool((np.linalg.norm(V, axis=1) > R - 2 * passo).any())
    info["vertici"] = len(V)
    info["facce"] = len(T)
    return V, T, anelli, info
