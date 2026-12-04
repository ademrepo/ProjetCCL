"""Tests du script de profilage (ignores si les profileurs ne sont pas installes)."""
import pytest

pytest.importorskip("line_profiler")
pytest.importorskip("memory_profiler")

from benchmark.profilage import CIBLES, main, profiler_memoire, profiler_temps
from ccl import ALGORITHMS
from ccl.generators import image_aleatoire

IMAGE = image_aleatoire(12, 12, 0.5)


def test_cibles_sont_des_algorithmes_enregistres():
    assert {"dfs_iteratif", "union_find", "propagation"} <= set(CIBLES) <= set(ALGORITHMS)


@pytest.mark.parametrize("nom", CIBLES)
def test_profil_de_temps_ligne_par_ligne(nom):
    rapport = profiler_temps(nom, IMAGE, 4)
    assert "% Time" in rapport
    for fonction in CIBLES[nom].fonctions:
        assert f"def {fonction.__name__}(" in rapport


@pytest.mark.parametrize("nom", CIBLES)
def test_profil_de_memoire_ligne_par_ligne(nom):
    rapport = profiler_memoire(nom, IMAGE, 8)
    assert "Mem usage" in rapport
    assert f"def {CIBLES[nom].fonctions[0].__name__}(" in rapport


def test_ligne_de_commande_ecrit_les_rapports(tmp_path, capsys):
    main(["--algos", "union_find", "--taille", "10", "--taille-memoire", "10",
          "--sorties", str(tmp_path)])
    assert sorted(f.name for f in tmp_path.iterdir()) == [
        "profilage_memoire_union_find.txt", "profilage_temps_union_find.txt"]
    assert "ccl_deux_passes" in capsys.readouterr().out
