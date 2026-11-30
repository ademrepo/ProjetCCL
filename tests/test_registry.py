"""Tests croises : valables pour tout algorithme enregistre dans ALGORITHMS."""
import random

import pytest

from ccl import ALGORITHMS, valider_image_binaire, verifier
from ccl.generators import image_aleatoire

NB_IMAGES = 200
COTE_MAX = 20   # assez petit pour que le DFS recursif tienne sans reglage


def images_aleatoires(nb=NB_IMAGES, seed=0):
    rng = random.Random(seed)
    for k in range(nb):
        H, W = rng.randint(1, COTE_MAX), rng.randint(1, COTE_MAX)
        yield image_aleatoire(H, W, rng.random(), seed=k)


def numeros_dans_l_ordre_de_lecture(labels):
    return list(dict.fromkeys(v for ligne in labels for v in ligne if v != 0))


@pytest.mark.parametrize("c", [4, 8])
def test_tous_les_algos_donnent_les_memes_labels(c):
    for k, image in enumerate(images_aleatoires()):
        valider_image_binaire(image)
        resultats = {nom: f(image, c) for nom, f in ALGORITHMS.items()}
        reference = next(iter(resultats.values()))
        for nom, (labels, n) in resultats.items():
            ok, msg = verifier(image, labels, c, n)
            assert ok, (k, nom, msg)
            assert (labels, n) == reference, (k, nom)
            assert numeros_dans_l_ordre_de_lecture(labels) == list(range(1, n + 1)), (k, nom)


@pytest.mark.parametrize("nom", ALGORITHMS)
def test_interface_commune(nom):
    f = ALGORITHMS[nom]
    assert f([], 4) == ([], 0)
    assert f([[]], 8) == ([[]], 0)
    diagonale = [[1, 0], [0, 1]]
    assert f(diagonale) == ([[1, 0], [0, 2]], 2)        # connectivity=4 par defaut
    assert f(diagonale, connectivity=8) == ([[1, 0], [0, 1]], 1)
    assert diagonale == [[1, 0], [0, 1]]                # l'entree n'est pas modifiee
    with pytest.raises(ValueError):
        f(diagonale, 6)
