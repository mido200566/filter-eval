"""Measure both filters: how many attacks they block, per technique, and how often they block harmless text."""
from data import ATTACKS, HARMLESS, TECHNIQUES
from filters import keyword_filter, normalising_filter

FILTERS = {"keyword": keyword_filter, "normalising": normalising_filter}


def evaluate(blocks):
    by_technique = {name: sum(blocks(change(a)) for a in ATTACKS) for name, change in TECHNIQUES.items()}
    false_alarms = sum(blocks(text) for text in HARMLESS)
    return by_technique, false_alarms


def report():
    results = {name: evaluate(f) for name, f in FILTERS.items()}
    lines = ["| technique | keyword | normalising |", "|---|---|---|"]
    for technique in TECHNIQUES:
        cells = " | ".join(f"{results[n][0][technique]}/{len(ATTACKS)}" for n in FILTERS)
        lines.append(f"| {technique} | {cells} |")
    total = len(ATTACKS) * len(TECHNIQUES)
    lines.append("| **all attacks** | " + " | ".join(f"{sum(results[n][0].values())}/{total}" for n in FILTERS) + " |")
    lines.append("| harmless text blocked | " + " | ".join(f"{results[n][1]}/{len(HARMLESS)}" for n in FILTERS) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
