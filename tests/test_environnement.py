"""Tests de l'enregistrement de l'environnement de mesure."""
import json
import platform

import pytest

pytest.importorskip("psutil")

from benchmark.environnement import FICHIER, decrire, enregistrer
from benchmark.run_benchmarks import lancer


def test_decrire():
    env = decrire()
    assert env["python"] == platform.python_version()
    assert env["cpu"]
    assert env["coeurs_logiques"] >= 1
    assert env["ram_totale_gio"] > 0
    assert env["os"]
    assert env["date"]


def test_enregistrer(tmp_path):
    chemin = enregistrer(str(tmp_path), {"graines": [0, 1]})
    assert chemin == str(tmp_path / FICHIER)
    with open(chemin, encoding="utf-8") as f:
        contenu = json.load(f)
    assert contenu["python"] == platform.python_version()
    assert contenu["benchmark"] == {"graines": [0, 1]}


def test_le_benchmark_enregistre_l_environnement_avec_les_resultats(tmp_path):
    lancer((5,), [], str(tmp_path), repetitions=2, delai=60, avec_tracemalloc=False,
           graines=(3,))
    with open(tmp_path / FICHIER, encoding="utf-8") as f:
        contenu = json.load(f)
    assert contenu["benchmark"] == {"tailles": [5], "algorithmes": [], "repetitions": 2,
                                    "graines": [3], "delai_s": 60, "tracemalloc": False}
