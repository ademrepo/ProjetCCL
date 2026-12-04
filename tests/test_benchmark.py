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


def _ligne(algo, taille, image, connexite, statut="ok", temps="1.0"):
    return {"algorithme": algo, "H": str(taille), "image": image, "connexite": str(connexite),
            "statut": statut, "temps_median_s": temps if statut == "ok" else ""}


def test_algos_absents_de_la_comparaison_c4_c8():
    pytest.importorskip("matplotlib")
    from benchmark.plots import algos_absents

    lignes = []
    for c in (4, 8):
        lignes.append(_ligne("union_find", 1000, "damier", c))
        lignes.append(_ligne("union_find", 1000, "serpentin", c))
        lignes.append(_ligne("propagation", 200, "damier", c))
        lignes.append(_ligne("dfs_recursif", 1000, "damier", c))
        lignes.append(_ligne("dfs_recursif", 1000, "serpentin", c, statut="echec"))
        lignes.append(_ligne("dfs_iteratif", 1000, "damier", c, statut="echec"))

    absents = algos_absents(lignes, 1000)
    assert "union_find" not in absents
    assert absents["propagation"] == "absent : limite a 200"
    assert absents["dfs_recursif"] == "incomplet : sans resultat sur serpentin"
    assert absents["dfs_iteratif"] == "absent : aucun resultat"


def test_comparaison_c4_c8_signale_les_absents_et_met_la_legende_dessous(tmp_path, monkeypatch):
    pytest.importorskip("matplotlib")
    from benchmark import plots

    lignes = [_ligne("union_find", 1000, "damier", c) for c in (4, 8)]
    lignes += [_ligne("propagation", 200, "damier", c) for c in (4, 8)]
    figures = []
    monkeypatch.setattr(plots.plt, "close", figures.append)
    assert plots.tracer_comparaison_c4_c8(lignes, str(tmp_path / "c.png"))
    figure = figures[0]
    axe = figure.axes[0]
    assert "propagation" in axe.get_title()
    figure.canvas.draw()
    legende = figure.legends[0].get_window_extent()
    assert legende.y1 <= axe.get_tightbbox().y0 + 1      # entierement sous le graphe
    monkeypatch.undo()
    plots.plt.close(figure)
