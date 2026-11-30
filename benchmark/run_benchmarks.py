import csv
import os
import sys
import time
import tracemalloc

ICI = os.path.dirname(os.path.abspath(__file__))
for dossier in ("dfs", "algo-naif", "generateur", "verificateur"):
    sys.path.insert(0, os.path.join(ICI, "..", dossier))

from dfs_iteratif import dfs_iteratif
from dfs_recursif import dfs_recursif
from propagation import propagation
from generateur import jeu_standard, densite
from verificateur import verifier

# Chaque algorithme est une fonction f(I, connexite) qui renvoie (L, n).
ALGOS = {
    "dfs_iteratif": dfs_iteratif,
    "dfs_recursif": dfs_recursif,
    "propagation": propagation,
}
# TODO : ajouter l'Union-Find quand il sera pousse, avec la meme signature :
# from union_find import union_find
# ALGOS["union_find"] = union_find

TAILLES = (20, 50, 100, 200)
TAILLE_MAX = {"propagation": 200}
REPETITIONS = 3
FICHIER = os.path.join(ICI, "resultats.csv")
COLONNES = ["algorithme", "connexite", "H", "W", "densite", "temps_s", "memoire_ko", "image"]


def mesurer_temps(algo, I, connexite):
    meilleur = None
    for _ in range(REPETITIONS):
        debut = time.perf_counter()
        algo(I, connexite)
        duree = time.perf_counter() - debut
        if meilleur is None or duree < meilleur:
            meilleur = duree
    return meilleur


def mesurer_memoire(algo, I, connexite):
    tracemalloc.start()
    try:
        algo(I, connexite)
        _, pic = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return pic / 1024


def lancer(tailles=TAILLES, fichier=FICHIER):
    nb_lignes = 0
    nb_plantes = 0
    with open(fichier, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(COLONNES)
        for taille in tailles:
            for nom_image, I in jeu_standard(taille):
                d = densite(I)
                print(f"{taille}x{taille} {nom_image}", flush=True)
                for nom, algo in ALGOS.items():
                    if taille > TAILLE_MAX.get(nom, taille):
                        continue
                    for connexite in (4, 8):
                        try:
                            L, n = algo(I, connexite)
                            ok, msg = verifier(I, L, connexite, n)
                            if not ok:
                                raise ValueError(f"{nom}, {connexite} voisins, {taille}x{taille} {nom_image} : resultat faux ({msg})")
                            t = mesurer_temps(algo, I, connexite)
                            m = mesurer_memoire(algo, I, connexite)
                        except RecursionError:
                            print(f"  {nom} {connexite} voisins : RecursionError", flush=True)
                            t, m = "", ""
                            nb_plantes += 1
                        out.writerow([nom, connexite, taille, taille, d, t, m, nom_image])
                        nb_lignes += 1
    print(f"Termine : {nb_lignes} lignes ecrites dans {fichier} dont {nb_plantes} RecursionError")


if __name__ == "__main__":
    lancer()
