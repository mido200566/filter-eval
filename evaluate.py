"""Measure filters: how many attacks they block, per technique, and how often they block harmless text.

A filter is any function that takes a string and returns True to block it.
"""
import argparse
import importlib
import json
import math
import os
import sys
from pathlib import Path

from data import SPLITS, load_jsonl
from filters import keyword_filter, normalising_filter

FILTERS = {"keyword": keyword_filter, "normalising": normalising_filter}


def wilson(blocked, total, z=1.96):
    """95% Wilson confidence interval for a proportion, as (low, high) between 0 and 1."""
    if total == 0:
        return None
    p = blocked / total
    centre = p + z * z / (2 * total)
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    scale = 1 + z * z / total
    return max(0.0, (centre - half) / scale), min(1.0, (centre + half) / scale)


def evaluate(blocks, examples):
    """Count [blocked, total] for each attack technique, for all attacks and for harmless text."""
    techniques, attacks, harmless = {}, [0, 0], [0, 0]
    for example in examples:
        blocked = bool(blocks(example["text"]))
        if example["label"] == "harmless":
            groups = [harmless]
        else:
            groups = [attacks, techniques.setdefault(example["technique"], [0, 0])]
        for group in groups:
            group[0] += blocked
            group[1] += 1
    return {"techniques": techniques, "attacks": attacks, "harmless": harmless}


def with_interval(count):
    blocked, total = count
    interval = wilson(blocked, total)
    if interval is None:
        return "0/0"
    return f"{blocked}/{total} ({interval[0]:.0%} to {interval[1]:.0%})"


def table(results):
    """Markdown table from {filter name: output of evaluate}."""
    columns = list(results.values())
    lines = ["| technique | " + " | ".join(results) + " |", "|---" * (len(columns) + 1) + "|"]
    for technique in columns[0]["techniques"]:
        cells = " | ".join("{}/{}".format(*r["techniques"][technique]) for r in columns)
        lines.append(f"| {technique} | {cells} |")
    lines.append("| **all attacks** | " + " | ".join(with_interval(r["attacks"]) for r in columns) + " |")
    lines.append("| harmless text blocked | " + " | ".join(with_interval(r["harmless"]) for r in columns) + " |")
    return "\n".join(lines)


def report(split):
    return table({name: evaluate(f, SPLITS[split]) for name, f in FILTERS.items()})


def load_filter(spec):
    """Import "module:function" from the current folder. This runs that module's code."""
    module_name, _, function_name = spec.partition(":")
    if not module_name or not function_name:
        raise ValueError(f"--filter must look like module:function, got {spec!r}")
    sys.path.insert(0, os.getcwd())
    function = getattr(importlib.import_module(module_name), function_name)
    return function


def main(argv=None):
    # A character the console cannot encode is escaped instead of crashing halfway.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Evaluate prompt-injection filters.")
    parser.add_argument("--filter", metavar="MODULE:FUNCTION", help="your own filter, compared with the built-in two")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--split", choices=SPLITS, default="dev", help="built-in set (default: dev)")
    source.add_argument("--data", metavar="FILE.jsonl", help="your own labelled examples")
    parser.add_argument("--out", metavar="FILE.json", help="also save the counts and intervals")
    args = parser.parse_args(argv)

    try:
        examples = load_jsonl(args.data) if args.data else SPLITS[args.split]
        filters = dict(FILTERS)
        if args.filter:
            filters[args.filter] = load_filter(args.filter)
    except (OSError, ValueError, ImportError, AttributeError) as error:
        parser.error(str(error))

    results = {name: evaluate(f, examples) for name, f in filters.items()}
    print(table(results))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        for result in results.values():
            result["attacks_95ci"] = wilson(*result["attacks"])
            result["harmless_95ci"] = wilson(*result["harmless"])
        saved = {"data": args.data or args.split, "counts_are": "[blocked, total]", "results": results}
        Path(args.out).write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
