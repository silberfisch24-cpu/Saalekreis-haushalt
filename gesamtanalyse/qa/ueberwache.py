#!/usr/bin/env python3
"""Offene PRs mit Änderungen unter gesamtanalyse/ auflisten und Prüfstand T20.Q zeigen.

Aufruf aus dem Repo-Root: python3 -I gesamtanalyse/qa/ueberwache.py
Braucht `gh` (REST). Schreibt nichts; Ergebnis wird von Hand in UEBERWACHUNG.md übernommen.
"""
import datetime
import json
import subprocess
from pathlib import Path

REPO = "silberfisch24-cpu/saalekreis-haushalt"
PROTOKOLLE = Path(__file__).resolve().parent / "protokolle"


def gh(pfad):
    return json.loads(subprocess.run(["gh", "api", pfad], capture_output=True, text=True, check=True).stdout)


def main():
    jetzt = datetime.datetime.now(datetime.timezone.utc)
    prs = gh(f"repos/{REPO}/pulls?state=open&per_page=100")
    print("| PR | Titel | Dateien gesamtanalyse/ | Alter | Protokoll T20.Q |\n|---|---|---:|---|---|")
    for pr in prs:
        dateien = gh(f"repos/{REPO}/pulls/{pr['number']}/files?per_page=100")
        ga = [d["filename"] for d in dateien if d["filename"].startswith("gesamtanalyse/")]
        if not ga:
            continue
        alter = jetzt - datetime.datetime.fromisoformat(pr["updated_at"].replace("Z", "+00:00"))
        prot = sorted(p.name for p in PROTOKOLLE.glob(f"PR{pr['number']}_*.md")) if PROTOKOLLE.exists() else []
        print(f"| #{pr['number']} | {pr['title'][:60]} | {len(ga)} | {alter.days} T {alter.seconds // 3600} h | "
              f"{', '.join(prot) or '**fehlt**'} |")


if __name__ == "__main__":
    main()
