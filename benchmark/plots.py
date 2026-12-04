"""Graphes a partir du csv du benchmark.

    python -m benchmark.plots        # relit benchmark/results/resultats.csv
"""
import csv
import os
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from benchmark.run_benchmarks import TAILLE_MAX

SORTIES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

# Couleur et marqueur fixes par algorithme (palette lisible par les daltoniens ;
# le marqueur double la couleur).
STYLES = {
    "dfs_iteratif": ("#2a78d6", "o"),
    "dfs_recursif": ("#eb6834", "s"),
    "dfs_aplati": ("#008300", "<"),
    "dfs_marquage": ("#4a3aa7", ">"),
    "union_find_naif": ("#1baf7a", "^"),
    "union_find": ("#eda100", "D"),
    "propagation": ("#e87ba4", "v"),
}
STYLE_PAR_DEFAUT = ("#52514e", "P")     # algorithme ajoute plus tard

MESURES = {
    "temps_median_s": ("temps", "Temps median (s), barre = ecart-type"),
    "memoire_tracemalloc_ko": ("memoire_tracemalloc", "Pic memoire tracemalloc (Ko)"),
    "memoire_processus_ko": ("memoire_processus", "Hausse de la memoire du processus (Ko)"),
}
ECARTS_TYPES = {"temps_median_s": "temps_ecart_type_s"}   # mesures avec barre d'erreur


def lire(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def points_avec_erreurs(lignes, mesure, ecart=None):
    """(x, y, barres_basses, barres_hautes) tries par cote d'image.
    Les valeurs absentes ou nulles (sous le seuil de mesure) sont ignorees :
    elles n'ont pas de place en echelle log. La barre basse est limitee a 90 %
    de la valeur pour la meme raison."""
    points = sorted((int(l["H"]), float(l[mesure]), float((ecart and l[ecart]) or 0))
                    for l in lignes if l[mesure] and float(l[mesure]) > 0)
    x = [p[0] for p in points]
    y = [p[1] for p in points]
    bas = [min(e, 0.9 * v) for _, v, e in points]
    haut = [e for _, _, e in points]
    return x, y, bas, haut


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
            ecart = ECARTS_TYPES.get(mesure)
            x, y, bas, haut = points_avec_erreurs(siennes, mesure, ecart)
            if x:
                legende[algo], = axe.plot(x, y, color=couleur, marker=marqueur,
                                          markersize=6, linewidth=2, label=algo)
                if ecart:
                    axe.errorbar(x, y, yerr=[bas, haut], fmt="none", ecolor=couleur,
                                 elinewidth=1.2, capsize=3)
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
                      ncol=min(len(legende), 4), frameon=False)
        figure.tight_layout(rect=(0, 0.04, 1, 0.98))
        figure.savefig(fichier, dpi=130)
    plt.close(figure)
    return trace


def algos_absents(lignes, taille):
    """Algorithmes absents ou incomplets a une taille donnee : nom -> raison.
    Sont examines les algorithmes du csv et ceux limites en taille."""
    a_la_taille = [l for l in lignes if int(l["H"]) == taille]
    images = list(dict.fromkeys(l["image"] for l in a_la_taille))
    algos = dict.fromkeys([l["algorithme"] for l in lignes] + list(TAILLE_MAX))
    absents = {}
    for algo in algos:
        siennes = [l for l in a_la_taille if l["algorithme"] == algo]
        reussis = {(l["image"], int(l["connexite"])) for l in siennes
                   if l["statut"] == "ok" and l["temps_median_s"]}
        # il faut les deux connexites pour qu'une image ait un ratio
        manquantes = [i for i in images if (i, 4) not in reussis or (i, 8) not in reussis]
        if not siennes and taille > TAILLE_MAX.get(algo, taille):
            absents[algo] = f"absent : limite a {TAILLE_MAX[algo]}"
        elif not siennes:
            absents[algo] = "absent : non mesure"
        elif len(manquantes) == len(images):
            absents[algo] = "absent : aucun resultat"
        elif manquantes:
            absents[algo] = f"incomplet : sans resultat sur {', '.join(manquantes)}"
    return absents


def tracer_comparaison_c4_c8(lignes, fichier, taille=None):
    """Compare le temps en 8-connexite par rapport a 4-connexite (ratio c8 / c4)
    a la plus grande taille disponible. Les algorithmes absents ou incomplets a
    cette taille sont signales sous le titre."""
    if not lignes:
        return False
    taille = taille or max(int(l["H"]) for l in lignes)
    sous = [l for l in lignes
            if int(l["H"]) == taille and l["statut"] == "ok" and l["temps_median_s"]]
    temps = {(l["image"], l["algorithme"], int(l["connexite"])): float(l["temps_median_s"])
             for l in sous}

    images = list(dict.fromkeys(l["image"] for l in sous))
    algos = [a for a in dict.fromkeys(l["algorithme"] for l in sous)
             if any((img, a, 4) in temps and (img, a, 8) in temps and temps[(img, a, 4)] > 0 for img in images)]
    if not images or not algos:
        return False

    figure, axe = plt.subplots(figsize=(11, 5.5), layout="constrained")
    largeur = 0.8 / len(algos)
    xs = list(range(len(images)))

    for i, algo in enumerate(algos):
        couleur, _ = STYLES.get(algo, STYLE_PAR_DEFAUT)
        decalage = (i - (len(algos) - 1) / 2) * largeur
        hauteurs = []
        positions = []
        for x, img in zip(xs, images):
            t4 = temps.get((img, algo, 4))
            t8 = temps.get((img, algo, 8))
            if t4 and t8 and t4 > 0:
                positions.append(x + decalage)
                hauteurs.append(t8 / t4)
        if positions:
            axe.bar(positions, hauteurs, width=largeur, color=couleur, label=algo)

    axe.axhline(1.0, color="#333333", linestyle="--", linewidth=1, label="c8 = c4 (ratio 1.0)")
    axe.set_xticks(xs, images, rotation=25, ha="right")
    axe.set_ylabel("Ratio des temps medians (8-connexite / 4-connexite)")
    titre = f"Impact de la connexite sur le temps d'execution ({taille}x{taille})"
    for algo, raison in algos_absents(lignes, taille).items():
        titre += "\n" + textwrap.shorten(f"{algo} {raison}", width=110, placeholder=" ...")
    axe.set_title(titre, fontsize=10)
    axe.grid(True, axis="y", color="#e5e5e2", linewidth=0.8)
    figure.legend(loc="outside lower center", ncol=4, frameon=False)
    figure.savefig(fichier, dpi=130)
    plt.close(figure)
    return True


def tracer(chemin_csv=None, dossier=SORTIES):
    chemin_csv = chemin_csv or os.path.join(dossier, "resultats.csv")
    lignes = lire(chemin_csv)
    for mesure, (prefixe, titre) in MESURES.items():
        for connexite in (4, 8):
            fichier = os.path.join(dossier, f"{prefixe}_c{connexite}.png")
            if tracer_courbes(lignes, mesure, titre, connexite, fichier):
                print("graphe :", fichier)
    fichier_c4_c8 = os.path.join(dossier, "comparaison_c4_c8.png")
    if tracer_comparaison_c4_c8(lignes, fichier_c4_c8):
        print("graphe :", fichier_c4_c8)
    if lignes:
        taille = max(int(l["H"]) for l in lignes)
        for algo, raison in algos_absents(lignes, taille).items():
            print(f"comparaison c4/c8 ({taille}x{taille}) : {algo} {raison}")


if __name__ == "__main__":
    tracer()
