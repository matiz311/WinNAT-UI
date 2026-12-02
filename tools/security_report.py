"""Summarize scanner output for GitHub Actions and published release notes."""
import json
import os
from collections import Counter
from pathlib import Path
import sys


def summarize(kind, data):
    if kind == "source":
        if data["errors"] or not data["paths"]["scanned"]:
            raise ValueError("Semgrep reported errors or scanned no files")
        results = data["results"]
        counts = Counter(item["extra"]["severity"] for item in results)
        levels = ", ".join(f"{key}: {value}" for key, value in sorted(counts.items()))
        rules = Counter(item["check_id"] for item in results)
        summary = f"Semgrep (Python e JavaScript): {len(results)} segnalazioni" + (
            f" ({levels})." if levels else "."
        )
        return summary + "".join(f"\n  - `{key}` ({n})" for key, n in sorted(rules.items()))
    packages = data["dependencies"]
    if not packages or any("skip_reason" in package for package in packages):
        raise ValueError("Empty or incomplete package inventory")
    findings = []
    for package in packages:
        for vuln in package["vulns"]:
            ids = sorted(set([vuln["id"], *vuln.get("aliases", [])]))
            fixes = ", ".join(vuln["fix_versions"]) or "non indicata"
            findings.append(f'{package["name"]} {package["version"]} — {", ".join(ids)} (fix: {fixes})')
    return (f"Dipendenze risolte per la build Windows: {len(packages)} pacchetti, "
            f"{len(findings)} advisory." + "".join(f"\n  - {item}" for item in findings))


if __name__ == "__main__":
    kind, filename = sys.argv[1:]
    summary = summarize(kind, json.loads(Path(filename).read_text(encoding="utf-8-sig")))
    Path(f"{kind}.md").write_text(summary + "\n", encoding="utf-8")
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
        print(summary, file=stream)
