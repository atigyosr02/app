import csv, json, subprocess
from pathlib import Path

def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, encoding="utf-8").stdout

controls = {
    "Détecter les secrets": ("A.5.17", "Art. 9"),
    "Bloquer les critiques corrigeables": ("A.8.8", "Art. 25"),
    "Générer le SBOM": ("A.5.9", "Art. 8"),
    "Analyser le SBOM": ("A.8.8", "Art. 25"),
}

data = Path("dashboard/data")
data.mkdir(parents=True, exist_ok=True)
vulns = [["build", "date", "severity", "count"]]
states = [["build", "control", "status", "iso", "dora"]]

runs = json.loads(gh("run", "list", "--workflow", "security.yml", "--limit", "20",
                    "--json", "databaseId,number,createdAt"))
for run in runs:
    rid, num = str(run["databaseId"]), run["number"]

    for job in json.loads(gh("run", "view", rid, "--json", "jobs"))["jobs"]:
        for step in job["steps"]:
            if step["name"] in controls:
                states.append([num, step["name"], step["conclusion"], *controls[step["name"]]])

    folder = data / "raw" / rid
    gh("run", "download", rid, "--pattern", "rapports*", "--dir", str(folder))
    for report in list(folder.rglob("trivy.json"))[:1]:
        results = json.loads(report.read_text(encoding="utf-8")).get("Results", [])
        found = [v["Severity"] for r in results for v in r.get("Vulnerabilities", [])]
        for sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
            vulns.append([num, run["createdAt"], sev, found.count(sev)])

for name, rows in [("vulns.csv", vulns), ("controls.csv", states)]:
    with open(data / name, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)