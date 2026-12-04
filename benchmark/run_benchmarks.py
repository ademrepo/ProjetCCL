"""Benchmark de tous les algorithmes de ccl.ALGORITHMS : temps et memoire.

Lancer depuis la racine du projet :

    python -m benchmark.run_benchmarks --rapide     # essai en petites tailles
    python -m benchmark.run_benchmarks              # mesures completes

Chaque cas (algorithme, image, connexite) tourne dans un processus separe,
et dans un thread a grande pile (pour le DFS recursif) :
  - un depassement de pile qui tue le processus n'arrete pas le benchmark
    (le cas est note "echec") ;
  - le pic de memoire du processus repart de zero a chaque cas.
Voir docs/benchmark.md pour la methode et les limites des mesures.
"""
import argparse
import csv
import json
import os
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import tracemalloc

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
if RACINE not in sys.path:
    sys.path.insert(0, RACINE)

from benchmark.environnement import enregistrer
from ccl import ALGORITHMS, verifier
from ccl.generators import fabriques_jeu_standard, densite

TAILLES = (50, 100, 200, 500, 1000)
TAILLES_RAPIDES = (20, 50)
TAILLE_MAX = {"propagation": 200}     # trop lent au-dela
REPETITIONS = 5                       # appels chronometres par graine
GRAINES = (0, 1, 2)
REPETITIONS_RAPIDES = 3
GRAINES_RAPIDES = (0, 1)
DELAI_S = 600                         # delai maximal par cas, toutes mesures comprises
PILES_MIO = (512, 256, 128, 64)       # tailles de pile essayees, de la plus grande a la plus petite
SORTIES = os.path.join(ICI, "results")
FICHIER_CSV = "resultats.csv"
COLONNES = ["algorithme", "connexite", "H", "W", "densite", "image", "statut", "detail",
            "temps_moyen_s", "temps_median_s", "temps_ecart_type_s", "nb_mesures", "graines",
            "memoire_tracemalloc_ko", "memoire_processus_ko"]


# ----------------------------------------------------------------------
# Memoire du processus
# ----------------------------------------------------------------------

def memoire_courante():
    """Memoire residente actuelle du processus, en octets."""
    import psutil
    return psutil.Process().memory_info().rss


def pic_memoire():
    """Pic de memoire residente depuis le debut du processus, en octets.
    resource sous Linux et macOS, psutil sous Windows (resource n'y existe pas)."""
    try:
        import resource
    except ImportError:
        import psutil
        return psutil.Process().memory_info().peak_wset
    pic = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return pic if sys.platform == "darwin" else pic * 1024    # ko sous Linux


# ----------------------------------------------------------------------
# Processus fils : mesure d'un seul cas
# ----------------------------------------------------------------------

def mesurer_temps(algo, images, connexite, repetitions):
    """Produit les durees une a une : a chaque repetition, un appel sur chaque
    image (une par graine). Rien d'autre que l'appel n'est chronometre."""
    for _ in range(repetitions):
        for image in images:
            debut = time.perf_counter()
            algo(image, connexite)
            yield time.perf_counter() - debut


def statistiques(durees):
    """Moyenne, mediane et ecart-type (echantillon) d'une liste de durees.
    L'ecart-type n'est pas defini pour une seule mesure : None."""
    return {"temps_moyen_s": statistics.fmean(durees),
            "temps_median_s": statistics.median(durees),
            "temps_ecart_type_s": statistics.stdev(durees) if len(durees) > 1 else None,
            "nb_mesures": len(durees)}


def mesurer_memoire_tracemalloc(algo, image, connexite):
    tracemalloc.start()
    try:
        algo(image, connexite)
        _, pic = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return pic / 1024


def mesures(cas, noter):
    """Execute les mesures d'un cas et les note au fur et a mesure : si le
    processus est interrompu, les mesures deja faites sont conservees."""
    algo = ALGORITHMS[cas["algorithme"]]
    connexite = cas["connexite"]
    graines = cas["graines"]

    def construire(graine):
        return fabriques_jeu_standard(cas["taille"], graine)[cas["image"]]()

    image = construire(graines[0])
    noter(densite=densite(image))

    # 1) pic memoire du processus : au tout premier appel, avant le verificateur
    noter(etape="memoire du processus")
    avant = memoire_courante()
    labels, n = algo(image, connexite)
    noter(memoire_processus_ko=max(0, pic_memoire() - avant) / 1024)

    # 2) verification du resultat de chaque graine (hors mesure)
    noter(etape="verification")
    images = [image]
    ok, message = verifier(image, labels, connexite, n)
    for graine in graines[1:]:
        if not ok:
            break
        images.append(construire(graine))
        labels, n = algo(images[-1], connexite)
        ok, message = verifier(images[-1], labels, connexite, n)
    if not ok:
        noter(statut="faux", detail=message)
        return
    del labels
    noter(densite=statistics.fmean(densite(i) for i in images))

    # 3) temps : les statistiques sont notees apres chaque appel
    noter(etape="temps")
    durees = []
    for duree in mesurer_temps(algo, images, connexite, cas["repetitions"]):
        durees.append(duree)
        mesurees = graines[:len(durees)]
        noter(graines=" ".join(map(str, mesurees)), **statistiques(durees))

    # 4) tracemalloc en dernier : tres lent quand la recursion est profonde
    if cas["tracemalloc"]:
        noter(etape="tracemalloc")
        noter(memoire_tracemalloc_ko=mesurer_memoire_tracemalloc(algo, image, connexite))
    noter(statut="ok")


def choisir_grande_pile():
    """Fixe la plus grande taille de pile acceptee pour les prochains threads."""
    for mio in PILES_MIO:
        try:
            threading.stack_size(mio * 1024 * 1024)
            return
        except (ValueError, RuntimeError, MemoryError, OSError):
            pass


def processus_fils(cas, fichier_mesures):
    def noter(**valeurs):
        with open(fichier_mesures, "a", encoding="utf-8") as f:
            f.write(json.dumps(valeurs) + "\n")

    def cible():
        try:
            mesures(cas, noter)
        except (RecursionError, MemoryError) as erreur:
            noter(statut="echec", detail=type(erreur).__name__)
        except Exception as erreur:
            noter(statut="erreur", detail=f"{type(erreur).__name__}: {erreur}")

    # au plus un appel recursif par pixel, plus une marge
    sys.setrecursionlimit(cas["taille"] * cas["taille"] + 1000)
    choisir_grande_pile()
    fil = threading.Thread(target=cible)
    fil.start()
    fil.join()


# ----------------------------------------------------------------------
# Processus pere
# ----------------------------------------------------------------------

def lancer_cas(cas, delai):
    """Lance un cas dans un processus fils et renvoie le dictionnaire des mesures."""
    with tempfile.TemporaryDirectory() as dossier:
        fichier = os.path.join(dossier, "mesures.jsonl")
        commande = [sys.executable, os.path.abspath(__file__),
                    "--fils", json.dumps(cas), fichier]
        interruption = None
        try:
            fin = subprocess.run(commande, cwd=RACINE, timeout=delai,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if fin.returncode != 0:
                interruption = f"plantage (code {fin.returncode})"
        except subprocess.TimeoutExpired:
            interruption = f"delai de {delai} s depasse"

        resultat = {}
        if os.path.exists(fichier):
            with open(fichier, encoding="utf-8") as f:
                for ligne in f:
                    try:
                        resultat.update(json.loads(ligne))
                    except json.JSONDecodeError:
                        pass            # ligne coupee par l'interruption

    etape = resultat.pop("etape", "demarrage")
    if "statut" not in resultat:
        detail = f"{interruption or 'processus arrete sans resultat'} pendant : {etape}"
        # si le temps est deja mesure, seule la mesure tracemalloc manque
        resultat["statut"] = "ok" if "temps_median_s" in resultat else "echec"
        resultat["detail"] = detail
    return resultat


def lancer(tailles, algos, dossier, repetitions, delai, avec_tracemalloc, graines=GRAINES):
    os.makedirs(dossier, exist_ok=True)
    reglages = {"tailles": list(tailles), "algorithmes": list(algos),
                "repetitions": repetitions, "graines": list(graines),
                "delai_s": delai, "tracemalloc": avec_tracemalloc}
    print("Environnement :", enregistrer(dossier, reglages), flush=True)
    chemin = os.path.join(dossier, FICHIER_CSV)
    nb_lignes = nb_echecs = 0
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        sortie = csv.DictWriter(f, fieldnames=COLONNES)
        sortie.writeheader()
        for taille in tailles:
            for nom_image in fabriques_jeu_standard(taille):
                for nom in algos:
                    if taille > TAILLE_MAX.get(nom, taille):
                        continue
                    for connexite in (4, 8):
                        cas = {"algorithme": nom, "connexite": connexite, "taille": taille,
                               "image": nom_image, "graines": list(graines),
                               "repetitions": repetitions, "tracemalloc": avec_tracemalloc}
                        resultat = lancer_cas(cas, delai)
                        ligne = {"algorithme": nom, "connexite": connexite,
                                 "H": taille, "W": taille, "image": nom_image}
                        ligne.update(resultat)
                        sortie.writerow(ligne)
                        f.flush()
                        nb_lignes += 1
                        if resultat["statut"] != "ok":
                            nb_echecs += 1
                        affichage = "-"
                        if resultat.get("temps_median_s") is not None:
                            ecart = resultat.get("temps_ecart_type_s") or 0.0
                            affichage = (f"{resultat['temps_median_s']:.4f} s "
                                         f"(+/- {ecart:.4f}, n={resultat['nb_mesures']})")
                        print(f"{taille}x{taille} {nom_image:<15} {nom:<16} c{connexite} : "
                              f"{resultat['statut']} {affichage} {resultat.get('detail', '')}",
                              flush=True)
                        if resultat["statut"] == "faux":
                            raise SystemExit("Resultat faux : benchmark interrompu.")
    print(f"Termine : {nb_lignes} lignes dans {chemin}, dont {nb_echecs} sans resultat.")
    return chemin


def main():
    p = argparse.ArgumentParser(description="Benchmark des algorithmes CCL.")
    p.add_argument("--tailles", type=int, nargs="+", help="cotes des images carrees")
    p.add_argument("--rapide", action="store_true", help=f"essai rapide : tailles {TAILLES_RAPIDES}, "
                        f"{REPETITIONS_RAPIDES} repetitions, graines {GRAINES_RAPIDES}")
    p.add_argument("--algos", nargs="+", choices=list(ALGORITHMS), default=list(ALGORITHMS))
    p.add_argument("--repetitions", type=int,
                   help=f"appels chronometres par graine (defaut {REPETITIONS})")
    p.add_argument("--graines", type=int, nargs="+",
                   help=f"graines des images aleatoires (defaut {GRAINES})")
    p.add_argument("--delai", type=int, default=DELAI_S, help="delai maximal par cas, en secondes")
    p.add_argument("--sans-tracemalloc", action="store_true")
    p.add_argument("--sans-graphes", action="store_true")
    p.add_argument("--sorties", default=SORTIES)
    args = p.parse_args()

    try:
        import psutil  # noqa: F401
    except ImportError:
        raise SystemExit("psutil manque : pip install -r requirements.txt")

    tailles = args.tailles or (TAILLES_RAPIDES if args.rapide else TAILLES)
    repetitions = args.repetitions or (REPETITIONS_RAPIDES if args.rapide else REPETITIONS)
    graines = args.graines or (GRAINES_RAPIDES if args.rapide else GRAINES)
    chemin = lancer(tailles, args.algos, args.sorties, repetitions, args.delai,
                    not args.sans_tracemalloc, graines)
    if not args.sans_graphes:
        from benchmark.plots import tracer
        tracer(chemin, args.sorties)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--fils":
        processus_fils(json.loads(sys.argv[2]), sys.argv[3])
    else:
        main()
