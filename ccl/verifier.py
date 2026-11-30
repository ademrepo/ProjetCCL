"""Verificateur d'etiquetage, independant de l'algorithme utilise."""
from collections import deque

from .common import VOISINS_4, VOISINS_8, valider_image_binaire


def verifier(I, L, connexite=4, n=None):
    if connexite == 4:
        voisins = VOISINS_4
    elif connexite == 8:
        voisins = VOISINS_8
    else:
        raise ValueError("connexite doit valoir 4 ou 8")
    valider_image_binaire(I)

    H = len(I)
    W = len(I[0]) if H > 0 else 0

    if len(L) != H or any(len(ligne) != W for ligne in L):
        return False, "La taille de L ne correspond pas a celle de I"

    positions = {}
    for i in range(H):
        for j in range(W):
            if I[i][j] == 1:
                if L[i][j] <= 0:
                    return False, f"Controle 1 : le pixel noir ({i},{j}) n'a pas de numero positif (L = {L[i][j]})"
                positions.setdefault(L[i][j], []).append((i, j))
            elif L[i][j] != 0:
                return False, f"Controle 2 : le pixel du fond ({i},{j}) a le numero {L[i][j]} au lieu de 0"

    for i in range(H):
        for j in range(W):
            if I[i][j] == 1:
                for dx, dy in voisins:
                    a, b = i + dx, j + dy
                    if 0 <= a < H and 0 <= b < W and I[a][b] == 1 and L[a][b] != L[i][j]:
                        return False, f"Controle 3 : ({i},{j}) et ({a},{b}) sont voisins mais ont les numeros {L[i][j]} et {L[a][b]}"

    vus = [[False] * W for _ in range(H)]
    for numero, liste in positions.items():
        x0, y0 = liste[0]
        vus[x0][y0] = True
        file = deque([(x0, y0)])
        compte = 1
        while file:
            x, y = file.popleft()
            for dx, dy in voisins:
                a, b = x + dx, y + dy
                if 0 <= a < H and 0 <= b < W and not vus[a][b] and L[a][b] == numero:
                    vus[a][b] = True
                    compte += 1
                    file.append((a, b))
        if compte != len(liste):
            perdu = next(p for p in liste if not vus[p[0]][p[1]])
            return False, (f"Controle 4 : le numero {numero} est utilise par des groupes separes : "
                           f"({x0},{y0}) et ({perdu[0]},{perdu[1]}) ne sont pas relies")

    if n is not None and n != len(positions):
        return False, f"Le nombre annonce ({n}) ne correspond pas au nombre de numeros differents ({len(positions)})"

    return True, "OK"
