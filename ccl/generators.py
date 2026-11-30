import random


def image_aleatoire(H, W, densite, seed=0):
    rng = random.Random(seed)
    return [[1 if rng.random() < densite else 0 for _ in range(W)] for _ in range(H)]


def damier(H, W):
    return [[(i + j) % 2 for j in range(W)] for i in range(H)]


def points_isoles(H, W):
    return [[1 if i % 2 == 0 and j % 2 == 0 else 0 for j in range(W)] for i in range(H)]


def bloc_plein(H, W):
    return [[1] * W for _ in range(H)]


def serpentin(H, W):
    g = [[0] * W for _ in range(H)]
    for i in range(0, H, 2):
        g[i] = [1] * W
        if i + 2 < H:
            g[i + 1][W - 1 if (i // 2) % 2 == 0 else 0] = 1
    return g


def rectangles(H, W, nb, seed=0):
    rng = random.Random(seed)
    g = [[0] * W for _ in range(H)]
    for _ in range(nb):
        h = rng.randint(1, max(1, H // 4))
        w = rng.randint(1, max(1, W // 4))
        i = rng.randint(0, H - h)
        j = rng.randint(0, W - w)
        for a in range(i, i + h):
            for b in range(j, j + w):
                g[a][b] = 1
    return g


def densite(I):
    H = len(I)
    W = len(I[0]) if H > 0 else 0
    if H * W == 0:
        return 0.0
    return sum(sum(ligne) for ligne in I) / (H * W)


def jeu_standard(taille, seed=0):
    images = []
    for d in (0.1, 0.3, 0.5, 0.7, 0.9):
        images.append((f"aleatoire_{d}", image_aleatoire(taille, taille, d, seed)))
    images.append(("damier", damier(taille, taille)))
    images.append(("points_isoles", points_isoles(taille, taille)))
    images.append(("bloc_plein", bloc_plein(taille, taille)))
    images.append(("serpentin", serpentin(taille, taille)))
    images.append(("rectangles", rectangles(taille, taille, max(1, taille // 5), seed)))
    return images
