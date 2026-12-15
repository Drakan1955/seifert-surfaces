# Seifert Surfaces - controlli sulla superficie calcolata (solo NumPy)
#
#  - polinomio di Alexander del bordo, ricavato direttamente dalla curva generata
#    (proiezione, incroci, matrice di Alexander di Wirtinger): serve a confermare che il
#    bordo della superficie sia davvero il nodo voluto;
#  - distanza minima tra punti del bordo lontani lungo il bordo stesso (il tubo del bordo
#    non deve toccare se stesso).

import numpy as np

_PRIMO = 2147483629          # primo < 2^31: i prodotti stanno in int64


def normalizza(co):
    """Toglie gli zeri agli estremi e rende positivo il coefficiente di grado massimo."""
    co = [int(c) for c in co]
    while co and co[-1] == 0:
        co.pop()
    while co and co[0] == 0:
        co.pop(0)
    if not co:
        return [0]
    if co[-1] < 0:
        co = [-c for c in co]
    return co


def orienta_anelli(T, anelli):
    """Orienta ogni anello di bordo come i triangoli (le facce sono gia' coerenti)."""
    diretti = set()
    for a, b, c in T.tolist():
        diretti.update(((a, b), (b, c), (c, a)))
    return [a if (a[0], a[1]) in diretti else a[::-1] for a in anelli]


def _ricampiona(C, passo):
    C2 = np.vstack([C, C[:1]])
    d = np.linalg.norm(np.diff(C2, axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(d)])
    n = max(int(s[-1] / passo), 24)
    t = np.linspace(0.0, s[-1], n, endpoint=False)
    return np.stack([np.interp(t, s, C2[:, k]) for k in range(3)], 1)


def _incroci(curve):
    """Incroci della proiezione sul piano xy: (comp_sopra, pos_sopra, comp_sotto,
    pos_sotto, segno), con pos = indice del segmento + frazione."""
    A = np.concatenate(curve)
    B = np.concatenate([np.roll(c, -1, axis=0) for c in curve])
    comp = np.concatenate([np.full(len(c), i) for i, c in enumerate(curve)])
    idx = np.concatenate([np.arange(len(c)) for c in curve])
    lun = np.array([len(c) for c in curve])
    a2, d2 = A[:, :2], (B - A)[:, :2]
    N = len(A)
    out = []
    for i0 in range(0, N, 400):
        i1 = min(N, i0 + 400)
        p, r = a2[i0:i1, None, :], d2[i0:i1, None, :]
        q, s = a2[None, :, :], d2[None, :, :]
        rxs = r[..., 0] * s[..., 1] - r[..., 1] * s[..., 0]
        qp = q - p
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (qp[..., 0] * s[..., 1] - qp[..., 1] * s[..., 0]) / rxs
            u = (qp[..., 0] * r[..., 1] - qp[..., 1] * r[..., 0]) / rxs
        ok = (np.abs(rxs) > 1e-14) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1)
        for ii, j in zip(*np.nonzero(ok)):
            i = ii + i0
            if i >= j:
                continue
            if comp[i] == comp[j] and (idx[j] - idx[i]) % lun[comp[i]] in (0, 1, lun[comp[i]] - 1):
                continue
            ti, tj = t[ii, j], u[ii, j]
            zi = A[i, 2] + ti * (B[i, 2] - A[i, 2])
            zj = A[j, 2] + tj * (B[j, 2] - A[j, 2])
            o, w, to, tw = (i, j, ti, tj) if zi > zj else (j, i, tj, ti)
            do, dw = d2[o], d2[w]
            segno = 1 if dw[0] * do[1] - dw[1] * do[0] > 0 else -1
            out.append((comp[o], idx[o] + to, comp[w], idx[w] + tw, segno))
    return out


def _det_mod(M):
    M = M % _PRIMO
    n = len(M)
    det = 1
    for c in range(n):
        nz = np.nonzero(M[c:, c])[0]
        if len(nz) == 0:
            return 0
        piv = c + int(nz[0])
        if piv != c:
            M[[c, piv]] = M[[piv, c]]
            det = (-det) % _PRIMO
        det = det * int(M[c, c]) % _PRIMO
        inv = pow(int(M[c, c]), _PRIMO - 2, _PRIMO)
        f = (M[c + 1:, c] * inv) % _PRIMO
        M[c + 1:, c:] = (M[c + 1:, c:] - (f[:, None] * M[c, c:][None, :]) % _PRIMO) % _PRIMO
    return det


def alexander_curve(curve, campioni=1500, seme=0):
    """Polinomio di Alexander (coefficienti dal grado piu' basso, normalizzati) del link
    formato dalle curve chiuse orientate 'curve' (liste di punti (n,3))."""
    rng = np.random.default_rng(seme)
    Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))      # direzione di proiezione generica
    curve = [np.asarray(c, float) @ Q for c in curve]
    tot = sum(np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1).sum()
              for c in curve)
    curve = [_ricampiona(c, tot / campioni) for c in curve]
    X = _incroci(curve)
    if not X:
        return [1]
    # archi: i sottopassaggi spezzano le curve
    sotto = {}
    for k, (_co, _po, cw, pw, _sg) in enumerate(X):
        sotto.setdefault(cw, []).append((pw, k))
    arco_dopo, arco_prima, inizi = {}, {}, {}
    narchi = 0
    for ci in range(len(curve)):
        lst = sorted(sotto.get(ci, []))
        if not lst:
            inizi[ci] = [(0.0, narchi)]
            narchi += 1
            continue
        ids = []
        for pos, k in lst:
            ids.append((pos, narchi, k))
            narchi += 1
        inizi[ci] = [(p, a) for p, a, _ in ids]
        for m, (_pos, a, k) in enumerate(ids):
            arco_dopo[k] = a
            arco_prima[k] = ids[m - 1][1]

    def arco_in(ci, pos):
        prima = [a for p, a in inizi[ci] if p <= pos]
        return prima[-1] if prima else inizi[ci][-1][1]

    righe = [(arco_in(co, po), arco_prima[k], arco_dopo[k], sg)
             for k, (co, po, _cw, _pw, sg) in enumerate(X)]
    n = len(X)
    if narchi != n:
        return None
    xs = list(range(2, 2 * n + 6))
    vals = []
    for t in xs:
        M = np.zeros((n, n), dtype=np.int64)
        for r, (ao, ai, au, sg) in enumerate(righe):
            M[r, ao] += 1 - t
            if sg > 0:
                M[r, ai] += t
                M[r, au] -= 1
            else:
                M[r, ai] -= 1
                M[r, au] += t
        vals.append(_det_mod(M[1:, 1:]))
    # interpolazione (Newton) modulo il primo, poi coefficienti con segno
    m = len(xs)
    coef = list(vals)
    for j in range(1, m):
        for i in range(m - 1, j - 1, -1):
            coef[i] = (coef[i] - coef[i - 1]) * pow(xs[i] - xs[i - j], _PRIMO - 2, _PRIMO) % _PRIMO
    poli = [0] * m
    for i in range(m - 1, -1, -1):
        nuovo = [0] * m
        for d in range(m - 1):
            nuovo[d + 1] = (nuovo[d + 1] + poli[d]) % _PRIMO
            nuovo[d] = (nuovo[d] - xs[i] * poli[d]) % _PRIMO
        nuovo[0] = (nuovo[0] + coef[i]) % _PRIMO
        poli = nuovo
    return normalizza([c - _PRIMO if c > _PRIMO // 2 else c for c in poli])


def nodo_del_bordo_giusto(V, T, anelli, atteso):
    """True/False se il bordo ha il polinomio di Alexander 'atteso'; None se non si sa."""
    if not atteso or not anelli:
        return None
    try:
        trovato = alexander_curve([V[np.asarray(a)] for a in orienta_anelli(T, anelli)])
    except (ValueError, IndexError, np.linalg.LinAlgError):
        return None
    if trovato is None:
        return None
    return trovato == normalizza(atteso)


def distanza_tra_bordi(V, anelli, salto):
    """Distanza minima tra due punti del bordo che, lungo il bordo, distano piu' di 'salto'
    (punti di anelli diversi: sempre). Serve a sapere se il tubo del bordo tocca se stesso."""
    pezzi = []
    for ia, a in enumerate(anelli):
        P = V[np.asarray(a)]
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        L = s[-1] + np.linalg.norm(P[-1] - P[0])
        pezzi.append((ia, P, s, L))
    minimo = np.inf
    for ia, Pa, sa, La in pezzi:
        for ib, Pb, sb, _Lb in pezzi:
            if ib < ia:
                continue
            for i0 in range(0, len(Pa), 1000):
                D = np.linalg.norm(Pa[i0:i0 + 1000, None, :] - Pb[None, :, :], axis=2)
                if ia == ib:
                    ds = np.abs(sa[i0:i0 + 1000, None] - sb[None, :])
                    ds = np.minimum(ds, La - ds)
                    D = np.where(ds < salto, np.inf, D)
                minimo = min(minimo, float(D.min()))
    return minimo
