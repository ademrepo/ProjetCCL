"""Description de la machine et de Python, pour accompagner les mesures.

    python -m benchmark.environnement      # affiche la description

Le benchmark l'enregistre dans environnement.json, a cote de resultats.csv.
Ni le nom de la machine ni celui de l'utilisateur ne sont releves.
"""
import datetime
import json
import os
import platform
import subprocess
import sys

FICHIER = "environnement.json"


def nom_cpu():
    """Nom commercial du processeur, ou a defaut ce que sait le module platform."""
    try:
        if sys.platform == "win32":
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as cle:
                return winreg.QueryValueEx(cle, "ProcessorNameString")[0].strip()
        if sys.platform == "darwin":
            return subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"],
                                           text=True).strip()
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            for ligne in f:
                if ligne.startswith("model name"):
                    return ligne.split(":", 1)[1].strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return platform.processor() or platform.machine() or "inconnu"


def decrire():
    import psutil
    return {
        "date": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "cpu": nom_cpu(),
        "architecture": platform.machine(),
        "coeurs_physiques": psutil.cpu_count(logical=False),
        "coeurs_logiques": psutil.cpu_count(logical=True),
        "ram_totale_gio": round(psutil.virtual_memory().total / 1024 ** 3, 2),
        "os": platform.platform(),
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
    }


def enregistrer(dossier, benchmark=None):
    """Ecrit la description dans dossier/environnement.json, avec les reglages
    du benchmark s'ils sont donnes. Renvoie le chemin du fichier."""
    contenu = decrire()
    if benchmark is not None:
        contenu["benchmark"] = benchmark
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, FICHIER)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(contenu, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return chemin


if __name__ == "__main__":
    print(json.dumps(decrire(), indent=2, ensure_ascii=False))
