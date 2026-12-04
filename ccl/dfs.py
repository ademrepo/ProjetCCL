"""DFS (parcours en profondeur) : versions iterative et recursive, et deux
variantes optimisees de la version iterative sur une image aplatie en 1D.
Les quatre fonctions renvoient exactement le meme resultat."""
from .common import VOISINS_4, VOISINS_8


def dfs_iteratif(I, connexite=4):
    if connexite == 4:
        voisins = VOISINS_4
    elif connexite == 8:
        voisins = VOISINS_8
    else:
        raise ValueError("connexite doit valoir 4 ou 8")

    H = len(I)
    W = len(I[0]) if H > 0 else 0
    L = [[0] * W for _ in range(H)]
    n = 0

    for i in range(H):
        for j in range(W):
            if I[i][j] == 1 and L[i][j] == 0:
                n += 1
                L[i][j] = n
                pile = [(i, j)]
                while pile:
                    x, y = pile.pop()
                    for dx, dy in voisins:
                        a, b = x + dx, y + dy
                        if 0 <= a < H and 0 <= b < W and I[a][b] == 1 and L[a][b] == 0:
                            L[a][b] = n
                            pile.append((a, b))
    return L, n


def dfs_recursif(I, connexite=4):
    if connexite == 4:
        voisins = VOISINS_4
    elif connexite == 8:
        voisins = VOISINS_8
    else:
        raise ValueError("connexite doit valoir 4 ou 8")

    H = len(I)
    W = len(I[0]) if H > 0 else 0
    L = [[0] * W for _ in range(H)]

    def dfs(x, y, label):
        L[x][y] = label
        for dx, dy in voisins:
            a, b = x + dx, y + dy
            if 0 <= a < H and 0 <= b < W and I[a][b] == 1 and L[a][b] == 0:
                dfs(a, b, label)

    n = 0
    for i in range(H):
        for j in range(W):
            if I[i][j] == 1 and L[i][j] == 0:
                n += 1
                dfs(i, j, n)
    return L, n


def dfs_aplati(I, connexite=4):
    """DFS iteratif sur l'image aplatie : le pixel (x, y) est l'indice x*W + y.
    La pile contient des entiers au lieu de couples (x, y)."""
    if connexite == 4:
        voisins = VOISINS_4
    elif connexite == 8:
        voisins = VOISINS_8
    else:
        raise ValueError("connexite doit valoir 4 ou 8")

    H = len(I)
    W = len(I[0]) if H > 0 else 0
    pixels = [v for ligne in I for v in ligne]
    L = [0] * (H * W)
    n = 0

    for p in range(H * W):
        if pixels[p] == 1 and L[p] == 0:
            n += 1
            L[p] = n
            pile = [p]
            while pile:
                x, y = divmod(pile.pop(), W)
                for dx, dy in voisins:
                    a, b = x + dx, y + dy
                    if 0 <= a < H and 0 <= b < W:
                        q = a * W + b
                        if pixels[q] == 1 and L[q] == 0:
                            L[q] = n
                            pile.append(q)
    return [L[i * W:(i + 1) * W] for i in range(H)], n


def dfs_marquage(I, connexite=4):
    """Image aplatie avec une bordure de fond, et marquage avant empilement dans
    un tableau "a traiter" : un pixel y est efface des qu'il est empile.
    Un voisin se teste alors en une seule lecture : ni test des bords (la
    bordure vaut 0), ni double test objet / deja etiquete."""
    if connexite == 4:
        voisins = VOISINS_4
    elif connexite == 8:
        voisins = VOISINS_8
    else:
        raise ValueError("connexite doit valoir 4 ou 8")

    H = len(I)
    W = len(I[0]) if H > 0 else 0
    large = W + 2                                # largeur avec la bordure
    a_traiter = bytearray(large * (H + 2))
    for i, ligne in enumerate(I):
        debut = (i + 1) * large + 1
        a_traiter[debut:debut + W] = bytearray(ligne)
    decalages = [dx * large + dy for dx, dy in voisins]
    L = [0] * len(a_traiter)
    n = 0

    for p in range(len(a_traiter)):
        if a_traiter[p]:
            n += 1
            a_traiter[p] = 0
            L[p] = n
            pile = [p]
            while pile:
                x = pile.pop()
                for d in decalages:
                    q = x + d
                    if a_traiter[q]:
                        a_traiter[q] = 0
                        L[q] = n
                        pile.append(q)

    debuts = ((i + 1) * large + 1 for i in range(H))
    return [L[debut:debut + W] for debut in debuts], n

