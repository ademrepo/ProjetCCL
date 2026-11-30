import random

import pytest

from ccl import ALGORITHMS
from ccl.common import valider_image_binaire
from ccl.dfs import dfs_iteratif
from ccl.generators import image_aleatoire, jeu_standard
from ccl.verifier import verifier

I = [[1, 1, 0, 0, 1, 0],
     [1, 0, 0, 1, 1, 0],
     [0, 0, 0, 0, 0, 0],
     [1, 1, 0, 1, 0, 0],
     [0, 1, 0, 1, 1, 0]]
L = [[1, 1, 0, 0, 2, 0],
     [1, 0, 0, 2, 2, 0],
     [0, 0, 0, 0, 0, 0],
     [3, 3, 0, 4, 0, 0],
     [0, 3, 0, 4, 4, 0]]
IMAGES_INVALIDES = [
    [[2, 2]],                   # valeur hors 0/1
    [[0, -1]],
    [[0, 255]],
    [[1.0, 0]],                 # pas un entier
    [[1, 0], [1]],              # lignes de longueurs differentes
    [[], [1]],
    [(1, 0)],                   # pas une liste de listes
]


def doit_echouer(I, L, controle, connexite=4, n=None):
    ok, msg = verifier(I, L, connexite, n)
    assert not ok and controle in msg, (controle, ok, msg)


def test_exemple_enonce():
    for c in (4, 8):
        assert verifier(I, L, c, 4) == (True, "OK")


def test_cas_valides():
    # numeros avec trous, image vide, tout a 0
    assert verifier([[1, 1, 0, 1]], [[1, 1, 0, 5]])[0]
    assert verifier([], [])[0]
    assert verifier([[0, 0], [0, 0]], [[0, 0], [0, 0]], 8, 0)[0]


def test_chaque_controle_attrape_son_erreur():
    doit_echouer([[1, 1], [0, 0]], [[1, 1]], "taille")
    doit_echouer([[1, 1], [0, 0]], [[1, 1], [0]], "taille")
    doit_echouer([[1, 1, 0, 1]], [[1, 0, 0, 2]], "Controle 1")
    doit_echouer([[1, 0, 0, 1]], [[1, 7, 0, 2]], "Controle 2")
    doit_echouer([[1, 1, 0, 1]], [[1, 2, 0, 3]], "Controle 3")
    doit_echouer([[1, 1, 0, 1]], [[1, 1, 0, 1]], "Controle 4")
    doit_echouer([[1, 1, 0, 1]], [[1, 1, 0, 2]], "nombre annonce", n=3)


def test_diagonale():
    D = [[1, 0], [0, 1]]
    assert verifier(D, [[1, 0], [0, 2]], 4)[0]
    assert verifier(D, [[1, 0], [0, 1]], 8)[0]
    doit_echouer(D, [[1, 0], [0, 1]], "Controle 4", connexite=4)
    doit_echouer(D, [[1, 0], [0, 2]], "Controle 3", connexite=8)


@pytest.mark.parametrize("nom", ALGORITHMS)
@pytest.mark.parametrize("c", [4, 8])
def test_tous_les_algos_sur_le_jeu_standard(nom, c):
    for taille in (10, 25):
        for nom_image, img in jeu_standard(taille, seed=1):
            res, n = ALGORITHMS[nom](img, c)
            ok, msg = verifier(img, res, c, n)
            assert ok, (nom_image, taille, msg)


def test_resultats_abimes_detectes():
    rng = random.Random(0)
    for seed in range(40):
        img = image_aleatoire(15, 15, rng.choice([0.3, 0.5, 0.7]), seed)
        for c in (4, 8):
            res, n = dfs_iteratif(img, c)
            noirs = [(i, j) for i in range(15) for j in range(15) if img[i][j] == 1]
            if not noirs:
                continue
            i, j = rng.choice(noirs)
            faux = [r[:] for r in res]
            faux[i][j] = 0
            assert not verifier(img, faux, c)[0]
            if n >= 2:
                autre = rng.choice([k for k in range(1, n + 1) if k != res[i][j]])
                faux = [r[:] for r in res]
                faux[i][j] = autre
                assert not verifier(img, faux, c)[0]


def test_validation_accepte_les_images_binaires():
    for image in ([], [[]], [[0, 1], [1, 0]], I):
        valider_image_binaire(image)


@pytest.mark.parametrize("image", IMAGES_INVALIDES)
def test_validation_refuse_le_reste(image):
    with pytest.raises(ValueError):
        valider_image_binaire(image)
    with pytest.raises(ValueError):
        verifier(image, [[0]])
