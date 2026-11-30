"""Graphes a partir du csv du benchmark.

    python -m benchmark.plots        # relit benchmark/results/resultats.csv
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SORTIES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

# Couleur et marqueur fixes par algorithme (palette lisible par les daltoniens ;
# le marqueur double la couleur).
STYLES = {
    "dfs_iteratif": ("#2a78d6", "o"),
    "dfs_recursif": ("#eb6834", "s"),
    "union_find_naif": ("#1baf7a", "^"),
    "union_find": ("#eda100", "D"),
    "propagation": ("#e87ba4", "v"),
}
STYLE_PAR_DEFAUT = ("#52514e", "P")     # algorithme ajoute plus tard

MESURES = {
    "temps_s": ("temps", "Temps (s)"),
    "memoire_tracemalloc_ko": ("memoire_tracemalloc", "Pic memoire tracemalloc (Ko)"),
    "memoire_processus_ko": ("memoire_processus", "Hausse de la memoire du processus (Ko)"),
}


def lire(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tracer_courbes(lignes, mesure, titre, connexite, fichier):
    """Une vignette par type d'image : la mesure en fonction du cote de l'image.
    Les echecs sont signales par une croix en bas de la vignette."""
    lignes = [l for l in lignes if int(l["connexite"]) == connexite]
    images = list(dict.fromkeys(l["image"] for l in lignes))
    algos = list(dict.fromkeys(l["algorithme"] for l in lignes))
    if not images:
        return False

    colonnes = 2
    rangees = (len(images) + 1) // colonnes
    figure, axes = plt.subplots(rangees, colonnes, figsize=(11, 3.2 * rangees),
                                squeeze=False)
    legende = {}
    trace = False
    for axe, image in zip(axes.flat, images):
        for rang, algo in enumerate(algos):
            couleur, marqueur = STYLES.get(algo, STYLE_PAR_DEFAUT)
            siennes = sorted((l for l in lignes if l["image"] == image and l["algorithme"] == algo),
                             key=lambda l: int(l["H"]))
            # une valeur nulle (sous le seuil de mesure) n'a pas de place en echelle log
            points = [(int(l["H"]), float(l[mesure])) for l in siennes
                      if l[mesure] and float(l[mesure]) > 0]
            if points:
                x, y = zip(*points)
                legende[algo], = axe.plot(x, y, color=couleur, marker=marqueur,
                                          markersize=6, linewidth=2, label=algo)
                trace = True
            echecs = [int(l["H"]) for l in siennes if l["statut"] != "ok"]
            if echecs:
                axe.plot(echecs, [0.04 + 0.05 * rang] * len(echecs), linestyle="none",
                         marker="x", markersize=9, markeredgewidth=2, color=couleur,
                         transform=axe.get_xaxis_transform())
        axe.set_title(image, fontsize=10)
        axe.set_xscale("log")
        axe.set_yscale("log")
        tailles = sorted({int(l["H"]) for l in lignes})
        axe.set_xticks(tailles, [str(t) for t in tailles])
        axe.minorticks_off()
        axe.grid(True, color="#e5e5e2", linewidth=0.8)
        axe.set_xlabel("cote de l'image (pixels)")
    for axe in list(axes.flat)[len(images):]:
        axe.set_visible(False)

    if trace:
        figure.suptitle(f"{titre}, {connexite}-connexite (echelles log ; x = echec)")
        figure.legend(legende.values(), legende.keys(), loc="lower center",
                      ncol=len(legende), frameon=False)
        figure.tight_layout(rect=(0, 0.03, 1, 0.98))
        figure.savefig(fichier, dpi=130)
    plt.close(figure)
    return trace


def tracer(chemin_csv=None, dossier=SORTIES):
    chemin_csv = chemin_csv or os.path.join(dossier, "resultats.csv")
    lignes = lire(chemin_csv)
    for mesure, (prefixe, titre) in MESURES.items():
        for connexite in (4, 8):
            fichier = os.path.join(dossier, f"{prefixe}_c{connexite}.png")
            if tracer_courbes(lignes, mesure, titre, connexite, fichier):
                print("graphe :", fichier)


if __name__ == "__main__":
    tracer()
