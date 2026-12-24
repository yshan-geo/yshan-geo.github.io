"""Generate a read-only review of public ORCID works."""
import json
import urllib.request
from pathlib import Path

ORCID = "0000-0002-6513-1189"
ROOT = Path(__file__).resolve().parents[2]

def main():
    request = urllib.request.Request(
        f"https://pub.orcid.org/v3.0/{ORCID}/works",
        headers={"Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)
    rows, seen = [], set()
    for group in data.get("group", []):
        summary = (group.get("work-summary") or [{}])[0]
        title = ((summary.get("title") or {}).get("title") or {}).get("value", "Untitled")
        year = ((summary.get("publication-date") or {}).get("year") or {}).get("value", "")
        kind = summary.get("type", "")
        identifiers = (summary.get("external-ids") or {}).get("external-id", [])
        doi = next((x.get("external-id-value", "") for x in identifiers if x.get("external-id-type", "").lower() == "doi"), "")
        key = doi.lower() or f"{year}:{title.lower()}"
        if key in seen:
            continue
        seen.add(key)
        rows.append((str(year), kind, title, doi))
    rows.sort(key=lambda row: (row[0], row[2]), reverse=True)
    lines = ["# ORCID publication review", "", f"Source: https://orcid.org/{ORCID}", "", "| Year | Type | Title | DOI |", "|---|---|---|---|"]
    for row in rows:
        cells = [str(cell).replace("|", "&#124;").replace("\n", " ") for cell in row]
        lines.append("| " + " | ".join(cells) + " |")
    output = ROOT / ".github" / "orcid-review.md"
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} ORCID records to {output}")

if __name__ == "__main__":
    main()
