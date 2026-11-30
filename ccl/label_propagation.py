"""Methode naive : propagation des labels par balayages repetes."""
from .common import VOISINS_4, VOISINS_8


def propagation(I, connexite=4, renumeroter=True):
    if connexite == 4:
        voisins = VOISINS_4
    elif connexite == 8:
        voisins = VOISINS_8
    else:
        raise ValueError("connexite doit valoir 4 ou 8")

    H = len(I)
    W = len(I[0]) if H > 0 else 0
    L = [[0] * W for _ in range(H)]

    # etape 1 : un numero different par pixel noir
    cpt = 1
    for i in range(H):
        for j in range(W):
            if I[i][j] == 1:
                L[i][j] = cpt
                cpt += 1

    # etape 2 : on propage le plus petit numero, aller puis retour, jusqu'a stabilite
    aller = [(i, j) for i in range(H) for j in range(W)]
    retour = aller[::-1]
    changement = True
    while changement:
        changement = False
        for ordre in (aller, retour):
            for i, j in ordre:
                actuel = L[i][j]
                if actuel == 0:
                    continue
                m = actuel
                for dx, dy in voisins:
                    a, b = i + dx, j + dy
                    if 0 <= a < H and 0 <= b < W:
                        v = L[a][b]
                        if v != 0 and v < m:
                            m = v
                if m < actuel:
                    L[i][j] = m
                    changement = True

    # etape 3 : numeros consecutifs 1, 2, 3, ... dans l'ordre de lecture
    if renumeroter:
        table = {}
        for i in range(H):
            for j in range(W):
                v = L[i][j]
                if v != 0:
                    if v not in table:
                        table[v] = len(table) + 1
                    L[i][j] = table[v]
        return L, len(table)

    return L, len({v for ligne in L for v in ligne if v != 0})
