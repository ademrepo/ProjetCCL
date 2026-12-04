"""Tests des outils de benchmark (statistiques, mesures, preparation des graphes)."""
import statistics

import pytest

pytest.importorskip("psutil")

from benchmark.run_benchmarks import COLONNES, mesures, statistiques


def test_statistiques():
    s = statistiques([1.0, 2.0, 6.0])
    assert s["temps_moyen_s"] == pytest.approx(3.0)
    assert s["temps_median_s"] == pytest.approx(2.0)
    assert s["temps_ecart_type_s"] == pytest.approx(statistics.stdev([1.0, 2.0, 6.0]))
    assert s["nb_mesures"] == 3


def test_statistiques_une_seule_mesure_sans_ecart_type():
    assert statistiques([5.0])["temps_ecart_type_s"] is None


def test_mesures_sur_plusieurs_graines_et_repetitions():
    notes = {}
    cas = {"algorithme": "union_find", "connexite": 4, "taille": 10,
           "image": "aleatoire_0.5", "graines": [0, 1], "repetitions": 3,
           "tracemalloc": False}
    mesures(cas, lambda **valeurs: notes.update(valeurs))
    assert notes["statut"] == "ok"
    assert notes["nb_mesures"] == 6
    assert notes["graines"] == "0 1"
    assert notes["temps_median_s"] > 0
    notes.pop("etape")
    assert set(notes) <= set(COLONNES)


def test_barres_d_erreur_des_graphes():
    pytest.importorskip("matplotlib")
    from benchmark.plots import points_avec_erreurs

    lignes = [
        {"H": "50", "temps_median_s": "2.0", "temps_ecart_type_s": "0.5"},
        {"H": "20", "temps_median_s": "1.0", "temps_ecart_type_s": "3.0"},
        {"H": "100", "temps_median_s": "", "temps_ecart_type_s": ""},
    ]
    x, y, bas, haut = points_avec_erreurs(lignes, "temps_median_s", "temps_ecart_type_s")
    assert (x, y) == ([20, 50], [1.0, 2.0])
    assert haut == [3.0, 0.5]
    assert bas[0] < 1.0          # en echelle log, la barre ne doit pas atteindre 0
    assert bas[1] == 0.5
