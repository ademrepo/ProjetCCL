"""Profilage ligne par ligne des algorithmes principaux : temps (line_profiler)
et memoire (memory_profiler).

Lancer depuis la racine du projet :

    python -m benchmark.profilage
    python -m benchmark.profilage --algos union_find --outil temps --taille 300

Les rapports sont affiches et ecrits dans benchmark/results/.
Voir docs/benchmark.md.
"""
import argparse
import io
import os
from collections import namedtuple

from ccl import ALGORITHMS
from ccl.dfs import dfs_aplati, dfs_iteratif, dfs_marquage
from ccl.generators import fabriques_jeu_standard
from ccl.label_propagation import propagation
from ccl.union_find import (ccl_deux_passes, find_naif, find_optimise, join_naif,
                            join_optimise)

SORTIES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
TAILLE_TEMPS = 200
TAILLE_MEMOIRE = 100        # memory_profiler relit la memoire a chaque ligne : tres lent

# fonctions : celles profilees ligne par ligne en temps ; la premiere est la
# fonction principale, la seule profilee en memoire. options : ses arguments en plus.
Cible = namedtuple("Cible", "fonctions options")
CIBLES = {
    "dfs_iteratif": Cible([dfs_iteratif], {}),
    "dfs_aplati": Cible([dfs_aplati], {}),
    "dfs_marquage": Cible([dfs_marquage], {}),
    "union_find_naif": Cible([ccl_deux_passes, join_naif, find_naif], {"optimise": False}),
    "union_find": Cible([ccl_deux_passes, join_optimise, find_optimise], {"optimise": True}),
    "propagation": Cible([propagation], {}),
}


def profiler_temps(nom, image, connexite):
    """Rapport de line_profiler pour un appel de ALGORITHMS[nom]."""
    from line_profiler import LineProfiler

    profileur = LineProfiler()
    for fonction in CIBLES[nom].fonctions:
        profileur.add_function(fonction)
    profileur.runcall(ALGORITHMS[nom], image, connexite)
    sortie = io.StringIO()
    profileur.print_stats(stream=sortie, output_unit=1e-6)
    return sortie.getvalue()


def profiler_memoire(nom, image, connexite):
    """Rapport de memory_profiler pour la fonction principale de l'algorithme."""
    from memory_profiler import profile

    cible = CIBLES[nom]
    sortie = io.StringIO()
    profile(func=cible.fonctions[0], stream=sortie, precision=3)(image, connexite, **cible.options)
    return sortie.getvalue()


def main(argv=None):
    p = argparse.ArgumentParser(description="Profilage ligne par ligne des algorithmes CCL.")
    p.add_argument("--algos", nargs="+", choices=list(CIBLES), default=list(CIBLES))
    p.add_argument("--outil", choices=("temps", "memoire", "tout"), default="tout")
    p.add_argument("--image", choices=list(fabriques_jeu_standard(1)), default="aleatoire_0.5")
    p.add_argument("--connexite", type=int, choices=(4, 8), default=4)
    p.add_argument("--taille", type=int, default=TAILLE_TEMPS, help="cote de l'image (temps)")
    p.add_argument("--taille-memoire", type=int, default=TAILLE_MEMOIRE,
                   help="cote de l'image (memoire)")
    p.add_argument("--sorties", default=SORTIES)
    args = p.parse_args(argv)

    outils = {"temps": (profiler_temps, args.taille),
              "memoire": (profiler_memoire, args.taille_memoire)}
    if args.outil != "tout":
        outils = {args.outil: outils[args.outil]}

    os.makedirs(args.sorties, exist_ok=True)
    for outil, (profiler, taille) in outils.items():
        image = fabriques_jeu_standard(taille)[args.image]()
        for nom in args.algos:
            entete = (f"=== {outil} : {nom}, {args.image} {taille}x{taille}, "
                      f"{args.connexite}-connexite ===")
            try:
                rapport = f"{entete}\n{profiler(nom, image, args.connexite)}"
            except ImportError as erreur:
                raise SystemExit(f"{erreur.name} manque : pip install -r requirements.txt")
            print(rapport, flush=True)
            fichier = os.path.join(args.sorties, f"profilage_{outil}_{nom}.txt")
            with open(fichier, "w", encoding="utf-8") as f:
                f.write(rapport)


if __name__ == "__main__":
    main()
