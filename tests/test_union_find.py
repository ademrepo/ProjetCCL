"""
Tests de union_find.py.
Lancer :  python test_union_find.py   (ou  pytest test_union_find.py)
"""
import random

from union_find import (ccl_union_find, ccl_union_find_naif,
                         compter_composantes_ligne_par_ligne,
                         find_optimise, join_naif, join_optimise)

VERSIONS = [ccl_union_find_naif, ccl_union_find]

EXEMPLE = [
    [1, 1, 0, 0, 1, 0],
    [1, 0, 0, 1, 1, 0],
    [0, 0, 0, 0, 0, 0],
    [1, 1, 0, 1, 0, 0],
    [0, 1, 0, 1, 1, 0],
]

ATTENDU = [
    [1, 1, 0, 0, 2, 0],
    [1, 0, 0, 2, 2, 0],
    [0, 0, 0, 0, 0, 0],
    [3, 3, 0, 4, 0, 0],
    [0, 3, 0, 4, 4, 0],
]


def test_exemple_du_sujet():
    for f in VERSIONS:
        for c in (4, 8):
            labels, k = f(EXEMPLE, c)
            assert k == 4
            assert labels == ATTENDU


def test_image_vide():
    for f in VERSIONS:
        assert f([], 4) == ([], 0)
        assert f([[]], 8) == ([[]], 0)


def test_que_du_fond():
    image = [[0] * 5 for _ in range(4)]
    for f in VERSIONS:
        for c in (4, 8):
            labels, k = f(image, c)
            assert k == 0
            assert labels == image


def test_image_pleine():
    image = [[1] * 7 for _ in range(5)]
    for f in VERSIONS:
        for c in (4, 8):
            labels, k = f(image, c)
            assert k == 1
            assert labels == image  # tout a 1


def test_damier_4_vs_8():
    # en 4-connexite chaque case 1 est isolee, en 8 tout est relie par les diagonales
    image = [[(i + j + 1) % 2 for j in range(6)] for i in range(6)]
    for f in VERSIONS:
        _, k4 = f(image, 4)
        _, k8 = f(image, 8)
        assert k4 == 18
        assert k8 == 1


def test_forme_en_U():
    # les deux branches recoivent des labels differents puis sont fusionnees
    image = [
        [1, 0, 1],
        [1, 0, 1],
        [1, 1, 1],
    ]
    for f in VERSIONS:
        labels, k = f(image, 4)
        assert k == 1
        assert labels == image


def test_diagonale_haut_droite():
    # cas qui n'est fusionne qu'en 8-connexite par le voisin haut-droite
    image = [
        [0, 1],
        [1, 0],
    ]
    for f in VERSIONS:
        assert f(image, 4)[1] == 2
        assert f(image, 8) == ([[0, 1], [1, 0]], 1)


def test_connexite_invalide():
    for f in VERSIONS:
        try:
            f(EXEMPLE, 6)
            assert False, "aurait du lever ValueError"
        except ValueError:
            pass


def _nombre_composantes_bfs(image, c):
    """Reference simple (parcours en largeur) pour comparer."""
    h, w = len(image), len(image[0])
    vus = [[False] * w for _ in range(h)]
    voisins = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if c == 8:
        voisins += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    k = 0
    for i in range(h):
        for j in range(w):
            if image[i][j] == 1 and not vus[i][j]:
                k += 1
                file = [(i, j)]
                vus[i][j] = True
                while file:
                    x, y = file.pop()
                    for dx, dy in voisins:
                        a, b = x + dx, y + dy
                        if 0 <= a < h and 0 <= b < w and image[a][b] == 1 and not vus[a][b]:
                            vus[a][b] = True
                            file.append((a, b))
    return k


def test_images_aleatoires():
    random.seed(0)
    for _ in range(200):
        h, w = random.randint(1, 15), random.randint(1, 15)
        densite = random.random()
        image = [[1 if random.random() < densite else 0 for _ in range(w)] for _ in range(h)]
        for c in (4, 8):
            ref = _nombre_composantes_bfs(image, c)
            res_naif = ccl_union_find_naif(image, c)
            res_opt = ccl_union_find(image, c)
            assert res_naif[1] == ref
            assert res_opt == res_naif  # meme numerotation pour les deux versions


def test_union_renvoie_booleen():
    parent, rang = [0, 1, 2, 3], [0, 0, 0, 0]
    assert join_optimise(parent, rang, 1, 2) is True
    assert join_optimise(parent, rang, 2, 1) is False   # deja meme racine
    assert join_optimise(parent, rang, 3, 1) is True
    assert join_optimise(parent, rang, 3, 2) is False
    p2 = [0, 1, 2]
    assert join_naif(p2, 1, 2) is True
    assert join_naif(p2, 2, 1) is False


def test_find_iteratif_compresse_le_chemin():
    # chaine 0 <- 1 <- 2 <- ... <- n-1, bien plus longue que la limite de recursion
    n = 100_000
    parent = [0] + list(range(n - 1))
    assert find_optimise(parent, n - 1) == 0
    assert all(parent[x] == 0 for x in range(n))      # tout pointe sur la racine


def test_grande_image_sans_recursion():
    # serpentin : une seule composante tres longue
    h, w = 300, 300
    image = [[1 if (i % 2 == 0 or (i % 4 == 1 and j == w - 1)
                    or (i % 4 == 3 and j == 0)) else 0 for j in range(w)]
             for i in range(h)]
    for c in (4, 8):
        assert ccl_union_find(image, c)[1] == 1
#        assert compter_composantes_ligne_par_ligne(image, c) == 1


#def test_ligne_par_ligne():
#    assert compter_composantes_ligne_par_ligne([], 4) == 0
#    assert compter_composantes_ligne_par_ligne([[]], 8) == 0
#    for c in (4, 8):
#        assert compter_composantes_ligne_par_ligne(EXEMPLE, c) == 4
#    image = [[(i + j + 1) % 2 for j in range(6)] for i in range(6)]
#    assert compter_composantes_ligne_par_ligne(image, 4) == 18
#    assert compter_composantes_ligne_par_ligne(image, 8) == 1
#    random.seed(1)
#    for _ in range(300):
#        h, w = random.randint(1, 20), random.randint(1, 20)
#        d = random.random()
#        image = [[1 if random.random() < d else 0 for _ in range(w)] for _ in range(h)]
#        for c in (4, 8):
#            assert compter_composantes_ligne_par_ligne(image, c) == _nombre_composantes_bfs(image, c)
#
#
#if __name__ == "__main__":
#    tests = [v for nom, v in list(globals().items()) if nom.startswith("test_")]
#    for t in tests:
#        t()
#        print("OK  ", t.__name__)
#    print(f"{len(tests)} tests passes")
