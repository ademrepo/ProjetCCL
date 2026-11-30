from ccl.dfs import dfs_iteratif
from ccl.generators import image_aleatoire, jeu_standard
from ccl.label_propagation import propagation
from ccl.verifier import verifier

I = [[1, 1, 0, 0, 1, 0],
     [1, 0, 0, 1, 1, 0],
     [0, 0, 0, 0, 0, 0],
     [1, 1, 0, 1, 0, 0],
     [0, 1, 0, 1, 1, 0]]
L_ATTENDU = [[1, 1, 0, 0, 2, 0],
             [1, 0, 0, 2, 2, 0],
             [0, 0, 0, 0, 0, 0],
             [3, 3, 0, 4, 0, 0],
             [0, 3, 0, 4, 4, 0]]


def test_exemple_enonce():
    for c in (4, 8):
        assert propagation(I, c) == (L_ATTENDU, 4)


def test_cas_limites():
    D = [[1, 0], [0, 1]]
    assert propagation(D, 4) == ([[1, 0], [0, 2]], 2)
    assert propagation(D, 8) == ([[1, 0], [0, 1]], 1)
    assert propagation([], 4) == ([], 0)
    assert propagation([[0, 0], [0, 0]], 8) == ([[0, 0], [0, 0]], 0)
    assert propagation([[1, 1], [1, 1]], 4) == ([[1, 1], [1, 1]], 1)


def test_sans_renumeroter():
    # numeros avec trous mais valides
    L, n = propagation([[1, 1, 0, 1]], 4, renumeroter=False)
    assert L == [[1, 1, 0, 3]] and n == 2
    assert verifier([[1, 1, 0, 1]], L, 4, n)[0]


def test_jeu_standard_identique_au_dfs():
    for taille in (10, 25, 40):
        for nom, img in jeu_standard(taille, seed=2):
            for c in (4, 8):
                res, n = propagation(img, c)
                ok, msg = verifier(img, res, c, n)
                assert ok, (nom, c, msg)
                assert (res, n) == dfs_iteratif(img, c), (nom, c)


def test_images_aleatoires_identiques_au_dfs():
    for seed in range(30):
        img = image_aleatoire(20, 20, 0.5, seed)
        for c in (4, 8):
            assert propagation(img, c) == dfs_iteratif(img, c)
