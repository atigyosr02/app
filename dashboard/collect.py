
import csv
import json
import shutil
import subprocess
from pathlib import Path


# --------------------------------------------------
# 1. Fonction pour executer les commandes GitHub CLI
# --------------------------------------------------

def gh(*args):
    result = subprocess.run(
        ["gh", *args],
        capture_output=True,
        encoding="utf-8"
    )

    if result.returncode != 0:
        print(f"Erreur GitHub : {result.stderr}")
        return None

    return result.stdout


# --------------------------------------------------
# 2. Controles de securite et references
# --------------------------------------------------

controls = {
    "Détecter les secrets": ("A.5.17", "Art. 9"),
    "Bloquer les critiques corrigeables": ("A.8.8", "Art. 25"),
    "Générer le SBOM": ("A.5.9", "Art. 8"),
    "Analyser le SBOM": ("A.8.8", "Art. 25"),
}


# --------------------------------------------------
# 3. Creation des dossiers et CSV
# --------------------------------------------------

data = Path("dashboard/data")
data.mkdir(parents=True, exist_ok=True)

vulns = [
    ["build", "date", "severity", "count"]
]

states = [
    ["build", "control", "status", "iso", "dora"]
]


print("Debut de la collecte GitHub Actions...")


# --------------------------------------------------
# 4. Recuperation des 20 derniers builds
# --------------------------------------------------

output = gh(
    "run", "list",
    "--workflow", "security.yml",
    "--limit", "20",
    "--json", "databaseId,number,createdAt"
)

if output is None:
    raise SystemExit("Impossible de recuperer les builds GitHub.")

runs = json.loads(output)


# --------------------------------------------------
# 5. Analyse de chaque build
# --------------------------------------------------

for run in runs:

    rid = str(run["databaseId"])
    num = run["number"]

    print(f"\nAnalyse du build #{num}...")

    # Recuperation des jobs
    output = gh(
        "run", "view", rid,
        "--json", "jobs"
    )

    if output is None:
        print(f"Impossible de recuperer les jobs du build #{num}")
        continue

    jobs = json.loads(output)["jobs"]

    # Recuperation des resultats des controles
    for job in jobs:

        for step in job["steps"]:

            if step["name"] in controls:

                states.append([
                    num,
                    step["name"],
                    step["conclusion"],
                    *controls[step["name"]]
                ])

    # --------------------------------------------------
    # 6. Telechargement des rapports
    # --------------------------------------------------

    folder = data / "raw" / rid

    # Nettoyer les anciens rapports de ce build
    if folder.exists():
        shutil.rmtree(folder)

    folder.mkdir(parents=True, exist_ok=True)

    print(f"Telechargement des rapports du build #{num}...")

    download = gh(
        "run", "download", rid,
        "--pattern", "rapports*",
        "--dir", str(folder)
    )

    if download is None:
        print(f"Telechargement impossible pour le build #{num}")
        continue

    # --------------------------------------------------
    # 7. Lecture du rapport Trivy
    # --------------------------------------------------

    reports = list(folder.rglob("trivy.json"))

    if not reports:
        print(f"Aucun rapport trivy.json trouve pour le build #{num}")
        continue

    report = reports[0]

    results = json.loads(
        report.read_text(encoding="utf-8")
    ).get("Results", [])

    found = [
        vulnerability["Severity"]
        for result in results
        for vulnerability in result.get("Vulnerabilities", [])
    ]

    # Comptage des vulnerabilites
    for severity in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:

        vulns.append([
            num,
            run["createdAt"],
            severity,
            found.count(severity)
        ])


# --------------------------------------------------
# 8. Generation des fichiers CSV pour Grafana
# --------------------------------------------------

for name, rows in [
    ("vulns.csv", vulns),
    ("controls.csv", states)
]:

    with open(
        data / name,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        csv.writer(file).writerows(rows)

    print(f"Fichier {name} mis a jour.")


# --------------------------------------------------
# 9. Fin de la collecte
# --------------------------------------------------

print("\nCollecte terminee : CSV mis a jour.")
